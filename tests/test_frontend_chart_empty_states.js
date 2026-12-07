const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');
const appSource = fs.readFileSync(path.join(root, 'frontend/js/app.js'), 'utf8');
const html = fs.readFileSync(path.join(root, 'frontend/index.html'), 'utf8');
const chartIds = [
  'plotKategoriDonut',
  'plotTreemapWilayah',
  'plotTahunSewa',
  'plotTipeTarif',
  'plotHeatmapKorelasi',
  'plotScatterJarak'
];

function createElement() {
  const classes = new Set(['hidden']);
  return {
    textContent: '',
    innerHTML: '',
    classList: {
      toggle(name, force) {
        if (force) classes.add(name);
        else classes.delete(name);
      },
      contains(name) {
        return classes.has(name);
      }
    },
    replaceChildren() {}
  };
}

function createContext() {
  const elements = new Map();
  const calls = [];
  const document = {
    getElementById(id) {
      if (!elements.has(id)) elements.set(id, createElement());
      return elements.get(id);
    },
    querySelector(selector) {
      if (!elements.has(selector)) elements.set(selector, createElement());
      return elements.get(selector);
    },
    createElement() {
      return createElement();
    }
  };
  const context = { console, document, window: { addEventListener() {} } };
  vm.createContext(context);
  vm.runInContext(appSource, context);
  context.Plotly = {
    react(id, data) {
      calls.push({ id, data });
    }
  };
  return { context, elements, calls };
}

function setRows(context, rows) {
  context.rowsForTest = rows;
  vm.runInContext('ALL_RECORDS = rowsForTest; FILTERED_RECORDS = rowsForTest;', context);
}

function chartRow(overrides = {}) {
  return {
    harga_bulanan_norm: 500000,
    harga_sewa: 500000,
    sewa_tahunan_bulanan: 'bulanan',
    tahun_mulai_sewa: '2024',
    jumlah_lantai: 2,
    luas_kamar_m2: 12,
    kategori_penghuni: 'putra',
    tipe_kamar_mandi: 'dalam',
    ac_non_ac: 'non-ac',
    wifi: 'ada',
    wifi_non_wifi: 'wifi',
    kecamatan: 'Laguboti',
    desa_kelurahan: 'Lumban Bagasan',
    nama_kost: 'Kos Contoh',
    skor_kelengkapan_fasilitas: 0,
    indeks_aksesibilitas_lokasi: 70,
    jarak_ke_kampus_kantor_sekolah_terdekat_km: 0,
    jarak_ke_pasar_km: 1,
    jarak_krusial_km: 0,
    jarak_ke_jalan_raya_m: 5,
    ...overrides
  };
}

test('all six chart containers and empty-state elements are unique in the HTML', () => {
  for (const id of chartIds) {
    assert.equal((html.match(new RegExp(`id="${id}"`, 'g')) || []).length, 1, `${id} is declared once`);
    assert.equal((html.match(new RegExp(`id="${id}Empty"`, 'g')) || []).length, 1, `${id}Empty is declared once`);
    assert.match(html, new RegExp(`<div id="${id}Empty" class="chart-empty-state hidden" role="status"></div>`));
  }
});

test('Issue 30 distance analysis figures are present and served from generated report assets', () => {
  const figurePaths = [
    'reports/figures/issue-30/01_korelasi_spearman_7_jarak_meter.png',
    'reports/figures/issue-30/02_tarif_berdasarkan_klasifikasi_jarak.png'
  ];
  assert.match(html, /id="issue30DistanceAnalysisTitle"/);
  for (const figurePath of figurePaths) {
    assert.ok(fs.existsSync(path.join(root, figurePath)), `${figurePath} exists`);
    assert.ok(html.includes(`src="/${figurePath}"`), `${figurePath} is embedded in the product UI`);
  }
});

test('Plotly targets are declared once and have one renderer', () => {
  const targets = [...appSource.matchAll(/Plotly\.react\('([^']+)'/g)].map(([, id]) => id);
  assert.equal(new Set(targets).size, targets.length, 'Plotly target IDs are not duplicated');
  for (const id of targets) {
    assert.equal((html.match(new RegExp(`id="${id}"`, 'g')) || []).length, 1, `${id} exists once in HTML`);
  }
});

test('the category chart switches between empty and valid filtered data', () => {
  const { context, elements, calls } = createContext();
  setRows(context, []);
  context.renderTab1();
  assert.equal(elements.get('plotKategoriDonut').classList.contains('hidden'), true);
  assert.ok(elements.get('plotKategoriDonutEmpty').textContent);

  setRows(context, [chartRow({ ac_non_ac: 'ac' })]);
  context.renderTab1();
  assert.equal(elements.get('plotKategoriDonut').classList.contains('hidden'), false);
  assert.equal(elements.get('plotKategoriDonutEmpty').textContent, '');
  assert.ok(calls.some(call => call.id === 'plotKategoriDonut'));

  setRows(context, [{ ...chartRow(), harga_bulanan_norm: NaN }]);
  context.renderTab1();
  assert.equal(elements.get('plotKategoriDonut').classList.contains('hidden'), true);
  assert.ok(elements.get('plotKategoriDonutEmpty').textContent);
});

test('treemap, year, and floor charts handle empty then valid data', () => {
  const { context, elements, calls } = createContext();
  setRows(context, []);
  context.renderTab2();
  for (const id of ['plotTreemapWilayah', 'plotTahunSewa', 'plotTipeTarif']) {
    assert.equal(elements.get(id).classList.contains('hidden'), true, id);
    assert.ok(elements.get(`${id}Empty`).textContent, id);
  }

  setRows(context, [
    chartRow(),
    chartRow({
      harga_bulanan_norm: 600000,
      harga_sewa: 600000,
      luas_kamar_m2: 15,
      tahun_mulai_sewa: '2025',
      jumlah_lantai: 2,
      ac_non_ac: 'ac',
      skor_kelengkapan_fasilitas: 2,
      indeks_aksesibilitas_lokasi: 65,
      jarak_ke_kampus_kantor_sekolah_terdekat_km: 0.5,
      jarak_ke_pasar_km: 2,
      jarak_krusial_km: 1,
      jarak_ke_jalan_raya_m: 10
    })
  ]);
  context.renderTab2();
  for (const id of ['plotTreemapWilayah', 'plotTahunSewa', 'plotTipeTarif']) {
    assert.equal(elements.get(id).classList.contains('hidden'), false, id);
    assert.equal(elements.get(`${id}Empty`).textContent, '', id);
    assert.ok(calls.some(call => call.id === id), id);
  }

  setRows(context, [
    chartRow({ harga_bulanan_norm: null, jumlah_lantai: Infinity }),
    chartRow({ harga_bulanan_norm: 'not-a-number', jumlah_lantai: '' })
  ]);
  context.renderTab2();
  for (const id of ['plotTreemapWilayah', 'plotTahunSewa', 'plotTipeTarif']) {
    assert.equal(elements.get(id).classList.contains('hidden'), true, id);
    assert.ok(elements.get(`${id}Empty`).textContent, id);
  }
});

test('heatmap keeps missing values missing and scatter filters invalid coordinates', () => {
  const { context, elements, calls } = createContext();
  setRows(context, []);
  context.renderTab4();
  for (const id of ['plotHeatmapKorelasi', 'plotScatterJarak']) {
    assert.equal(elements.get(id).classList.contains('hidden'), true, id);
    assert.ok(elements.get(`${id}Empty`).textContent, id);
  }

  const partialRows = [
    chartRow({ harga_bulanan_norm: 500000, skor_kelengkapan_fasilitas: null }),
    chartRow({
      harga_bulanan_norm: 600000,
      skor_kelengkapan_fasilitas: 2,
      ac_non_ac: 'ac',
      jarak_ke_kampus_kantor_sekolah_terdekat_km: 0.5
    }),
    chartRow({
      harga_bulanan_norm: 700000,
      skor_kelengkapan_fasilitas: 'not-a-number',
      luas_kamar_m2: NaN,
      jarak_ke_kampus_kantor_sekolah_terdekat_km: Infinity
    })
  ];
  assert.equal(context.pearsonCorr([
    { x: null, y: 0 },
    { x: undefined, y: 1 },
    { x: NaN, y: 2 },
    { x: Infinity, y: 3 },
    { x: 0, y: 0 },
    { x: 1, y: 1 }
  ], 'x', 'y'), 1);
  assert.equal(context.pearsonCorr([{ x: null, y: 1 }, { x: 'bad', y: 2 }], 'x', 'y'), null);

  setRows(context, partialRows);
  context.renderTab4();
  assert.equal(elements.get('plotHeatmapKorelasi').classList.contains('hidden'), false);
  assert.equal(elements.get('plotScatterJarak').classList.contains('hidden'), false);
  const heatmap = calls.find(call => call.id === 'plotHeatmapKorelasi').data[0];
  assert.equal(heatmap.z[0][1], null, 'correlation uses only complete pairs, not zero imputation');
  const scatter = calls.find(call => call.id === 'plotScatterJarak').data;
  assert.deepEqual(Array.from(scatter, trace => trace.x.length), [1, 1]);
  assert.ok(scatter.every(trace => trace.x.every(Number.isFinite) && trace.y.every(Number.isFinite)));

  setRows(context, [chartRow({
    harga_bulanan_norm: null,
    jarak_ke_kampus_kantor_sekolah_terdekat_km: NaN,
    skor_kelengkapan_fasilitas: undefined,
    luas_kamar_m2: Infinity,
    indeks_aksesibilitas_lokasi: 'invalid',
    jarak_ke_pasar_km: null,
    jarak_krusial_km: undefined,
    jarak_ke_jalan_raya_m: NaN
  })]);
  context.renderTab4();
  for (const id of ['plotHeatmapKorelasi', 'plotScatterJarak']) {
    assert.equal(elements.get(id).classList.contains('hidden'), true, id);
    assert.ok(elements.get(`${id}Empty`).textContent, id);
  }
});

test('area-price chart overlays a linear trend only when area varies', () => {
  const { context, calls } = createContext();
  vm.runInContext('APP_PAYLOAD.survey_eda = {}', context);
  setRows(context, [
    chartRow({ luas_kamar_m2: 12, harga_bulanan_norm: 500000 }),
    chartRow({ luas_kamar_m2: 15, harga_bulanan_norm: 600000 })
  ]);
  context.renderTab3();

  let chart = calls.find(call => call.id === 'plotFurnitur');
  assert.equal(chart.data.length, 2);
  assert.equal(chart.data[0].mode, 'lines');
  assert.deepEqual(Array.from(chart.data[0].x), [12, 15]);
  assert.ok(Math.abs(chart.data[0].y[0] - 500000) < 1e-6);
  assert.ok(Math.abs(chart.data[0].y[1] - 600000) < 1e-6);
  assert.match(chart.data[0].name, /r = 1\.00/);
  assert.equal(chart.data[1].mode, 'markers');

  setRows(context, [
    chartRow({ luas_kamar_m2: 12, harga_bulanan_norm: 500000 }),
    chartRow({ luas_kamar_m2: 12, harga_bulanan_norm: 600000 })
  ]);
  context.renderTab3();
  chart = calls.filter(call => call.id === 'plotFurnitur').pop();
  assert.equal(chart.data.length, 1, 'constant area has no estimable linear trend');
  assert.equal(chart.data[0].mode, 'markers');
});

test('water-source chart shows dynamic bathroom-price medians in an IDR heatmap', () => {
  const { context, elements, calls } = createContext();
  vm.runInContext('APP_PAYLOAD.survey_eda = {}', context);
  setRows(context, [
    chartRow({ sumber_air_utama: 'Air PDAM', tipe_kamar_mandi: 'dalam', harga_bulanan_norm: 500000 }),
    chartRow({ sumber_air_utama: 'Air PDAM', tipe_kamar_mandi: 'dalam', harga_bulanan_norm: 700000 }),
    chartRow({ sumber_air_utama: 'Air PDAM', tipe_kamar_mandi: 'luar', harga_bulanan_norm: 'invalid' }),
    chartRow({ sumber_air_utama: 'Air Sumur Bor', tipe_kamar_mandi: 'luar', harga_bulanan_norm: 800000 }),
    chartRow({ sumber_air_utama: 'Air Gunung', tipe_kamar_mandi: 'dalam', harga_bulanan_norm: null })
  ]);
  context.renderTab3();

  const chart = calls.find(call => call.id === 'plotSumberAirTarif').data[0];
  assert.equal(chart.type, 'heatmap');
  assert.deepEqual(Array.from(chart.x), ['KM Dalam', 'KM Luar']);
  assert.deepEqual(Array.from(chart.y), ['Air Gunung', 'Air PDAM', 'Air Sumur Bor']);

  const pdamRow = Array.from(chart.y).indexOf('Air PDAM');
  assert.equal(chart.z[pdamRow][0], 600000);
  assert.equal(chart.z[pdamRow][1], null, 'invalid prices do not create a median');
  assert.deepEqual(Array.from(chart.customdata[pdamRow]), [2, 0]);
  assert.equal(chart.text[pdamRow][0], 'Rp 600.000');
  assert.equal(chart.text[pdamRow][1], 'Tidak tersedia');
  assert.equal(chart.hoverongaps, true);
  assert.equal(chart.colorbar.tickprefix, 'Rp ');
  assert.match(chart.hovertemplate, /%{y}.*%{x}.*%{text}.*%{customdata}/);
  assert.equal(elements.get('plotSumberAirTarifEmpty').textContent, '');
});
