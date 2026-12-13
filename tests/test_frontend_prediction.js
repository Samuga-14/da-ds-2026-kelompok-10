const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');
const appSource = fs.readFileSync(path.join(root, 'frontend/js/app.js'), 'utf8');
const html = fs.readFileSync(path.join(root, 'frontend/index.html'), 'utf8');

function createDashboard() {
  const elements = new Map();
  const values = {
    predAlgo: 'Random Forest Regressor (Tuned)',
    predLuas: '12',
    predLantai: '1',
    predKm: '1',
    predAc: '0',
    predWifi: '1',
    predMeja: '1',
    predTv: '0',
    predParkir: '0',
    predListrik: '0',
    predJarakKampus: '0.8',
    predJarakJalan: '100'
  };
  const document = {
    createElement() {
      return { textContent: '', append(...children) { this.children = children; } };
    },
    getElementById(id) {
      if (!elements.has(id)) {
        const classes = new Set(['hidden']);
        elements.set(id, {
          value: values[id] || '',
          textContent: '',
          classList: {
            add(name) {
              classes.add(name);
            },
            remove(name) {
              classes.delete(name);
            },
            contains(name) {
              return classes.has(name);
            }
          },
          replaceChildren(...children) { this.children = children; }
        });
      }
      return elements.get(id);
    }
  };
  const context = {
    console: { warn() {} },
    document,
    window: { addEventListener() {} }
  };
  vm.createContext(context);
  vm.runInContext(appSource, context);
  return { context, elements };
}

function predictionResponse(price) {
  return {
    status: 'ok',
    selected_algorithm: 'Random Forest Regressor (Tuned)',
    predicted_monthly_rp: price,
    predicted_yearly_rp: price * 12,
    range_min_rp: price - 72374,
    range_max_rp: price + 72374,
    skor_kelengkapan_fasilitas: 4.5,
    indeks_aksesibilitas_lokasi: 49.9,
    all_predictions: {}
  };
}

test('prediction loading status appears for each request and latest input wins', async () => {
  const { context, elements } = createDashboard();
  assert.match(html, /id="predictionLoading"[^>]*role="status"[^>]*aria-live="polite"/);
  const resolveRequests = [];
  context.TobaKostApi = {
    predict() {
      return new Promise(resolve => resolveRequests.push(resolve));
    }
  };

  const firstRequest = context.runPredictionCalculator();
  assert.equal(elements.get('predictionLoading').classList.contains('hidden'), false);

  const secondRequest = context.runPredictionCalculator();
  assert.equal(elements.get('predictionLoading').classList.contains('hidden'), false);

  resolveRequests[1]({ ok: true, json: async () => predictionResponse(900000) });
  await secondRequest;
  assert.equal(elements.get('predictionLoading').classList.contains('hidden'), true);

  resolveRequests[0]({ ok: true, json: async () => predictionResponse(700000) });
  await firstRequest;
  assert.equal(elements.get('outPredBulanan').textContent, 'Rp 900.000 / bln');
});

test('prediction API errors remain visible after loading ends', async () => {
  const { context, elements } = createDashboard();
  context.TobaKostApi = {
    async predict() {
      throw new Error('server offline');
    }
  };

  const request = context.runPredictionCalculator();
  assert.equal(elements.get('predictionLoading').classList.contains('hidden'), false);
  await request;

  assert.equal(elements.get('predictionLoading').classList.contains('hidden'), true);
  assert.equal(elements.get('predictionError').classList.contains('hidden'), false);
  assert.match(elements.get('predictionError').textContent, /server offline/);
});

test('MLR display label preserves the prediction API identifier', async () => {
  const { context, elements } = createDashboard();
  const algorithm = 'Linear Regression (Baseline)';
  const label = 'Multiple Linear Regression (MLR)';
  assert.ok(html.includes(`<option value="${algorithm}">${label}</option>`));
  context.document.getElementById('predAlgo').value = algorithm;
  context.TobaKostApi = {
    async predict(payload) {
      assert.equal(payload.algorithm, algorithm);
      return {
        ok: true,
        json: async () => ({
          ...predictionResponse(700000),
          selected_algorithm: algorithm,
          all_predictions: { [algorithm]: 700000 }
        })
      };
    }
  };

  await context.runPredictionCalculator();
  assert.equal(elements.get('outSelectedAlgoLabel').textContent, `Hasil Prediksi Algoritma Pilihan (${label})`);
  assert.equal(elements.get('outAllAlgoList').children[0].children[0].textContent, label);
});
