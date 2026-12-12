const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const { evaluationView } = require('../frontend/js/model_evaluation_helpers.js');

const root = path.resolve(__dirname, '..');
const helperSource = fs.readFileSync(
  path.join(root, 'frontend/js/model_evaluation_helpers.js'),
  'utf8'
);
const appSource = fs.readFileSync(path.join(root, 'frontend/js/app.js'), 'utf8');
const html = fs.readFileSync(path.join(root, 'frontend/index.html'), 'utf8');

function createTab9Context() {
  const elements = new Map();
  const plotCalls = [];

  function ensureElement(key) {
    if (!elements.has(key)) {
      const classes = new Set(['hidden']);
      elements.set(key, {
        textContent: '',
        innerHTML: '',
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
        }
      });
    }
    return elements.get(key);
  }

  const document = {
    getElementById(id) {
      return ensureElement(id);
    },
    querySelector(selector) {
      return ensureElement(selector);
    }
  };

  const context = {
    console: { error() {}, warn() {}, log() {} },
    document,
    window: { addEventListener() {} }
  };

  vm.createContext(context);
  vm.runInContext(helperSource, context);
  vm.runInContext(appSource, context);
  context.Plotly = {
    react(id, data, layout) {
      plotCalls.push({ id, data, layout });
    }
  };

  return { context, elements, plotCalls };
}

test('evaluationView uses holdout only, true diagonal, signed residual, and rejects fallback', () => {
  const data = {
    records: [{ harga_bulanan_norm: 999999 }],
    evaluation: {
      scope: 'holdout_only',
      n_test: 2,
      best_algorithm: 'Gradient Boosting (Tuned)',
      by_model: {
        'Gradient Boosting (Tuned)': [
          { case: 'TEST_001', actual_rp: 100000, predicted_rp: 130000, residual_rp: -30000 },
          { case: 'TEST_002', actual_rp: 200000, predicted_rp: 180000, residual_rp: 20000 }
        ]
      }
    }
  };
  const view = evaluationView(data);
  assert.equal(view.n, 2);
  assert.deepEqual(view.traces[1].x, view.traces[1].y);
  assert.equal(view.worst[0].case, 'TEST_001');
  assert.equal(evaluationView({ records: [{}] }), null);
});

test('Tab 9 HTML loads evaluation helper before app.js and exposes CV MAE and sibling Model Card', () => {
  const helperIdx = html.indexOf('/frontend/js/model_evaluation_helpers.js');
  const appIdx = html.indexOf('/frontend/js/app.js');
  assert.ok(helperIdx > 0 && appIdx > helperIdx, 'model_evaluation_helpers.js must load before app.js');

  const tab9Match = html.match(/<section id="tab9"[\s\S]*?<\/section>/);
  assert.ok(tab9Match, 'Tab 9 section must exist');
  const tab9Html = tab9Match[0];

  for (const id of [
    'tab9EvaluationEmpty',
    'tableMetricsML',
    'plotFeatureImportance',
    'tab9ActualVsPredTitle',
    'plotActualVsPred',
    'tableErrorAnalysis',
    'modelCardProtocol',
    'modelCardBestMetrics',
    'modelCardVersion',
    'modelCardLimitations'
  ]) {
    assert.match(tab9Html, new RegExp(`id="${id}"`), `Missing #${id} in Tab 9`);
  }

  assert.match(tab9Html, /CV MAE \(5-Fold\)/);
  assert.match(
    tab9Html,
    /<\/table>\s*<\/div>\s*<\/div>\s*<div class="card-dark space-y-2 text-xs text-slate-300">/
  );
});

test('renderTab9 renders verified holdout traces, anonymized top-8 errors, CV winner, and ignores filters', () => {
  const { context, elements, plotCalls } = createTab9Context();
  const holdoutRows = Array.from({ length: 10 }, (_, idx) => {
    const actual = 600000 + idx * 50000;
    const residual = (idx % 2 === 0 ? 1 : -1) * (idx + 1) * 15000;
    return {
      case: `TEST_${String(idx + 1).padStart(3, '0')}`,
      actual_rp: actual,
      predicted_rp: actual - residual,
      residual_rp: residual
    };
  });

  context.testPayload = {
    best_algorithm: 'Gradient Boosting (Tuned)',
    model_version: '1.9.1',
    metrics: {
      'Random Forest Regressor (Tuned)': {
        CV_MAE_5Fold: 81915,
        R2: 0.6985,
        MAE: 71504,
        RMSE: 89193,
        MAPE: 10.63
      },
      'Gradient Boosting (Tuned)': {
        CV_MAE_5Fold: 80621,
        R2: 0.6769,
        MAE: 74756,
        RMSE: 92338,
        MAPE: 11.22
      }
    },
    feature_importance: [
      { feature: 'skor_kelengkapan_fasilitas', importance_pct: 57.0 },
      { feature: 'luas_kamar_m2', importance_pct: 16.6 }
    ],
    evaluation_protocol: {
      n_rows: 523,
      n_train: 418,
      n_test: 105,
      cv_folds: 5,
      split_unit: 'property_group',
      selection: 'minimum_mean_training_cv_mae',
      limitations: 'Historical 523 selected with survey-wide IQR.'
    },
    evaluation: {
      scope: 'holdout_only',
      n_test: 10,
      best_algorithm: 'Gradient Boosting (Tuned)',
      by_model: {
        'Gradient Boosting (Tuned)': holdoutRows
      }
    },
    evaluation_error: null,
    records: [{ id_kost: 'KOST_9999', nama_kost: 'RAHASIA_PII', harga_bulanan_norm: 999999 }]
  };

  vm.runInContext(
    'APP_PAYLOAD = testPayload; FILTERED_RECORDS = testPayload.records;',
    context
  );
  context.renderTab9();

  assert.equal(elements.get('tab9EvaluationEmpty').classList.contains('hidden'), true);
  assert.match(elements.get('modelCardBestMetrics').textContent, /Gradient Boosting \(Tuned\)/);
  assert.match(elements.get('modelCardBestMetrics').textContent, /CV MAE/);
  assert.match(elements.get('#tableMetricsML tbody').innerHTML, /Terbaik berdasarkan CV MAE/);
  assert.match(elements.get('tab9ActualVsPredTitle').textContent, /Gradient Boosting \(Tuned\) \(n = 10\)/);

  const scatterCall = plotCalls.find(c => c.id === 'plotActualVsPred');
  assert.ok(scatterCall);
  assert.equal(scatterCall.data.length, 2);
  assert.equal(scatterCall.data[0].x.length, 10);

  const errorHtml = elements.get('#tableErrorAnalysis tbody').innerHTML;
  assert.equal((errorHtml.match(/<tr>/g) || []).length, 8);
  assert.match(errorHtml, /TEST_010/);
  assert.doesNotMatch(errorHtml, /RAHASIA_PII/);
  assert.doesNotMatch(errorHtml, /KOST_9999/);
});

test('renderTab9 displays degraded empty state when evaluation artifact is missing and never falls back to records', () => {
  const { context, elements, plotCalls } = createTab9Context();
  context.testPayload = {
    best_algorithm: 'Gradient Boosting (Tuned)',
    model_version: '1.9.1',
    metrics: {},
    feature_importance: [],
    evaluation: null,
    evaluation_error: 'Holdout artifact hash mismatch',
    records: [
      {
        id_kost: 'KOST_0001',
        nama_kost: 'Kos Rahasia',
        harga_bulanan_norm: 700000,
        pred_rf: 650000,
        abs_error: 50000,
        selisih_rp: 50000
      }
    ]
  };

  vm.runInContext(
    'APP_PAYLOAD = testPayload; FILTERED_RECORDS = testPayload.records;',
    context
  );
  context.renderTab9();

  const emptyEl = elements.get('tab9EvaluationEmpty');
  assert.equal(emptyEl.classList.contains('hidden'), false);
  assert.match(emptyEl.textContent, /Holdout artifact hash mismatch/);
  const scatterCall = plotCalls.find(c => c.id === 'plotActualVsPred');
  assert.ok(scatterCall);
  assert.deepEqual(Array.from(scatterCall.data), []);
  assert.equal(elements.get('#tableErrorAnalysis tbody').innerHTML, '');
});
