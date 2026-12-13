const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');
const appSource = fs.readFileSync(path.join(root, 'frontend/js/app.js'), 'utf8');
const html = fs.readFileSync(path.join(root, 'frontend/index.html'), 'utf8');
const chartIds = [
  'plotFacilityPrevalence',
  'plotBoxKecamatan',
  'plotDistribusiLuasKamar',
  'plotTahunSewa',
  'plotPeriodeSewa',
  'plotTipeTarif',
  'plotFacilityPriceComparison',
  'plotPriceOutlierBox',
  'plotFasilitasTarif',
  'plotQualityOverview',
  'plotListrikParkirTarif',
  'plotStatusMedian',
  'plotStatusMean',
  'plotKategoriKecamatanMedian',
  'plotKategoriKecamatanMean',
  'plotHeatmapKorelasi',
  'plotScatterJarak',
  'plotJarakTarif',
  'plotIssue30Spearman',
  'plotIssue30DistanceTiers'
];

function createElement() {
  const classes = new Set(['hidden']);
  return {
    textContent: '',
    innerHTML: '',
    style: {},
    children: [],
    classList: {
      toggle(name, force) {
        if (force) classes.add(name);
        else classes.delete(name);
      },
      contains(name) {
        return classes.has(name);
      }
    },
    replaceChildren(...nodes) {
      this.children = nodes;
    },
    append(...nodes) {
      this.children.push(...nodes);
    }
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
    querySelectorAll() {
      return [];
    },
    createElement() {
      return createElement();
    }
  };
  const context = { console, document, window: { addEventListener() {} } };
  vm.createContext(context);
  vm.runInContext(appSource, context);
  context.Plotly = {
    react(id, data, layout) {
      calls.push({ id, data, layout });
    }
  };
  return { context, elements, calls };
}

function setRows(context, rows) {
  context.rowsForTest = rows;
  vm.runInContext(
    "ALL_RECORDS = rowsForTest; FILTERED_RECORDS = rowsForTest; CURRENT_DATA_SOURCE = 'api';",
    context
  );
}

test('public district focus only uses published aggregates and keeps the summary query fixed', () => {
  const { context, calls } = createContext();
  setRows(context, []);
  vm.runInContext(`
    APP_PAYLOAD = { row_access_restricted: true, survey_eda: { kecamatan: [
      { label: 'Balige', count: 12, median: 600000 },
      { label: 'Kelompok kecil', count: 4, median: 500000 }
    ] } };
    document.getElementById('filterKecamatan').value = 'Balige';
    renderPublicDistrictTreemap();
  `, context);
  assert.equal(Object.keys(context.getSummaryFilters()).length, 0);
  const tree = calls.find(call => call.id === 'plotPublicDistrictTree');
  assert.equal(tree.data[0].type, 'treemap');
  assert.deepEqual(Array.from(tree.data[0].labels), ['Kabupaten Toba', 'Balige']);
});

test('distance coverage suppresses small cells and median panels share a price axis', () => {
  const { context, calls } = createContext();
  setRows(context, []);
  vm.runInContext(`
    APP_PAYLOAD = { row_access_restricted: true };
    const tiers = [
      { classification: 'Sangat Dekat (<= 500 m)', n: 10, median: 600000, q1: 500000, q3: 700000 },
      { classification: 'Dekat (501 - 1000 m)', n: 3, median: 800000, q1: 700000, q3: 900000 }
    ];
    renderIssue30DistanceCharts({ spearman_correlations: [], tier_statistics: {
      klasifikasi_jarak_jalan_raya: tiers,
      klasifikasi_jarak_pasar_minimarket: tiers
    } });
  `, context);
  const heatmap = calls.find(call => call.id === 'plotHeatmapKorelasi');
  assert.deepEqual(Array.from(heatmap.data[0].z[0]), [10, null, null, null]);
  const panels = calls.find(call => call.id === 'plotIssue30DistanceTiers');
  assert.equal(panels.layout.yaxis2.matches, 'y');
  assert.equal(panels.data[0].x.length, 1);
  assert.equal(panels.data[1].xaxis, 'x2');
});

function chartRow(overrides = {}) {
  return {
    kode_unit_kos: 'TOBA_001',
    harga_bulanan_norm: 500000,
    harga_sewa: 500000,
    sewa_tahunan_bulanan: 'bulanan',
    periode_sewa: 'per bulan',
    tahun_mulai_sewa: '2024',
    jumlah_lantai: 2,
    kategori_lantai: '2',
    accepted_for_analysis: 1,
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
    jarak_kampus_sekolah_tempatkerja_m: 100,
    jarak_pasar_minimarket_m: 1000,
    jarak_fasilitas_kesehatan_m: 400,
    jarak_tempat_ibadah_m: 500,
    jarak_laundry_m: 300,
    jarak_pusat_kota_m: 1000,
    jarak_jalan_raya_m: 10,
    ...overrides
  };
}

function activeRows(count) {
  return Array.from({ length: count }, (_, index) =>
    chartRow({
      id_kost: `TOBA_${String(index + 1).padStart(3, '0')}`,
      kode_unit_kos: `KOS_${String(index + 1).padStart(3, '0')}`
    })
  );
}

function activeMetadata(records) {
  return {
    status: 'ok',
    dataset_id: 'survey_clean_v1',
    source_raw_file: 'SurveyKosTobaNew.csv',
    raw_rows: 594,
    staging_rows: 569,
    accepted_rows: records.length,
    rejected_rows: 569 - records.length,
    records
  };
}

test('selected chart containers and Issue 44 status elements are unique in the HTML', () => {
  for (const id of chartIds) {
    assert.equal((html.match(new RegExp(`id="${id}"`, 'g')) || []).length, 1, `${id} is declared once`);
    assert.equal((html.match(new RegExp(`id="${id}Empty"`, 'g')) || []).length, 1, `${id}Empty is declared once`);
    assert.match(html, new RegExp(`<div id="${id}Empty" class="chart-empty-state hidden" role="status"></div>`));
  }
  for (const id of [
    'issue44GeographyUnavailable',
    'issue44FactorsUnavailable',
    'issue44GeographyProvenance',
    'issue44FactorsProvenance',
    'plotTipeTarifNote'
  ]) {
    assert.equal((html.match(new RegExp(`id="${id}"`, 'g')) || []).length, 1, `${id} is declared once`);
  }
});

test('Issue 30 distance report uses interactive Plotly targets and served summary data', () => {
  assert.match(html, /id="issue30DistanceAnalysisTitle"/);
  for (const id of ['plotIssue30Spearman', 'plotIssue30DistanceTiers']) {
    assert.equal((html.match(new RegExp(`id="${id}"`, 'g')) || []).length, 1, `${id} is declared once`);
    assert.equal((html.match(new RegExp(`id="${id}Empty"`, 'g')) || []).length, 1, `${id} empty state is declared once`);
  }
  assert.doesNotMatch(html, /<img[^>]+issue-30/i);
  assert.ok(fs.existsSync(path.join(root, 'reports/figures/issue-30/ringkasan_jarak_meter.json')));
  assert.ok(appSource.includes("fetch('/reports/figures/issue-30/ringkasan_jarak_meter.json')"));
});

test('Issue 30 report renders Spearman and tier median charts with quartile ranges', () => {
  const { context, elements, calls } = createContext();
  context.renderIssue30DistanceCharts({
    spearman_correlations: [
      { label: 'Jalan raya utama', spearman_rho: -0.25, n: 4, p_value: 0.1, distance_median_m: 50 },
      { label: 'Laundry', spearman_rho: 0.12, n: 4, p_value: 0.2, distance_median_m: 300 },
      { label: 'Kosong', spearman_rho: null, n: 0 }
    ],
    tier_statistics: {
      klasifikasi_jarak_jalan_raya: [
        { classification: 'Sangat Dekat (<= 500 m)', n: 3, median: 600000, q1: 500000, q3: 700000 },
        { classification: 'Dekat (501 - 1000 m)', n: 1, median: 800000, q1: 800000, q3: 800000 },
        { classification: 'Sedang (1001 - 3000 m)', n: 0, median: null, q1: null, q3: null }
      ]
    }
  });

  const correlations = calls.find(call => call.id === 'plotIssue30Spearman');
  assert.deepEqual(Array.from(correlations.data[0].x), [-0.25, 0.12]);
  assert.equal(elements.get('plotIssue30Spearman').classList.contains('hidden'), false);

  const tiers = calls.find(call => call.id === 'plotIssue30DistanceTiers');
  assert.equal(tiers.data.length, 1);
  assert.deepEqual(Array.from(tiers.data[0].x), ['Sangat dekat', 'Dekat']);
  assert.deepEqual(Array.from(tiers.data[0].y), [600, 800]);
  assert.deepEqual(Array.from(tiers.data[0].error_y.array), [100, 0]);
  assert.deepEqual(Array.from(tiers.data[0].error_y.arrayminus), [100, 0]);
  assert.equal(elements.get('plotIssue30DistanceTiers').classList.contains('hidden'), false);
});

test('Issue 30 generated report data renders all seven facilities', () => {
  const { context, calls } = createContext();
  const report = JSON.parse(fs.readFileSync(
    path.join(root, 'reports/figures/issue-30/ringkasan_jarak_meter.json'),
    'utf8'
  ));
  context.renderIssue30DistanceCharts(report);

  const correlationChart = calls.find(call => call.id === 'plotIssue30Spearman');
  const tierChart = calls.find(call => call.id === 'plotIssue30DistanceTiers');
  assert.equal(correlationChart.data[0].x.length, 7);
  assert.equal(tierChart.data.length, 7);
  assert.ok(tierChart.data.every(trace => trace.error_y.visible));
});

test('Issue 30 report loading failure is visible in both chart empty states', async () => {
  const { context, elements } = createContext();
  const errors = [];
  context.console = { ...console, error: (...args) => errors.push(args) };
  context.fetch = () => Promise.resolve({ ok: false, status: 404 });

  await context.loadIssue30DistanceReport();
  for (const id of ['plotIssue30SpearmanEmpty', 'plotIssue30DistanceTiersEmpty']) {
    assert.match(elements.get(id).textContent, /gagal dimuat/i);
  }
  assert.equal(errors.length, 1);
});

test('Plotly targets are declared once and have one renderer', () => {
  const targets = [...appSource.matchAll(/Plotly\.react\('([^']+)'/g)].map(([, id]) => id);
  assert.equal(new Set(targets).size, targets.length, 'Plotly target IDs are not duplicated');
  for (const id of targets) {
    assert.equal((html.match(new RegExp(`id="${id}"`, 'g')) || []).length, 1, `${id} exists once in HTML`);
  }
});

test('EDA empty state only renders charts that exist in the dashboard HTML', () => {
  const { context, calls } = createContext();
  setRows(context, []);
  vm.runInContext('APP_PAYLOAD = { survey_eda: {} };', context);

  context.renderTab3();

  assert.ok(calls.length > 0);
  for (const { id } of calls) {
    assert.equal((html.match(new RegExp(`id="${id}"`, 'g')) || []).length, 1, `${id} exists once in HTML`);
  }
});

test('duplicate chart copies and the duplicate insight panel are removed', () => {
  for (const id of [
    'plotTreemapWilayah',
    'plotUkuranKamar',
    'plotAreaDistribution',
    'plotSkorFasilitasLine',
    'plotKeamanan',
    'plotSkorFasilitasTren',
    'plotMissingValue',
    'plotOutlierValue',
    'plotDataQuality',
    'insightList',
    'overviewInsights'
  ]) {
    const exactIdentifier = new RegExp(`\\b${id}\\b`);
    assert.doesNotMatch(html, exactIdentifier);
    assert.doesNotMatch(appSource, exactIdentifier);
  }
  assert.doesNotMatch(appSource, /renderInsights/);
});

test('the dashboard facility chart shows availability proportions for filtered data', () => {
  const { context, elements, calls } = createContext();
  setRows(context, []);
  context.renderTab1();
  assert.equal(elements.get('kpiTotalUnit').textContent, '0 Unit');
  assert.equal(elements.get('kpiTotalKos').textContent, '0 unit');
  assert.equal(elements.get('kpiKecamatanCount').textContent, '0');
  assert.equal(elements.get('kpiMedianHarga').textContent, '—');
  assert.equal(elements.get('plotKecamatanBar').classList.contains('hidden'), true);
  assert.ok(elements.get('plotKecamatanBarEmpty').textContent);
  assert.equal(elements.get('plotFacilityPrevalence').classList.contains('hidden'), true);
  assert.ok(elements.get('plotFacilityPrevalenceEmpty').textContent);

  setRows(context, [
    chartRow({ ac_non_ac: 'ac', wifi_non_wifi: 'wifi', tipe_kamar_mandi: 'dalam' }),
    chartRow({ ac_non_ac: 'non-ac', wifi_non_wifi: 'non-wifi', tipe_kamar_mandi: 'luar' })
  ]);
  context.renderTab1();
  assert.equal(elements.get('plotFacilityPrevalence').classList.contains('hidden'), false);
  assert.equal(elements.get('plotFacilityPrevalenceEmpty').textContent, '');
  const chart = calls.find(call => call.id === 'plotFacilityPrevalence');
  assert.ok(chart);
  assert.equal(chart.data[0].y[0], 50);
  assert.equal(chart.data[1].y[0], 50);
  assert.equal(chart.data[0].name, 'Tersedia / Dalam');
  assert.equal(chart.layout.yaxis.title, 'Proporsi sampel (%)');

  setRows(context, [chartRow({ ac_non_ac: 'unknown', wifi_non_wifi: '', tipe_kamar_mandi: '' })]);
  context.renderTab1();
  assert.equal(elements.get('plotFacilityPrevalence').classList.contains('hidden'), true);
  assert.ok(elements.get('plotFacilityPrevalenceEmpty').textContent);
});

test('Issue 89 comparisons render median, mean, counts, and small-sample markers', () => {
  const { context, elements, calls } = createContext();
  setRows(context, [
    chartRow({ id_kost: 'A', kode_unit_kos: 'A', kecamatan: 'Balige', kategori_penghuni: 'Putri', status_penyewa: 'Mahasiswa', harga_bulanan_norm: 500000 }),
    chartRow({ id_kost: 'B', kode_unit_kos: 'B', kecamatan: 'Balige', kategori_penghuni: 'Putri', status_penyewa: 'Mahasiswa', harga_bulanan_norm: 700000 }),
    chartRow({ id_kost: 'C', kode_unit_kos: 'C', kecamatan: 'Balige', kategori_penghuni: 'Putri', status_penyewa: 'Pekerja', harga_bulanan_norm: 900000 }),
    chartRow({ id_kost: 'D', kode_unit_kos: 'D', kecamatan: 'Laguboti', kategori_penghuni: 'Putra', status_penyewa: 'Mahasiswa', harga_bulanan_norm: 300000 }),
    chartRow({ id_kost: 'E', kode_unit_kos: 'E', kecamatan: 'Laguboti', kategori_penghuni: 'Putra', status_penyewa: 'Mahasiswa', harga_bulanan_norm: 500000 }),
    chartRow({ id_kost: 'F', kode_unit_kos: 'F', kecamatan: 'Laguboti', kategori_penghuni: 'Putra', status_penyewa: 'Mahasiswa', harga_bulanan_norm: 700000 })
  ]);
  context.renderTab1();

  const statusMedian = calls.find(call => call.id === 'plotStatusMedian');
  const statusMean = calls.find(call => call.id === 'plotStatusMean');
  const categoryMedian = calls.find(call => call.id === 'plotKategoriKecamatanMedian');
  const categoryMean = calls.find(call => call.id === 'plotKategoriKecamatanMean');
  assert.ok(statusMedian && statusMean && categoryMedian && categoryMean);

  const studentMedian = statusMedian.data.find(trace => trace.name === 'Mahasiswa');
  const workerMedian = statusMedian.data.find(trace => trace.name === 'Pekerja');
  assert.equal(studentMedian.y[studentMedian.x.indexOf('Balige')], 600000);
  assert.equal(studentMedian.customdata[studentMedian.x.indexOf('Balige')], 2);
  assert.equal(workerMedian.y[workerMedian.x.indexOf('Balige')], 900000);
  assert.equal(workerMedian.customdata[workerMedian.x.indexOf('Balige')], 1);
  assert.equal(workerMedian.marker.color[workerMedian.x.indexOf('Balige')], '#94a3b8');

  const studentMean = statusMean.data.find(trace => trace.name === 'Mahasiswa');
  assert.equal(studentMean.y[studentMean.x.indexOf('Balige')], 600000);
  const putraMedian = categoryMedian.data.find(trace => trace.name === 'Putra');
  const putraMean = categoryMean.data.find(trace => trace.name === 'Putra');
  assert.equal(putraMedian.y[putraMedian.x.indexOf('Laguboti')], 500000);
  assert.equal(putraMean.y[putraMean.x.indexOf('Laguboti')], 500000);
  assert.equal(putraMedian.customdata[putraMedian.x.indexOf('Laguboti')], 3);
  assert.match(studentMedian.hovertemplate, /Jumlah observasi: %\{customdata\}/);
  assert.equal(elements.get('plotStatusMedianEmpty').textContent, '');
});

test('district and village price summaries render from the filtered records', () => {
  const { context, elements } = createContext();
  setRows(context, [
    chartRow({ kode_unit_kos: 'U1', kecamatan: 'Laguboti', desa_kelurahan: 'Sitoluama', harga_bulanan_norm: 500000 }),
    chartRow({ kode_unit_kos: 'U1', kecamatan: 'Laguboti', desa_kelurahan: 'Sitoluama', harga_bulanan_norm: 700000 }),
    chartRow({ kode_unit_kos: 'U2', kecamatan: 'Balige', desa_kelurahan: 'Pardede Onan', harga_bulanan_norm: 600000 }),
    chartRow({ kode_unit_kos: 'U3', kecamatan: '  ', desa_kelurahan: 'Lumban Bagasan', harga_bulanan_norm: 800000 })
  ]);

  context.renderTab1();

  const villageTable = elements.get('#tableRingkasanDesa tbody').innerHTML;
  assert.match(villageTable, /Balige/);
  assert.match(villageTable, /Pardede Onan/);
  assert.match(villageTable, /Laguboti/);
  assert.match(villageTable, /Sitoluama/);
  assert.match(villageTable, /2 unit/);
  assert.equal(elements.get('tableRingkasanDesaEmpty').textContent, '');
  assert.equal(elements.get('kpiTotalUnit').textContent, '4 Unit');
  assert.equal(elements.get('kpiTotalKos').textContent, '3 unit');
  assert.equal(elements.get('kpiKecamatanCount').textContent, '2');
});

test('Overview and Issue 44 charts use the same active accepted rows', () => {
  const { context, elements, calls } = createContext();
  const rows = [
    chartRow({ id_kost: 'I44_1', kode_unit_kos: 'I44_U1', kecamatan: 'Balige', harga_bulanan_norm: 300000 }),
    chartRow({ id_kost: 'I44_2', kode_unit_kos: 'I44_U2', kecamatan: 'Balige', harga_bulanan_norm: 700000 })
  ];
  setRows(context, rows);

  context.renderTab1();
  assert.equal(elements.get('kpiTotalUnit').textContent, '2 Unit');
  assert.equal(elements.get('kpiMedianHarga').textContent, 'Rp 500.000');
  const districtChart = calls.find(call => call.id === 'plotKecamatanBar');
  assert.deepEqual(Array.from(districtChart.data[0].x), ['Balige']);
  assert.equal(districtChart.data[0].y[0], 500000);

  context.renderTab2();
  const boxChart = calls.find(call => call.id === 'plotBoxKecamatan');
  assert.ok(boxChart);
  assert.deepEqual(Array.from(boxChart.data[0].x), ['Balige', 'Balige']);
});

test('Issue 44 validation follows active metadata counts, not the retired 556-row snapshot', () => {
  const { context, elements } = createContext();
  const acceptedRows = activeRows(557);
  const metadata = activeMetadata(acceptedRows);
  assert.equal(context.getIssue44DatasetWarning(metadata, acceptedRows), '');

  const smallAcceptedCohort = activeRows(2);
  assert.equal(
    context.getIssue44DatasetWarning(activeMetadata(smallAcceptedCohort), smallAcceptedCohort),
    '',
    'the cohort gate uses verified metadata rather than a hard-coded row count'
  );

  assert.match(
    context.getIssue44DatasetWarning({ ...metadata, records: activeRows(600) }, acceptedRows),
    /API mengirim 600 baris, tetapi metadata mencatat 557 accepted/
  );

  acceptedRows[0].accepted_for_analysis = 0;
  assert.match(context.getIssue44DatasetWarning(metadata, acceptedRows), /tidak mengirim seluruh baris accepted/);
  assert.match(
    context.getIssue44DatasetWarning({ ...metadata, records: acceptedRows.slice(1) }, acceptedRows),
    /API mengirim 556 baris, tetapi metadata mencatat 557 accepted/
  );
  assert.match(
    context.getIssue44DatasetWarning({ ...metadata, staging_rows: 594, accepted_rows: 581, rejected_rows: 12 }, acceptedRows),
    /jumlah pada metadata raw, staging, accepted, dan rejected tidak konsisten/
  );

  context.setIssue44DataAvailability(false, 'Snapshot legacy; bukan analisis Issue #44.');
  assert.equal(elements.get('issue44KecamatanChart').classList.contains('hidden'), true);
  assert.equal(elements.get('issue44FactorPanels').classList.contains('hidden'), true);
  assert.equal(elements.get('issue44FactorsUnavailable').textContent, 'Snapshot legacy; bukan analisis Issue #44.');

  context.setIssue44DataAvailability(true, '');
  assert.equal(elements.get('issue44KecamatanChart').classList.contains('hidden'), false);
  assert.equal(elements.get('issue44FactorPanels').classList.contains('hidden'), false);
  assert.equal(elements.get('issue44FactorsUnavailable').classList.contains('hidden'), true);
  assert.equal(elements.get('issue44GeographyProvenance').classList.contains('hidden'), false);
});

test('API source status stays accurate when processing fails after records are loaded', async () => {
  const records = activeRows(557);
  const issue44Snapshot = activeMetadata(records);
  const createApiContext = () => {
    const dashboard = createContext();
    dashboard.context.TobaKostApi = {
      async analytics() {
        return {
          ok: true,
          async json() {
            return { records };
          }
        };
      },
      async issue44() {
        return {
          ok: true,
          async json() {
            return issue44Snapshot;
          }
        };
      }
    };
    dashboard.context.populateGlobalFilterOptions = () => {};
    dashboard.context.applyGlobalFilter = () => {};
    dashboard.context.runPredictionCalculator = async () => {};
    return dashboard;
  };

  const successful = createApiContext();
  await successful.context.syncWithBackendApi();
  assert.equal(successful.elements.get('apiBadge').textContent, 'SQLite API · 557 sampel');
  assert.equal(successful.elements.get('issue44KecamatanChart').classList.contains('hidden'), false);

  const failedAfterPayload = createApiContext();
  failedAfterPayload.context.applyGlobalFilter = () => {
    throw new Error('render gagal setelah payload diterima');
  };
  await failedAfterPayload.context.syncWithBackendApi();
  assert.equal(failedAfterPayload.elements.get('apiBadge').textContent, 'API error · data API');
  assert.match(failedAfterPayload.elements.get('dataSourceText').textContent, /SQLite API · 557 sampel/);
  assert.match(failedAfterPayload.elements.get('apiFallbackNotice').textContent, /data API.*tetap digunakan/i);
  assert.doesNotMatch(failedAfterPayload.elements.get('apiFallbackNotice').textContent, /snapshot HTML lokal/i);
  assert.equal(failedAfterPayload.elements.get('issue44KecamatanChart').classList.contains('hidden'), true);
  assert.equal(failedAfterPayload.elements.get('issue44FactorPanels').classList.contains('hidden'), true);

  const offline = createContext();
  offline.context.TobaKostApi = {
    async analytics() {
      throw new Error('API offline');
    }
  };
  await offline.context.syncWithBackendApi();
  assert.equal(offline.elements.get('apiBadge').textContent, 'API offline · data tidak tersedia');
  assert.match(offline.elements.get('apiFallbackNotice').textContent, /snapshot HTML lama tidak digunakan/i);
  assert.equal(vm.runInContext('ALL_RECORDS.length', offline.context), 0);
  assert.equal(offline.elements.get('dataSourceText').textContent, 'Data warehouse aktif tidak tersedia · snapshot lama tidak digunakan');
  assert.match(offline.elements.get('issue44GeographyUnavailable').textContent, /snapshot HTML legacy tidak digunakan/i);
  assert.equal(offline.elements.get('issue44FactorPanels').classList.contains('hidden'), true);
});

test('Active accepted endpoint failure does not replace the API source or expose analysis panels', async () => {
  const dashboard = createContext();
  const records = activeRows(557);
  dashboard.context.TobaKostApi = {
    async analytics() {
      return {
        ok: true,
        async json() {
          return { records };
        }
      };
    },
    async issue44() {
      return { ok: false, status: 500 };
    }
  };
  dashboard.context.populateGlobalFilterOptions = () => {};
  dashboard.context.applyGlobalFilter = () => {};
  dashboard.context.runPredictionCalculator = async () => {};

  await dashboard.context.syncWithBackendApi();
  assert.equal(dashboard.elements.get('apiBadge').textContent, 'SQLite API · 557 sampel');
  assert.equal(dashboard.elements.get('issue44FactorPanels').classList.contains('hidden'), true);
  assert.match(dashboard.elements.get('issue44FactorsUnavailable').textContent, /kohort accepted aktif tidak dapat diverifikasi/);
});

test('district spread, area distribution, period, year, and floor charts handle empty then valid data', () => {
  const { context, elements, calls } = createContext();
  setRows(context, []);
  context.renderTab2();
  for (const id of ['plotBoxKecamatan', 'plotDistribusiLuasKamar', 'plotTahunSewa', 'plotPeriodeSewa', 'plotTipeTarif']) {
    assert.equal(elements.get(id).classList.contains('hidden'), true, id);
    assert.ok(elements.get(`${id}Empty`).textContent, id);
  }

  setRows(context, [
    chartRow(),
    chartRow({
      harga_bulanan_norm: 600000,
      harga_sewa: 600000,
      sewa_tahunan_bulanan: 'tahunan',
      luas_kamar_m2: 15,
      tahun_mulai_sewa: '2025',
      jumlah_lantai: 2,
      kategori_lantai: '2',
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
  for (const id of ['plotBoxKecamatan', 'plotDistribusiLuasKamar', 'plotTahunSewa', 'plotPeriodeSewa', 'plotTipeTarif']) {
    assert.equal(elements.get(id).classList.contains('hidden'), false, id);
    assert.equal(elements.get(`${id}Empty`).textContent, '', id);
    assert.ok(calls.some(call => call.id === id), id);
  }
  const periodChart = calls.find(call => call.id === 'plotPeriodeSewa').data[0];
  assert.deepEqual(Array.from(periodChart.x), ['Per bulan', 'Per tahun']);
  assert.deepEqual(Array.from(periodChart.y), [500000, 600000]);

  setRows(context, [
    chartRow({ harga_bulanan_norm: null, jumlah_lantai: Infinity, luas_kamar_m2: null }),
    chartRow({ harga_bulanan_norm: 'not-a-number', jumlah_lantai: '', luas_kamar_m2: 'invalid' })
  ]);
  context.renderTab2();
  for (const id of ['plotBoxKecamatan', 'plotDistribusiLuasKamar', 'plotTahunSewa', 'plotPeriodeSewa', 'plotTipeTarif']) {
    assert.equal(elements.get(id).classList.contains('hidden'), true, id);
    assert.ok(elements.get(`${id}Empty`).textContent, id);
  }
});

test('floor chart groups by category and explains groups hidden for n below two', () => {
  const { context, elements, calls } = createContext();
  setRows(context, [
    chartRow({ kategori_lantai: '2', harga_bulanan_norm: 500000 }),
    chartRow({ kategori_lantai: '2', harga_bulanan_norm: 600000 }),
    chartRow({ kategori_lantai: '3', harga_bulanan_norm: 700000 }),
    chartRow({ kategori_lantai: '4', harga_bulanan_norm: 800000 }),
    chartRow({ kategori_lantai: '4', harga_bulanan_norm: 1000000 })
  ]);

  context.renderTab2();

  const floorChartCall = calls.find(call => call.id === 'plotTipeTarif');
  const floorChart = floorChartCall.data[0];
  assert.deepEqual(Array.from(floorChart.x), ['2 lantai', '4 lantai']);
  assert.deepEqual(Array.from(floorChart.y), [550000, 900000]);
  assert.equal(floorChartCall.layout.xaxis.type, 'category');
  assert.ok(Array.from(floorChart.x).every(label => typeof label === 'string'));
  assert.match(elements.get('plotTipeTarifNote').textContent, /3 \(n=1\)/);
});

test('heatmap keeps missing values missing and scatter filters invalid coordinates', () => {
  const { context, elements, calls } = createContext();
  setRows(context, []);
  context.renderTab4();
  for (const id of ['plotHeatmapKorelasi', 'plotScatterJarak', 'plotJarakTarif']) {
    assert.equal(elements.get(id).classList.contains('hidden'), true, id);
    assert.ok(elements.get(`${id}Empty`).textContent, id);
  }

  const partialRows = [
    chartRow({ harga_bulanan_norm: 500000, skor_kelengkapan_fasilitas: null }),
    chartRow({
      harga_bulanan_norm: 600000,
      skor_kelengkapan_fasilitas: 2,
      ac_non_ac: 'ac',
      jarak_ke_kampus_kantor_sekolah_terdekat_km: 0.5,
      jarak_kampus_sekolah_tempatkerja_m: 500
    }),
    chartRow({
      harga_bulanan_norm: 700000,
      skor_kelengkapan_fasilitas: 'not-a-number',
      luas_kamar_m2: NaN,
      jarak_ke_kampus_kantor_sekolah_terdekat_km: Infinity,
      jarak_kampus_sekolah_tempatkerja_m: Infinity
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
  assert.equal(elements.get('plotJarakTarif').classList.contains('hidden'), false);
  const heatmap = calls.find(call => call.id === 'plotHeatmapKorelasi').data[0];
  assert.equal(heatmap.z[0][1], null, 'correlation uses only complete pairs, not zero imputation');
  const scatter = calls.find(call => call.id === 'plotScatterJarak').data;
  assert.deepEqual(Array.from(scatter, trace => trace.x.length), [1, 1]);
  assert.ok(scatter.every(trace => trace.x.every(Number.isFinite) && trace.y.every(Number.isFinite)));

  setRows(context, [chartRow({
    harga_bulanan_norm: null,
    jarak_ke_kampus_kantor_sekolah_terdekat_km: NaN,
    jarak_kampus_sekolah_tempatkerja_m: NaN,
    skor_kelengkapan_fasilitas: undefined,
    luas_kamar_m2: Infinity,
    indeks_aksesibilitas_lokasi: 'invalid',
    jarak_ke_pasar_km: null,
    jarak_krusial_km: undefined,
    jarak_ke_jalan_raya_m: NaN
  })]);
  context.renderTab4();
  for (const id of ['plotHeatmapKorelasi', 'plotScatterJarak', 'plotJarakTarif']) {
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

test('Tab 1 facility prevalence deduplicates legend traces and Tab 3 EDA renders offline fallback, quality, outlier, and electricity/parking charts', () => {
  const { context, elements, calls } = createContext();
  vm.runInContext('APP_PAYLOAD.survey_eda = null', context);
  setRows(context, [
    chartRow({
      ac_non_ac: 'ac',
      wifi_non_wifi: 'wifi',
      wifi: null,
      tipe_kamar_mandi: 'dalam',
      harga_bulanan_norm: 1100000,
      skor_kelengkapan_fasilitas: 7.5,
      listrik_termasuk: 1,
      skema_biaya_listrik: 'termasuk sewa',
      lahan_parkir: 'mobil & motor',
      jarak_ke_kampus_kantor_sekolah_terdekat_km: 0.2,
      jarak_kampus_sekolah_tempatkerja_m: null
    }),
    chartRow({
      ac_non_ac: 'non-ac',
      wifi_non_wifi: 'non-wifi',
      wifi: null,
      tipe_kamar_mandi: 'luar',
      harga_bulanan_norm: 550000,
      skor_kelengkapan_fasilitas: 2.5,
      listrik_termasuk: 0,
      skema_biaya_listrik: 'token sendiri',
      lahan_parkir: 'motor',
      jarak_ke_kampus_kantor_sekolah_terdekat_km: 1.5,
      jarak_kampus_sekolah_tempatkerja_m: null
    })
  ]);

  context.renderTab1();
  const prevalenceChart = calls.find(call => call.id === 'plotFacilityPrevalence');
  assert.equal(prevalenceChart.data.length, 2, 'legend traces are not duplicated per facility');
  assert.deepEqual(Array.from(prevalenceChart.data[0].x), ['AC', 'Wi-Fi', 'KM Dalam']);

  context.renderTab3();
  const comparisonChart = calls.find(call => call.id === 'plotFacilityPriceComparison');
  assert.equal(comparisonChart.data.length, 2);
  assert.deepEqual(Array.from(comparisonChart.data[0].y), [1100000, 1100000, 1100000]);
  assert.deepEqual(Array.from(comparisonChart.data[1].y), [550000, 550000, 550000]);
  assert.equal(elements.get('plotQualityOverview').classList.contains('hidden'), true);
  assert.ok(elements.get('plotQualityOverviewEmpty').textContent);

  const outlierChart = calls.find(call => call.id === 'plotPriceOutlierBox');
  assert.equal(outlierChart.data[0].type, 'box');
  assert.equal(elements.get('plotPriceOutlierBox').classList.contains('hidden'), false);

  const scoreChart = calls.find(call => call.id === 'plotFasilitasTarif');
  assert.equal(scoreChart.data.length, 2, 'score chart overlays linear trend line when scores vary');
  assert.equal(scoreChart.data[0].mode, 'lines');

  const electricityChart = calls.find(call => call.id === 'plotListrikParkirTarif');
  assert.equal(electricityChart.data[0].x.length, 4);
  assert.equal(elements.get('plotListrikParkirTarif').classList.contains('hidden'), false);

  vm.runInContext('APP_PAYLOAD.survey_eda = { quality: { raw_rows: 594, accepted_rows: 557, model_ready: 523, outliers: 27, logical_duplicates: 0 } }', context);
  context.renderTab3();
  const qualityChart = calls.filter(call => call.id === 'plotQualityOverview').pop();
  assert.equal(elements.get('plotQualityOverview').classList.contains('hidden'), false);
  assert.deepEqual(Array.from(qualityChart.data[0].y), [594, 557, 523, 27, 0]);
});

test('Tab 4 choropleth legend updates dynamically per metric and scatter adds per-group trend lines', () => {
  const { context, elements, calls } = createContext();
  context.renderMapLegend(vm.runInContext('MAP_METRICS.skor', context), [2, 4, 6], true);
  const legendTitle = elements.get('mapLegend').children[0]?.textContent || '';
  assert.match(legendTitle, /Rata-rata skor fasilitas/);
  assert.doesNotMatch(legendTitle, /Median tarif bulanan/);

  setRows(context, [
    chartRow({ ac_non_ac: 'non-ac', jarak_ke_kampus_kantor_sekolah_terdekat_km: 0.2, harga_bulanan_norm: 700000 }),
    chartRow({ ac_non_ac: 'non-ac', jarak_ke_kampus_kantor_sekolah_terdekat_km: 1.2, harga_bulanan_norm: 500000 }),
    chartRow({ ac_non_ac: 'ac', jarak_ke_kampus_kantor_sekolah_terdekat_km: 0.3, harga_bulanan_norm: 1200000 }),
    chartRow({ ac_non_ac: 'ac', jarak_ke_kampus_kantor_sekolah_terdekat_km: 1.5, harga_bulanan_norm: 950000 })
  ]);
  context.renderTab4();
  const scatter = calls.find(call => call.id === 'plotScatterJarak');
  assert.equal(scatter.data.length, 4, 'renders Non-AC and Ber-AC markers plus their two trend lines');
  assert.equal(scatter.data.filter(t => t.mode === 'lines').length, 2);
});
