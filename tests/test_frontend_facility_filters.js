const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');
const appSource = fs.readFileSync(path.join(root, 'frontend/js/app.js'), 'utf8');
const html = fs.readFileSync(path.join(root, 'frontend/index.html'), 'utf8');
const filterSelect = html.match(/<select id="filterFasilitas"[^>]*>([\s\S]*?)<\/select>/);
assert.ok(filterSelect, 'facility filter select exists');

const facilityOptions = [...filterSelect[1].matchAll(/<option value="([^"]+)"/g)]
  .map(([, value]) => value)
  .filter(value => value !== 'ALL');
const context = {
  console,
  document: {},
  window: { addEventListener() {} }
};
vm.createContext(context);
vm.runInContext(appSource, context);

const facilityExamples = {
  dipan: { ada_dipan: 1 },
  kasur: { ada_kasur: 1 },
  lemari: { ada_lemari: 1 },
  meja_belajar: { ada_meja_belajar: 1 },
  tv: { ada_tv: 1 },
  cermin: { ada_cermin: 1 },
  kulkas_mini: { ada_kulkas_pribadi: 1 },
  ventilasi: { fasilitas_kamar_detail: 'Ventilasi Jendela' },
  gorden: { fasilitas_kamar_detail: 'Gorden' },
  rak_sepatu: { fasilitas_kamar_detail: 'Rak Sepatu' },
  gantungan_baju: { fasilitas_kamar_detail: 'Gantungan Baju' },
  kamar_kosong: { fasilitas: 'Kamar Kosong (Tanpa Furnitur)' },
  ac: { ac_non_ac: ' AC ' },
  non_ac: { ac_non_ac: ' NON-AC ' },
  km_dalam: { tipe_kamar_mandi: ' DALAM ' },
  km_luar: { tipe_kamar_mandi: ' LUAR ' },
  kloset_duduk: { kloset_duduk: 1 },
  kloset_jongkok: { kloset_jongkok: 1 },
  shower: { ada_shower: 1 },
  water_heater: { ada_water_heater: 1 },
  bak_mandi: { kelengkapan_kamar_mandi: 'Bak Mandi' },
  air_pdam: { sumber_air_utama: ' AIR PDAM ' },
  air_sumur_bor: { sumber_air_utama: 'Air Sumur Bor' },
  air_sumur_gali: { sumber_air_utama: 'Air Sumur Gali' },
  air_gunung: { sumber_air_utama: 'Air Gunung' },
  wifi: { wifi_non_wifi: ' WIFI ' },
  non_wifi: { wifi_non_wifi: 'NON-WIFI' },
  dapur_pribadi: { fasilitas_dapur_kulkas: 'Dapur Pribadi dan kulkas pribadi dikamar' },
  dapur_bersama_kulkas: { fasilitas_dapur_kulkas: 'Dapur Bersama dengan Kulkas' },
  dapur_bersama_tanpa_kulkas: { fasilitas_dapur_kulkas: 'Dapur Bersama tanpa Kulkas' },
  kulkas_bersama: { fasilitas_dapur_kulkas: 'Hanya Kulkas Bersama' },
  tanpa_dapur: { fasilitas_dapur_kulkas: 'Tidak Ada Fasilitas Dapur dan Kulkas' },
  laundry_kos: { fasilitas_cuci_jemur: 'Tersedia Layanan Laundry Kos (Gratis/Berbayar)' },
  mesin_cuci_jemur: { fasilitas_cuci_jemur: 'Tersedia Mesin Cuci Bersama dan Area Jemuran' },
  mesin_cuci_saja: { fasilitas_cuci_jemur: 'Hanya Mesin Cuci Bersama' },
  jemuran_saja: { fasilitas_cuci_jemur: 'Hanya area penjemuran tanpa mesin cuci' },
  tanpa_cuci_jemur: { fasilitas_cuci_jemur: 'Tidak Ada Area Jemuran & Mesin Cuci' },
  penjaga_cctv: { keamanan_kos: 'Penjaga & CCTV' },
  cctv_saja: { keamanan_kos: 'CCTV' },
  tanpa_keamanan: { keamanan_kos: 'Tidak Ada' },
  parkir_mobil_motor: { lahan_parkir: 'Mobil & Motor' },
  parkir_motor: { lahan_parkir: 'Motor Saja' },
  tanpa_parkir: { lahan_parkir: 'Tidak Ada' },
  bebas_24jam: { aturan_jam_malam_masuk: 'Bebas 24 Jam' },
  jam_malam: { aturan_jam_malam_masuk: 'Ada Batas Jam Malam' },
  listrik_termasuk: { skema_biaya_listrik: 'Termasuk Sewa' },
  listrik_token: { skema_biaya_listrik: 'Token Sendiri' }
};

test('every facility selector has a working frontend match', () => {
  assert.deepEqual(new Set(facilityOptions), new Set(Object.keys(facilityExamples)));
  for (const [facility, row] of Object.entries(facilityExamples)) {
    assert.equal(context.matchesFacilityFilter(row, facility), true, facility);
  }
});

test('facility matching normalizes case and edge whitespace', () => {
  assert.equal(
    context.matchesFacilityFilter({ lahan_parkir: '  mOtOr SaJa  ' }, ' PARKIR_MOTOR '),
    true
  );
  assert.equal(
    context.matchesFacilityFilter({ fasilitas_kamar_detail: 'Kasur,  MeJa SaJa  ' }, 'meja_belajar'),
    true
  );
});

test('facility matching rejects near-text and unknown values', () => {
  assert.equal(
    context.matchesFacilityFilter({ fasilitas_kamar_detail: 'Meja belajar tidak tersedia' }, 'meja_belajar'),
    false
  );
  assert.equal(
    context.matchesFacilityFilter({ fasilitas_cuci_jemur: 'Bukan layanan laundry' }, 'laundry_kos'),
    false
  );
  assert.equal(context.matchesFacilityFilter({}, 'unrecognized-facility'), false);
  assert.equal(context.matchesFacilityFilter({}, null), true);
});
