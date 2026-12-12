const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const { fairPriceView } = require('../frontend/js/fair_price_helpers.js');

const root = path.resolve(__dirname, '..');
const helperSource = fs.readFileSync(
  path.join(root, 'frontend/js/fair_price_helpers.js'),
  'utf8'
);
const appSource = fs.readFileSync(path.join(root, 'frontend/js/app.js'), 'utf8');
const html = fs.readFileSync(path.join(root, 'frontend/index.html'), 'utf8');

test('fairPriceView consumes API category, color, and reason without local reclassification', () => {
  const view = fairPriceView({
    reference_algorithm: 'Gradient Boosting (Tuned)',
    fair_price_evaluation: {
      kategori_harga: 'wajar',
      status_kewajaran: 'Fair Price (Harga Wajar)',
      warna_indikator: 'blue',
      selisih_rp: 42000,
      selisih_persen: 6.0,
      threshold_persen: 6.0,
      reference_monthly_rp: 700000,
      reference_model: 'Gradient Boosting (Tuned)',
      alasan_rekomendasi: 'Harga aktual berada dalam rentang toleransi wajar (±6.00% inklusif).'
    }
  });
  assert.ok(view);
  assert.equal(view.category, 'wajar');
  assert.equal(view.color, 'blue');
  assert.match(view.textClass, /text-blue-400/);
  assert.match(view.boxClass, /border-blue-800/);
  assert.equal(view.referenceModel, 'Gradient Boosting (Tuned)');
  assert.equal(view.referencePrice, 700000);
  assert.match(view.reason, /toleransi wajar/);

  assert.equal(fairPriceView({}), null);
  assert.equal(fairPriceView({ fair_price_evaluation: { kategori_harga: 'invalid' } }), null);
});

test('Tab 8 HTML loads fair_price_helpers.js before app.js and app.js removes Rp40.000 color rule', () => {
  const helperIdx = html.indexOf('/frontend/js/fair_price_helpers.js');
  const appIdx = html.indexOf('/frontend/js/app.js');
  assert.ok(helperIdx > 0 && appIdx > helperIdx, 'fair_price_helpers.js must load before app.js');
  assert.doesNotMatch(appSource, /diff\s*[<>]\s*-?40000/, 'Rp40.000 color rule must be removed');
});

test('recalcFairnessAndSim renders API color, status, and reason even when diff exceeds Rp40.000', async () => {
  const elements = new Map();
  function ensureElement(id) {
    if (!elements.has(id)) {
      const classes = new Set();
      elements.set(id, {
        value: '',
        checked: false,
        textContent: '',
        innerHTML: '',
        className: '',
        classList: {
          add(c) { classes.add(c); },
          remove(c) { classes.delete(c); },
          contains(c) { return classes.has(c); },
          toggle(c, f) { if (f) classes.add(c); else classes.delete(c); }
        }
      });
    }
    return elements.get(id);
  }

  ensureElement('evalHargaPemilik').value = '742000';
  ensureElement('simAc').checked = true;

  const plotCalls = [];
  const context = {
    console: { error() {}, warn() {}, log() {} },
    document: {
      getElementById(id) { return ensureElement(id); },
      querySelector(sel) { return ensureElement(sel); }
    },
    window: { addEventListener() {} },
    TobaKostApi: {
      async simulate() {
        return {
          ok: true,
          async json() {
            return {
              status: 'ok',
              simulation_algorithm: 'Gradient Boosting (Tuned)',
              selected_algorithm: 'Gradient Boosting (Tuned)',
              reference_algorithm: 'Gradient Boosting (Tuned)',
              reference_monthly_rp: 700000,
              baseline_monthly_rp: 700000,
              combined_upgrade_monthly_rp: 890000,
              combined_delta_rp: 190000,
              simulations: [],
              fair_price_evaluation: {
                kategori_harga: 'wajar',
                status_kewajaran: 'Fair Price (Harga Wajar)',
                warna_indikator: 'blue',
                selisih_rp: 42000,
                selisih_persen: 6.0,
                threshold_persen: 6.0,
                reference_monthly_rp: 700000,
                reference_model: 'Gradient Boosting (Tuned)',
                alasan_rekomendasi: 'Alasan resmi dari API untuk batas +6.00% inklusif.'
              }
            };
          }
        };
      }
    }
  };

  vm.createContext(context);
  vm.runInContext(helperSource, context);
  vm.runInContext(appSource, context);
  context.Plotly = { react(id, data, layout) { plotCalls.push({ id, data, layout }); } };
  vm.runInContext(
    'APP_PAYLOAD = { best_algorithm: "Gradient Boosting (Tuned)" }; ALL_RECORDS = []; FILTERED_RECORDS = [];',
    context
  );

  await context.recalcFairnessAndSim();

  // Even though diff is +42,000 (> 40,000), API says wajar (+6.00% inclusive) -> blue!
  assert.match(elements.get('evalSelisihText').className, /text-blue-400/);
  assert.match(elements.get('evalStatusBox').className, /border-blue-800/);
  assert.match(elements.get('evalStatusBox').textContent, /Alasan resmi dari API/);
  assert.match(elements.get('evalRefModelLabel').textContent, /Gradient Boosting \(Tuned\)/);
  assert.equal(plotCalls.some(c => c.id === 'plotSimWaterfall'), true);

  // Tab 7 updatePredictionUi separates user-selected algorithm from standard manifest reference
  context.document.createElement = () => ({
    className: '',
    textContent: '',
    append() {}
  });
  ensureElement('outAllAlgoList').replaceChildren = () => {};
  context.updatePredictionUi({
    selected_algorithm: 'Ridge Regression (L2 Tuned)',
    predicted_monthly_rp: 600000,
    predicted_yearly_rp: 7200000,
    range_min_rp: 520000,
    range_max_rp: 680000,
    reference_algorithm: 'Gradient Boosting (Tuned)',
    reference_monthly_rp: 700000,
    best_algorithm: 'Gradient Boosting (Tuned)',
    skor_kelengkapan_fasilitas: 6,
    indeks_aksesibilitas_lokasi: 72,
    all_predictions: {
      'Ridge Regression (L2 Tuned)': 600000,
      'Gradient Boosting (Tuned)': 700000
    }
  });
  assert.match(elements.get('outSelectedAlgoLabel').textContent, /Ridge Regression \(L2 Tuned\)/);
  assert.match(elements.get('outStandardReference').textContent, /Gradient Boosting \(Tuned\)/);
  assert.match(elements.get('outStandardReference').textContent, /700\.000/);
});
