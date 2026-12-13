/**
 * FE service boundary. Components call these domain methods instead of
 * constructing endpoint URLs throughout the dashboard.
 */
(function initTobaKostApi() {
  const ADMIN_KEY_STORAGE = 'tobakost_admin_api_key';

  function getAdminApiKey() {
    try {
      return typeof sessionStorage !== 'undefined' ? (sessionStorage.getItem(ADMIN_KEY_STORAGE) || '').trim() : '';
    } catch {
      return '';
    }
  }

  function request(url, options) {
    const adminKey = getAdminApiKey();
    if (!adminKey) {
      return options ? fetch(url, options) : fetch(url);
    }
    const nextOptions = options ? { ...options } : {};
    nextOptions.headers = { ...(options?.headers || {}), 'X-API-Key': adminKey };
    return fetch(url, nextOptions);
  }

  window.TobaKostApi = {
    getAdminKey: getAdminApiKey,
    setAdminKey(value) {
      try {
        if (typeof sessionStorage === 'undefined') return;
        const clean = String(value || '').trim();
        if (clean) sessionStorage.setItem(ADMIN_KEY_STORAGE, clean);
        else sessionStorage.removeItem(ADMIN_KEY_STORAGE);
      } catch {}
    },

    capabilities() {
      return request('/api/capabilities');
    },

    analytics() {
      return request('/api/data');
    },

    listings() {
      return request('/api/listings');
    },

    listingSummary(filters) {
      const params = new URLSearchParams(filters);
      return request(`/api/listings/summary?${params}`);
    },

    issue44() {
      return request('/api/issue44/data');
    },

    summary(filters = {}) {
      const params = new URLSearchParams();
      [
        'kecamatan',
        'kategori_penghuni',
        'status_penyewa',
        'jenis_kos',
        'sewa_tahunan_bulanan',
        'tahun_mulai_sewa',
        'harga_min',
        'harga_max',
        'fasilitas'
      ]
        .forEach((key) => {
          const value = filters[key];
          if (value !== undefined && value !== null && value !== '' && value !== 'ALL') {
            params.append(key, value);
          }
        });

      const query = params.toString();
      return request(query ? `/api/summary?${query}` : '/api/summary');
    },

    storytelling() {
      return request('/api/storytelling');
    },

    predict(payload) {
      return request('/api/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
    },

    simulate(payload) {
      return request('/api/simulate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
    },

    warehouse(table) {
      return request(`/api/warehouse?table=${encodeURIComponent(table)}`);
    },

    createKos(payload) {
      return request('/api/kos', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
    }
  };
})();
