const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');
const html = fs.readFileSync(path.join(root, 'frontend/index.html'), 'utf8');
const appSource = fs.readFileSync(path.join(root, 'frontend/js/app.js'), 'utf8');

function visibleTextFromHtml(source) {
  return source
    .replace(/<script[\s\S]*?<\/script>/gi, ' ')
    .replace(/<style[\s\S]*?<\/style>/gi, ' ')
    .replace(/<!--[\s\S]*?-->/g, ' ')
    .replace(/<[^>]+>/g, ' ')
    .replace(/\s+/g, ' ');
}

test('Issue #116: visible HTML text contains no legacy 600/480/120/509/556/923 counts or old DB name', () => {
  const visible = visibleTextFromHtml(html);
  assert.doesNotMatch(visible, /\btobakost_dw\.db\b/i, 'Old DB name tobakost_dw.db must not appear');
  assert.match(visible, /tobakost_survey_warehouse\.db/, 'Active DB name must appear in Tab 10');

  for (const stalePattern of [
    /\b600\s+(?:data|kos|unit|observasi|sampel|baris)/i,
    /\b480\s+(?:data|latih|train|baris|sampel)/i,
    /\b120\s+(?:data|uji|test|baris|sampel)/i,
    /\b509\s+(?:data|baris|observasi|model-ready)/i,
    /\b556\s+(?:data|baris|observasi|accepted)/i,
    /\b923\s+(?:data|unit|kos|observasi)/i,
    /Database\s*\(523\s+Data\)/i
  ]) {
    assert.doesNotMatch(visible, stalePattern, `Stale label matched: ${stalePattern}`);
  }

  // Distinguish 557 accepted, 523 model-ready, and 105 holdout explicitly
  assert.match(visible, /557\s+observasi/i);
  assert.match(visible, /523\s+(?:data\s+siap\s+model|model-ready)/i);
  assert.match(visible, /105\s+(?:observasi\s+uji|holdout)/i);
});

test('Issue #116: APP_PAYLOAD starts empty and syncWithBackendApi handles loading, empty, error, and 557 accepted', async () => {
  const elements = new Map();
  function ensureElement(id) {
    if (!elements.has(id)) {
      const classes = new Set(['hidden']);
      elements.set(id, {
        textContent: '',
        innerHTML: '',
        title: '',
        className: '',
        value: '',
        options: [
          { value: 'Gradient Boosting (Tuned)', textContent: 'Gradient Boosting (Tuned)' },
          { value: 'Linear Regression (Baseline)', textContent: 'Multiple Linear Regression (MLR)' }
        ],
        classList: {
          add(c) { classes.add(c); },
          remove(c) { classes.delete(c); },
          contains(c) { return classes.has(c); },
          toggle(c, f) { if (f) classes.add(c); else classes.delete(c); }
        },
        replaceChildren() {},
        append() {}
      });
    }
    return elements.get(id);
  }

  let analyticsImpl = async () => ({
    ok: false,
    status: 503,
    async json() { return { message: 'Warehouse sementara tidak tersedia' }; }
  });

  const context = {
    console: { error() {}, warn() {}, log() {} },
    document: {
      getElementById(id) { return ensureElement(id); },
      querySelector(sel) { return ensureElement(sel); },
      querySelectorAll() { return []; },
      createElement(tag) { return ensureElement(Symbol(tag)); }
    },
    window: { addEventListener() {} },
    TobaKostApi: {
      analytics() { return analyticsImpl(); },
      async issue44() { return { ok: true, async json() { return { records: [] }; } }; },
      async predict() { return { ok: true, async json() { return { status: 'ok', all_predictions: {} }; } }; }
    }
  };

  vm.createContext(context);
  vm.runInContext(appSource, context);
  context.populateGlobalFilterOptions = () => {};
  context.applyGlobalFilter = () => {};
  context.runPredictionCalculator = async () => {};

  // 1. Initial state before API sync: APP_PAYLOAD starts empty (no embedded 600 snapshot)
  assert.equal(vm.runInContext('ALL_RECORDS.length', context), 0);
  assert.equal(vm.runInContext('CURRENT_DATA_SOURCE', context), 'unavailable');

  // 2. API HTTP 503 error state
  await context.syncWithBackendApi();
  assert.equal(elements.get('apiLoadingNotice').classList.contains('hidden'), true);
  assert.match(elements.get('apiBadge').textContent, /Data belum dapat dimuat/i);
  assert.doesNotMatch(elements.get('apiFallbackNotice').className, /\bhidden\b/);
  assert.match(elements.get('apiFallbackNotice').textContent, /Muat ulang halaman/i);

  // 3. Normal 557 accepted aggregate public response
  analyticsImpl = async () => ({
    ok: true,
    status: 200,
    async json() {
      return {
        status: 'ok',
        privacy_mode: 'public_aggregate_only',
        row_access_restricted: true,
        total_records: 557,
        best_algorithm: 'Gradient Boosting (Tuned)',
        records: []
      };
    }
  });
  await context.syncWithBackendApi();
  assert.equal(elements.get('apiLoadingNotice').classList.contains('hidden'), true);
  assert.match(elements.get('apiBadge').textContent, /557 observasi/);
  assert.deepEqual(elements.get('predAlgo').options[1], {
    value: 'Linear Regression (Baseline)',
    textContent: 'Multiple Linear Regression (MLR)'
  });
  assert.match(elements.get('apiFallbackNotice').className, /\bhidden\b/);
});
