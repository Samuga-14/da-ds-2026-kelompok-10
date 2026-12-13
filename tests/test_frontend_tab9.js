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
        style: {},
        children: [],
        replaceChildren(...nodes) {
          this.children = nodes;
        },
        append(...nodes) {
          this.children.push(...nodes);
        },
        classList: {
          add(name) {
            classes.add(name);
          },
          remove(name) {
            classes.delete(name);
          },
          contains(name) {
            return classes.has(name);
          },
          toggle(name, force) {
            if (force === undefined) {
              if (classes.has(name)) classes.delete(name);
              else classes.add(name);
            } else if (force) {
              classes.add(name);
            } else {
              classes.delete(name);
            }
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
    },
    createElement(tag) {
      return ensureElement(Symbol(tag));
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

test('evaluationView supports privacy-safe aggregate bins, residual traces, and rejects small bins or fallback', () => {
  const aggregatePayload = {
    records: [{ harga_bulanan_norm: 999999, nama_kost: 'RAHASIA' }],
    evaluation: {
      scope: 'holdout_only',
      privacy_mode: 'aggregate_public',
      min_bin_size: 10,
      coarsen_rp_step: 5000,
      n_test: 21,
      best_algorithm: 'Gradient Boosting (Tuned)',
      aggregates_by_model: {
        'Gradient Boosting (Tuned)': {
          n_test: 21,
          actual_vs_pred_bins: [
            {
              bin_index: 1,
              bin_label: 'Kelompok 1 (n=11)',
              n: 11,
              actual_mean_rp: 520000,
              predicted_mean_rp: 500000,
              residual_mean_rp: 20000,
              abs_error_mean_rp: 35000
            },
            {
              bin_index: 2,
              bin_label: 'Kelompok 2 (n=10)',
              n: 10,
              actual_mean_rp: 810000,
              predicted_mean_rp: 840000,
              residual_mean_rp: -30000,
              abs_error_mean_rp: 55000
            }
          ]
        }
      }
    }
  };

  const view = evaluationView(aggregatePayload);
  assert.equal(view.mode, 'aggregate_public');
  assert.equal(view.n, 21);
  assert.equal(view.binCount, 2);
  assert.deepEqual(view.traces[1].x, view.traces[1].y);
  assert.equal(view.residualTraces.length, 2);
  assert.deepEqual(view.residualTraces[0].y, [20000, -30000]);
  assert.deepEqual(view.residualTraces[1].y, [0, 0]);
  assert.equal(view.bins[0].bin_label, 'Kelompok 2 (n=10)');

  // Reject bins below minimum k-anonymity threshold
  const smallBinPayload = structuredClone(aggregatePayload);
  smallBinPayload.evaluation.n_test = 19;
  smallBinPayload.evaluation.aggregates_by_model['Gradient Boosting (Tuned)'].actual_vs_pred_bins[0].n = 9;
  assert.equal(evaluationView(smallBinPayload), null);

  // Never fall back to warehouse rows
  assert.equal(evaluationView({ records: [{}] }), null);
});

test('evaluationView also supports authorized individual payload with residual trace', () => {
  const data = {
    records: [{ harga_bulanan_norm: 999999 }],
    evaluation: {
      scope: 'holdout_only',
      privacy_mode: 'individual_authorized',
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
  assert.equal(view.mode, 'individual_authorized');
  assert.equal(view.n, 2);
  assert.deepEqual(view.traces[1].x, view.traces[1].y);
  assert.equal(view.residualTraces.length, 2);
  assert.equal(view.worst[0].case, 'TEST_001');
});

test('Tab 9 HTML loads evaluation helper before app.js and exposes residual plot, CV MAE, and sibling Model Card', () => {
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
    'tab9ResidualTitle',
    'plotResidualHoldout',
    'tab9ErrorPrivacyNote',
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

test('renderTab9 renders aggregate Actual vs Predicted, Residual Plot, and privacy-safe group table without PII', () => {
  const { context, elements, plotCalls } = createTab9Context();
  const bins = Array.from({ length: 5 }, (_, idx) => ({
    bin_index: idx + 1,
    bin_label: `Kelompok ${idx + 1} (n=10)`,
    n: 10,
    actual_mean_rp: 550000 + idx * 70000,
    predicted_mean_rp: 540000 + idx * 65000,
    residual_mean_rp: (idx % 2 === 0 ? 1 : -1) * (10000 + idx * 5000),
    abs_error_mean_rp: 30000 + idx * 10000
  }));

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
      privacy_mode: 'aggregate_public',
      individual_access_restricted: true,
      min_bin_size: 10,
      n_test: 50,
      best_algorithm: 'Gradient Boosting (Tuned)',
      aggregates_by_model: {
        'Gradient Boosting (Tuned)': {
          n_test: 50,
          actual_vs_pred_bins: bins
        }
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
  assert.match(elements.get('#tableMetricsML tbody').innerHTML, /Terbaik berdasarkan CV MAE/);
  assert.match(
    elements.get('tab9ActualVsPredTitle').textContent,
    /5 kelompok agregat, n = 50/
  );
  assert.match(
    elements.get('tab9ResidualTitle').textContent,
    /Residual Plot Holdout — Gradient Boosting \(Tuned\)/
  );

  const scatterCall = plotCalls.find(c => c.id === 'plotActualVsPred');
  assert.ok(scatterCall);
  assert.equal(scatterCall.data.length, 2);
  assert.equal(scatterCall.data[0].x.length, 5);

  const residualCall = plotCalls.find(c => c.id === 'plotResidualHoldout');
  assert.ok(residualCall, 'plotResidualHoldout must be rendered');
  assert.equal(residualCall.data.length, 2);
  assert.equal(residualCall.data[0].x.length, 5);
  assert.deepEqual(Array.from(residualCall.data[1].y), [0, 0]);

  const errorHtml = elements.get('#tableErrorAnalysis tbody').innerHTML;
  assert.equal((errorHtml.match(/<tr>/g) || []).length, 5);
  assert.match(errorHtml, /Kelompok 5 \(n=10\)/);
  assert.doesNotMatch(errorHtml, /RAHASIA_PII/);
  assert.doesNotMatch(errorHtml, /KOST_9999/);
  assert.doesNotMatch(errorHtml, /TEST_001/);
});

test('renderTab9 clears both scatter and residual plots in degraded state and never falls back to records', () => {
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

  const residualCall = plotCalls.find(c => c.id === 'plotResidualHoldout');
  assert.ok(residualCall);
  assert.deepEqual(Array.from(residualCall.data), []);

  assert.equal(elements.get('#tableErrorAnalysis tbody').innerHTML, '');
});

test('renderTab9 renders aggregate charts cleanly when public row_access_restricted is true and records is empty', () => {
  const { context, elements, plotCalls } = createTab9Context();
  const bins = Array.from({ length: 10 }, (_, idx) => ({
    bin_index: idx + 1,
    bin_label: `Kelompok ${idx + 1} (n=${idx < 5 ? 11 : 10})`,
    n: idx < 5 ? 11 : 10,
    actual_mean_rp: 500000 + idx * 40000,
    predicted_mean_rp: 505000 + idx * 35000,
    residual_mean_rp: -5000 + idx * 5000,
    abs_error_mean_rp: 40000
  }));

  context.testPayload = {
    privacy_mode: 'public_aggregate_only',
    row_access_restricted: true,
    total_records: 557,
    best_algorithm: 'Gradient Boosting (Tuned)',
    model_version: '1.9.1',
    metrics: {
      'Gradient Boosting (Tuned)': {
        CV_MAE_5Fold: 80621,
        R2: 0.6769,
        MAE: 74756,
        RMSE: 92338,
        MAPE: 11.22
      }
    },
    feature_importance: [{ feature: 'skor_kelengkapan_fasilitas', importance_pct: 57.0 }],
    evaluation: {
      scope: 'holdout_only',
      privacy_mode: 'aggregate_public',
      individual_access_restricted: true,
      min_bin_size: 10,
      coarsen_rp_step: 5000,
      n_test: 105,
      best_algorithm: 'Gradient Boosting (Tuned)',
      aggregates_by_model: {
        'Gradient Boosting (Tuned)': {
          n_test: 105,
          actual_vs_pred_bins: bins
        }
      }
    },
    evaluation_error: null,
    records: []
  };

  vm.runInContext('APP_PAYLOAD = testPayload; ALL_RECORDS = []; FILTERED_RECORDS = [];', context);
  context.renderTab9();

  assert.equal(elements.get('tab9EvaluationEmpty').classList.contains('hidden'), true);
  const scatterCall = plotCalls.find(c => c.id === 'plotActualVsPred');
  const residualCall = plotCalls.find(c => c.id === 'plotResidualHoldout');
  assert.equal(scatterCall.data[0].x.length, 10);
  assert.equal(residualCall.data[0].x.length, 10);
});

test('renderTab3 renders public aggregate distributions and area-price groups when row_access_restricted is true', () => {
  const { context, plotCalls } = createTab9Context();
  context.testPayload = {
    privacy_mode: 'public_aggregate_only',
    row_access_restricted: true,
    total_records: 557,
    records: [],
    survey_eda: {
      privacy_mode: 'aggregate_public',
      quality: {
        raw_rows: 569,
        accepted_rows: 557,
        model_ready: 523,
        outliers: 27,
        logical_duplicates: 0
      },
      price_histogram: {
        counts: [50, 200, 207, 100],
        edges: [200000, 500000, 800000, 1100000, 1400000],
        median: 675000
      },
      kategori_penghuni: [
        { label: 'Putri', median: 650000, count: 220 },
        { label: 'Campur', median: 700000, count: 337 }
      ],
      area_price_bins: [
        { bin_index: 1, bin_label: 'Kelompok Luas 1 (n=279)', n: 279, area_mean_m2: 9.5, price_mean_rp: 560000 },
        { bin_index: 2, bin_label: 'Kelompok Luas 2 (n=278)', n: 278, area_mean_m2: 14.5, price_mean_rp: 785000 }
      ],
      facility_groups: {
        AC: { 'Ada AC': { median: 950000, count: 60 }, 'Tidak ada AC': { median: 650000, count: 497 } },
        'Wi-Fi': { 'Ada Wi-Fi': { median: 750000, count: 340 }, 'Tanpa Wi-Fi': { median: 550000, count: 217 } },
        'Kamar mandi': { 'KM dalam': { median: 700000, count: 410 }, 'KM luar/lainnya': { median: 500000, count: 147 } }
      },
      outlier: {
        n_total: 557,
        outlier_count: 27,
        q1_rp: 550000,
        median_rp: 675000,
        q3_rp: 800000,
        lower_fence_rp: 175000,
        upper_fence_rp: 1175000
      }
    }
  };

  vm.runInContext("APP_PAYLOAD = testPayload; ALL_RECORDS = []; FILTERED_RECORDS = []; CURRENT_DATA_SOURCE = 'api';", context);
  context.renderTab3();

  const furniturCall = plotCalls.find(c => c.id === 'plotFurnitur');
  assert.ok(furniturCall, 'plotFurnitur must render grouped area-price bins');
  assert.equal(furniturCall.data.length, 2);
  assert.deepEqual(Array.from(furniturCall.data[1].x), [9.5, 14.5]);
  assert.deepEqual(Array.from(furniturCall.data[1].y), [560000, 785000]);

  const boxCall = plotCalls.find(c => c.id === 'plotPriceOutlierBox');
  assert.ok(boxCall, 'plotPriceOutlierBox must render precomputed IQR summary box');
  assert.deepEqual(Array.from(boxCall.data[0].median), [675000]);
});
