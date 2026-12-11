const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');
const appSource = fs.readFileSync(path.join(root, 'frontend/js/app.js'), 'utf8');
const html = fs.readFileSync(path.join(root, 'frontend/index.html'), 'utf8');

function createElement(id) {
  const classes = new Set();
  const options = [];
  return {
    id,
    value: id === 'sliderBudget' ? '700000' : 'ALL',
    checked: false,
    textContent: '',
    innerHTML: '',
    dataset: {},
    options,
    classList: {
      toggle(name, force) {
        if (force) classes.add(name);
        else classes.delete(name);
      },
      contains(name) {
        return classes.has(name);
      }
    },
    appendChild(option) {
      options.push(option);
    }
  };
}

function createFinderContext() {
  const elements = new Map();
  const typeButtons = [];
  const tbody = createElement('tableFinder tbody');
  const document = {
    getElementById(id) {
      if (!elements.has(id)) elements.set(id, createElement(id));
      return elements.get(id);
    },
    querySelector(selector) {
      if (selector === '#tableFinder tbody') return tbody;
      return createElement(selector);
    },
    querySelectorAll(selector) {
      if (selector === '[data-kost-type]') return typeButtons;
      return [];
    },
    createElement(tag) {
      return tag === 'option'
        ? { value: '', textContent: '' }
        : createElement(tag);
    }
  };
  const context = {
    console,
    document,
    window: { addEventListener() {} }
  };
  vm.createContext(context);
  vm.runInContext(appSource, context);
  context.typeButtons = typeButtons;
  context.tbody = tbody;
  return { context, elements };
}

function setRows(context, rows) {
  context.rowsForTest = rows;
  vm.runInContext(
    'ALL_RECORDS = rowsForTest; FILTERED_RECORDS = rowsForTest; CURRENT_DATA_SOURCE = "api";',
    context
  );
}

function finderRow(overrides = {}) {
  return {
    id_kost: 'TOBA_001',
    nama_kost: 'Kos Contoh',
    kecamatan: 'Balige',
    desa_kelurahan: 'Balige I',
    kategori_penghuni: 'Putri',
    jenis_kos: 'ekonomi',
    luas_kamar_m2: 12,
    tipe_kamar_mandi: 'dalam',
    ac_non_ac: 'ac',
    wifi_non_wifi: 'wifi',
    harga_bulanan_norm: 600000,
    pred_rf: 650000,
    selisih_persen: -7.69,
    status_kewajaran: 'Underpriced (Sangat Hemat)',
    ...overrides
  };
}

test('Kos Finder budget and district controls use the active API source', () => {
  assert.match(html, /id="sliderBudget"[^>]*min="400000"[^>]*max="700000"[^>]*step="25000"[^>]*value="700000"/);
  assert.match(html, /id="finderKecamatan"[^>]*onchange="runKostFinder\(\)"/);

  const { context, elements } = createFinderContext();
  setRows(context, [
    finderRow({ id_kost: 'B1', kecamatan: 'Balige' }),
    finderRow({ id_kost: 'L1', kecamatan: 'Laguboti' })
  ]);

  context.runKostFinder();
  assert.deepEqual(
    Array.from(elements.get('finderKecamatan').options, option => option.value),
    ['ALL', 'Balige', 'Laguboti']
  );

  elements.get('finderKecamatan').value = 'Balige';
  context.runKostFinder();
  assert.match(context.tbody.innerHTML, /B1/);
  assert.doesNotMatch(context.tbody.innerHTML, /L1/);
});

test('Kos Finder combines budget, district, Wi-Fi, KM Dalam, and AC filters', () => {
  const { context, elements } = createFinderContext();
  setRows(context, [
    finderRow({ id_kost: 'MATCH', harga_bulanan_norm: 650000 }),
    finderRow({ id_kost: 'OVER_BUDGET', harga_bulanan_norm: 700001 }),
    finderRow({ id_kost: 'NO_AC', ac_non_ac: 'non-ac' }),
    finderRow({ id_kost: 'NO_WIFI', wifi_non_wifi: 'non-wifi' }),
    finderRow({ id_kost: 'NO_KM', tipe_kamar_mandi: 'luar' }),
    finderRow({ id_kost: 'OTHER_DISTRICT', kecamatan: 'Laguboti' })
  ]);

  context.document.getElementById('sliderBudget').value = '700000';
  context.document.getElementById('finderKecamatan').value = 'Balige';
  context.document.getElementById('chkKmDalam').checked = true;
  context.document.getElementById('chkWifi').checked = true;
  context.document.getElementById('chkAc').checked = true;

  context.runKostFinder();

  assert.equal(elements.get('finderResultCount').textContent, 'Ditemukan 1 unit kos sesuai kriteria');
  assert.match(context.tbody.innerHTML, /MATCH/);
  for (const id of ['OVER_BUDGET', 'NO_AC', 'NO_WIFI', 'NO_KM', 'OTHER_DISTRICT']) {
    assert.doesNotMatch(context.tbody.innerHTML, new RegExp(id));
  }
});

test('Kos Finder sorts by backend selisih_persen and displays backend status', () => {
  const { context, elements } = createFinderContext();
  setRows(context, [
    finderRow({
      id_kost: 'OVER',
      harga_bulanan_norm: 700000,
      pred_rf: 650000,
      selisih_persen: 7.69,
      status_kewajaran: 'Overpriced (Kemahalan)'
    }),
    finderRow({
      id_kost: 'FAIR',
      harga_bulanan_norm: 650000,
      pred_rf: 650000,
      selisih_persen: 0,
      status_kewajaran: 'Fair Price (Harga Wajar)'
    }),
    finderRow({
      id_kost: 'UNDER',
      harga_bulanan_norm: 600000,
      pred_rf: 650000,
      selisih_persen: -7.69,
      status_kewajaran: 'Underpriced (Sangat Hemat)'
    })
  ]);

  context.runKostFinder();

  assert.ok(context.tbody.innerHTML.indexOf('UNDER') < context.tbody.innerHTML.indexOf('FAIR'));
  assert.ok(context.tbody.innerHTML.indexOf('FAIR') < context.tbody.innerHTML.indexOf('OVER'));
  assert.match(context.tbody.innerHTML, /Rp 600\.000/);
  assert.match(context.tbody.innerHTML, /Rp 650\.000/);
  assert.match(context.tbody.innerHTML, /Underpriced \(Sangat Hemat\)/);
  assert.match(context.tbody.innerHTML, /Fair Price \(Harga Wajar\)/);
  assert.match(context.tbody.innerHTML, /Overpriced \(Kemahalan\)/);
});

test('Kos Finder keeps empty-state summary and does not raise budget for executive type', () => {
  const { context, elements } = createFinderContext();
  setRows(context, []);

  context.runKostFinder();
  assert.equal(elements.get('finderResultCount').textContent, 'Ditemukan 0 unit kos sesuai kriteria');
  assert.match(elements.get('kostTypeSummary').innerHTML, /Tidak ada kos yang cocok/);
  assert.equal(context.tbody.innerHTML, '');

  context.document.getElementById('sliderBudget').value = '500000';
  context.setKostTypeFilter('eksekutif');
  assert.equal(elements.get('sliderBudget').value, '500000');
});
