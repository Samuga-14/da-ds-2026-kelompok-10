const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');
const appSource = fs.readFileSync(path.join(root, 'frontend/js/app.js'), 'utf8');
const html = fs.readFileSync(path.join(root, 'frontend/index.html'), 'utf8');

test('Tab 6 HTML exposes finalized #45 storytelling containers', () => {
  for (const id of [
    'storytellingHeadline',
    'storytellingFindingsList',
    'storytellingPenyewaList',
    'storytellingPemilikList',
    'storytellingLimitations'
  ]) {
    assert.match(html, new RegExp(`id="${id}"`), `Missing #${id} in Tab 6`);
  }
});

test('renderTab6 populates verified storytelling findings and recommendations safely in public mode', () => {
  const elements = new Map();
  function makeNode() {
    return {
      textContent: '',
      innerHTML: '',
      className: '',
      children: [],
      replaceChildren(...nodes) { this.children = nodes; },
      append(...nodes) { this.children.push(...nodes); }
    };
  }
  function ensureElement(id) {
    if (!elements.has(id)) elements.set(id, makeNode());
    return elements.get(id);
  }

  const context = {
    console: { error() {}, warn() {}, log() {} },
    document: {
      getElementById(id) { return ensureElement(id); },
      querySelector(sel) { return ensureElement(sel); },
      createElement() { return makeNode(); }
    },
    window: { addEventListener() {} }
  };

  vm.createContext(context);
  vm.runInContext(appSource, context);
  context.testPayload = {
    row_access_restricted: true,
    storytelling: {
      overview_statistics: { mean_monthly_rp: 690000, median_monthly_rp: 675000 },
      headline: 'Ringkasan tarif bulanan survei Kabupaten Toba (557 observasi accepted)',
      key_findings: [
        { title: '1. Fasilitas', evidence: 'Spearman rho = 0,6361 (n = 557).' },
        { title: '2. Luas & Lantai', evidence: 'Spearman rho = 0,5940 (n = 557).' }
      ],
      recommendations: {
        untuk_penyewa: ['Bandingkan tarif dengan kelompok n >= 10.'],
        untuk_pemilik_kos: ['Gunakan simulator sebagai estimasi kondisional.']
      },
      limitations: 'Eksploratif, bukan kausal; kelompok kecil disembunyikan (#42).'
    }
  };
  vm.runInContext("APP_PAYLOAD = testPayload; FILTERED_RECORDS = []; CURRENT_DATA_SOURCE = 'api';", context);
  context.renderTab6();

  assert.match(elements.get('storytellingHeadline').textContent, /557 observasi accepted/);
  assert.equal(elements.get('storytellingFindingsList').children.length, 2);
  assert.equal(elements.get('storytellingPenyewaList').children.length, 1);
  assert.equal(elements.get('storytellingPemilikList').children.length, 1);
  assert.match(elements.get('storytellingLimitations').textContent, /bukan kausal/);
  const statistics = elements.get('#tableStatDeskriptif tbody').innerHTML;
  assert.match(statistics, /Rp 690\.000/);
  assert.match(statistics, /Rp 675\.000/);
  assert.match(statistics, /tersedia untuk admin berizin/);
});
