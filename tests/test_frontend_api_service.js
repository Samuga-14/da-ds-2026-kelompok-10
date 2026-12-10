const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');

const root = path.resolve(__dirname, '..');
const serviceSource = fs.readFileSync(
  path.join(root, 'frontend/js/services/api.js'),
  'utf8'
);
const html = fs.readFileSync(path.join(root, 'frontend/index.html'), 'utf8');

test('Issue 44 API service is globally available and requests the active accepted endpoint', async () => {
  const requests = [];
  const response = { ok: true, status: 200 };
  const context = {
    URLSearchParams,
    fetch(url) {
      requests.push(url);
      return Promise.resolve(response);
    }
  };
  context.window = context;
  vm.createContext(context);
  vm.runInContext(serviceSource, context);

  assert.equal(typeof context.TobaKostApi.issue44, 'function');
  assert.equal(await context.TobaKostApi.issue44(), response);
  assert.deepEqual(requests, ['/api/issue44/data']);
});

test('summary API serializes tenant status together with other active filters', async () => {
  const requests = [];
  const context = {
    URLSearchParams,
    fetch(url) {
      requests.push(url);
      return Promise.resolve({ ok: true });
    }
  };
  context.window = context;
  vm.createContext(context);
  vm.runInContext(serviceSource, context);

  await context.TobaKostApi.summary({
    kecamatan: 'Balige',
    kategori_penghuni: 'Putri',
    status_penyewa: 'Mahasiswa'
  });
  assert.deepEqual(requests, [
    '/api/summary?kecamatan=Balige&kategori_penghuni=Putri&status_penyewa=Mahasiswa'
  ]);
});

test('API service script loads before the dashboard app', () => {
  const apiScriptIndex = html.indexOf('<script src="/frontend/js/services/api.js"></script>');
  const appScriptIndex = html.indexOf('<script src="/frontend/js/app.js"></script>');

  assert.notEqual(apiScriptIndex, -1, 'API service script is included');
  assert.notEqual(appScriptIndex, -1, 'dashboard app script is included');
  assert.ok(apiScriptIndex < appScriptIndex, 'API service loads before app.js');
});
