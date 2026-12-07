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
  const timers = [];
  const document = {
    getElementById(id) {
      if (!elements.has(id)) {
        const classes = new Set(['hidden']);
        elements.set(id, {
          value: 'ALL',
          textContent: '',
          classList: {
            toggle(name, force) {
              if (force) classes.add(name);
              else classes.delete(name);
            },
            contains(name) {
              return classes.has(name);
            }
          }
        });
      }
      return elements.get(id);
    }
  };
  const context = {
    console: { warn() {} },
    document,
    window: { addEventListener() {} },
    clearTimeout() {},
    setTimeout(callback) {
      timers.push(callback);
      return timers.length;
    }
  };
  vm.createContext(context);
  vm.runInContext(appSource, context);
  return { context, elements, timers };
}

function validSummary(overrides = {}) {
  return {
    status: 'ok',
    total_data: 7,
    total_kos: 5,
    valid_price_count: 3,
    price_statistics: {
      mean: 300000,
      median: 200000,
      minimum: 100000,
      maximum: 600000
    },
    message: null,
    ...overrides
  };
}

test('Overview has four distinct KPI cards and summary status elements', () => {
  const gridStart = html.indexOf('<div id="overviewKpiGrid"');
  const gridEnd = html.indexOf('<div id="summaryEmptyState"', gridStart);
  assert.notEqual(gridStart, -1);
  assert.notEqual(gridEnd, -1);
  const overviewGrid = html.slice(gridStart, gridEnd);
  assert.equal((overviewGrid.match(/class="kpi-card"/g) || []).length, 4);

  for (const id of [
    'kpiTotalKos',
    'kpiTotalUnit',
    'kpiKecamatanCount',
    'kpiMedianHarga',
    'summaryApiError',
    'summaryEmptyState'
  ]) {
    assert.equal((html.match(new RegExp(`id="${id}"`, 'g')) || []).length, 1, `${id} exists once`);
  }
  for (const id of [
    'kpiValidPriceCount',
    'kpiMinimumHarga',
    'kpiMaximumHarga',
    'kpiMeanBulanan',
    'kpiKmDalam'
  ]) {
    assert.doesNotMatch(html, new RegExp(`id="${id}"`), `${id} is not rendered as a KPI`);
  }
  assert.match(html, /Jumlah observasi/);
  assert.match(html, /Jumlah unit kos unik/);
  assert.match(html, /Jumlah kecamatan terdata/);
  assert.match(html, /Median tarif sewa/);
  assert.match(html, /Rata-rata ekuivalen: <span id="kpiMeanHarga">/);
  assert.match(html, /id="summaryApiError"[^>]*role="alert"/);
  assert.match(html, /id="summaryEmptyState"[^>]*role="status"/);
});

test('summary success renders observation, unique-unit, mean and median KPIs', () => {
  const { context, elements } = createDashboard();
  context.updateSummaryKpis(validSummary());

  assert.equal(elements.get('kpiTotalUnit').textContent, '7 Unit');
  assert.equal(elements.get('kpiTotalKos').textContent, '5 unit');
  assert.equal(elements.get('kpiMeanHarga').textContent, 'Rp 300.000');
  assert.equal(elements.get('kpiMedianHarga').textContent, 'Rp 200.000');
  assert.equal(elements.get('summaryEmptyState').textContent, '');

  context.updateSummaryKpis(validSummary({
    total_data: 0,
    total_kos: 0,
    valid_price_count: 0,
    price_statistics: { mean: null, median: null, minimum: null, maximum: null },
    message: 'Tidak ada data yang cocok dengan filter.'
  }));
  assert.equal(elements.get('kpiTotalUnit').textContent, '0 Unit');
  assert.equal(elements.get('kpiTotalKos').textContent, '0 unit');
  for (const id of ['kpiMeanHarga', 'kpiMedianHarga']) {
    assert.equal(elements.get(id).textContent, '—', id);
  }
  assert.equal(elements.get('summaryEmptyState').textContent, 'Tidak ada data yang cocok dengan filter.');
  assert.equal(elements.get('summaryEmptyState').classList.contains('hidden'), false);

  context.updateSummaryKpis(validSummary({
    total_data: 2,
    total_kos: 2,
    valid_price_count: 0,
    price_statistics: { mean: null, median: null, minimum: null, maximum: null },
    message: 'Tidak ada harga bulanan valid untuk dihitung.'
  }));
  assert.equal(elements.get('kpiTotalUnit').textContent, '2 Unit');
  for (const id of ['kpiMeanHarga', 'kpiMedianHarga']) {
    assert.equal(elements.get(id).textContent, '—', id);
  }
  assert.equal(
    elements.get('summaryEmptyState').textContent,
    'Tidak ada harga bulanan valid untuk dihitung.'
  );
});

test('active filters reach the summary API and failure preserves filtered local KPIs', async () => {
  const { context, elements, timers } = createDashboard();
  const filters = {
    filterKecamatan: 'Balige',
    filterKategori: 'Putri',
    filterJenisKos: 'ekonomi',
    filterPeriode: 'bulanan',
    filterTahun: '2026',
    filterHargaMin: '500000',
    filterHargaMax: '1000000',
    filterFasilitas: 'wifi'
  };
  for (const [id, value] of Object.entries(filters)) {
    context.document.getElementById(id).value = value;
  }

  for (const id of ['kpiTotalUnit', 'kpiTotalKos', 'kpiKecamatanCount', 'kpiMedianHarga']) {
    context.document.getElementById(id).textContent = 'nilai filter sebelumnya';
  }
  let requestFilters;
  context.TobaKostApi = {
    async summary(nextFilters) {
      requestFilters = nextFilters;
      throw new Error('offline');
    }
  };

  context.scheduleSummaryRefresh();
  for (const id of ['kpiTotalUnit', 'kpiTotalKos', 'kpiKecamatanCount', 'kpiMedianHarga']) {
    assert.equal(context.document.getElementById(id).textContent, 'nilai filter sebelumnya', id);
  }
  assert.equal(elements.get('summaryApiError').classList.contains('hidden'), true);

  await timers.shift()();
  assert.deepEqual({ ...requestFilters }, {
    kecamatan: 'Balige',
    kategori_penghuni: 'Putri',
    jenis_kos: 'ekonomi',
    sewa_tahunan_bulanan: 'bulanan',
    tahun_mulai_sewa: '2026',
    harga_min: '500000',
    harga_max: '1000000',
    fasilitas: 'wifi'
  });
  assert.equal(elements.get('summaryApiError').classList.contains('hidden'), false);
  assert.match(elements.get('summaryApiError').textContent, /gagal dimuat untuk filter aktif/);
  assert.equal(context.document.getElementById('kpiTotalKos').textContent, 'nilai filter sebelumnya');
});

test('invalid API statistics are rejected instead of retaining old KPI values', () => {
  const { context, elements } = createDashboard();
  context.document.getElementById('kpiTotalKos').textContent = 'nilai lama';
  assert.throws(() => context.updateSummaryKpis(validSummary({
    valid_price_count: 1,
    price_statistics: { mean: null, median: null, minimum: null, maximum: null }
  })), /tidak konsisten/);
  assert.equal(elements.get('kpiTotalKos').textContent, 'nilai lama');

  assert.throws(() => context.updateSummaryKpis(validSummary({
    total_data: 0,
    total_kos: 0,
    valid_price_count: 1
  })), /Struktur respons API ringkasan tidak valid/);
});
