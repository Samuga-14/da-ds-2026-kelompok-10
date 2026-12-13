    let APP_PAYLOAD = {};
    let ALL_RECORDS = [];
    let FILTERED_RECORDS = [...ALL_RECORDS];
    let KOST_TYPE_FILTER = 'ALL';
    let LEAFLET_MAP = null;
    let ISSUE30_DISTANCE_REPORT_PROMISE = null;
    const PLOTLY_CONFIG = { responsive: false, displayModeBar: false, doubleClick: 'reset' };
    const CATEGORY_META = [
      { key: 'putra', label: 'Putra', color: '#2563eb' },
      { key: 'putri', label: 'Putri', color: '#8b5cf6' },
      { key: 'campur', label: 'Campur', color: '#0f766e' }
    ];
    const normalizeCategory = (value) => {
      const key = String(value ?? '').trim().replace(/\s+/g, ' ').toLocaleLowerCase('id');
      return CATEGORY_META.some(category => category.key === key) ? key : '';
    };
    const normalizeLabel = (value) => String(value ?? '').trim().replace(/\s+/g, ' ').toLocaleLowerCase('id');
    const baseDarkLayout = (extra = {}) => Object.assign({
      paper_bgcolor: 'rgba(0,0,0,0)', separators: ',.',
      plot_bgcolor: '#ffffff',
      font: { color: '#475569', family: 'Inter, system-ui, sans-serif', size: 12 },
      margin: { t: 42, r: 24, b: 64, l: 76 },
      xaxis: { gridcolor: '#e2e8f0', zerolinecolor: '#cbd5e1', automargin: true, tickfont: { size: 11 }, titlefont: { size: 12 } },
      yaxis: { gridcolor: '#e2e8f0', zerolinecolor: '#cbd5e1', automargin: true, tickfont: { size: 11 }, titlefont: { size: 12 } },
      legend: { orientation: 'h', y: 1.08, x: 0, font: { size: 11 } }
    }, extra, {
      xaxis: Object.assign({ gridcolor: '#e2e8f0', zerolinecolor: '#cbd5e1', automargin: true, tickfont: { size: 11 }, titlefont: { size: 12 } }, extra.xaxis || {}),
      yaxis: Object.assign({ gridcolor: '#e2e8f0', zerolinecolor: '#cbd5e1', automargin: true, tickfont: { size: 11 }, titlefont: { size: 12 } }, extra.yaxis || {}),
      font: Object.assign({ color: '#475569', family: 'Inter, system-ui, sans-serif', size: 12 }, extra.font || {}),
      legend: Object.assign({ orientation: 'h', y: 1.08, x: 0, font: { size: 11 } }, extra.legend || {})
    });

    const modelDisplayName = (name) => name === 'Linear Regression (Baseline)'
      ? 'Multiple Linear Regression (MLR)'
      : name;
    const fmtRp = (n) => 'Rp ' + Math.round(Number(n || 0)).toLocaleString('id-ID');
    const mean = (arr) => arr.length ? arr.reduce((a, b) => a + b, 0) / arr.length : 0;
    const median = (arr) => {
      if (!arr.length) return 0;
      const s = [...arr].sort((a, b) => a - b);
      const mid = Math.floor(s.length / 2);
      return s.length % 2 !== 0 ? s[mid] : (s[mid - 1] + s[mid]) / 2;
    };
    const stdDev = (arr) => {
      if (arr.length <= 1) return 0;
      const m = mean(arr);
      return Math.sqrt(arr.reduce((acc, v) => acc + Math.pow(v - m, 2), 0) / (arr.length - 1));
    };
    const positiveFiniteNumber = (value) => {
      if (value === null || value === undefined || (typeof value !== 'number' && typeof value !== 'string')) return null;
      if (typeof value === 'string' && !value.trim()) return null;
      const number = Number(value);
      return Number.isFinite(number) && number > 0 ? number : null;
    };
    const finiteNumber = (value) => {
      if (value === null || value === undefined || typeof value === 'boolean' || (typeof value !== 'number' && typeof value !== 'string')) return null;
      if (typeof value === 'string' && !value.trim()) return null;
      const number = Number(value);
      return Number.isFinite(number) ? number : null;
    };
    const chartMean = (values) => {
      const numbers = values.map(finiteNumber).filter(value => value !== null);
      if (!numbers.length) return null;
      const result = numbers.reduce((sum, value) => sum + value / numbers.length, 0);
      return Number.isFinite(result) ? result : null;
    };
    const chartMedian = (values) => {
      const numbers = values.map(finiteNumber).filter(value => value !== null).sort((a, b) => a - b);
      if (!numbers.length) return null;
      const middle = Math.floor(numbers.length / 2);
      const result = numbers.length % 2
        ? numbers[middle]
        : numbers[middle - 1] / 2 + numbers[middle] / 2;
      return Number.isFinite(result) ? result : null;
    };

    function setPlotEmptyState(plotId, emptyId, message) {
      const plot = document.getElementById(plotId);
      const emptyState = document.getElementById(emptyId);
      const isEmpty = Boolean(message);
      plot.classList.toggle('hidden', isEmpty);
      emptyState.textContent = message;
      emptyState.classList.toggle('hidden', !isEmpty);
      return !isEmpty;
    }

    function summarizeByGroup(rows, field) {
      const groups = new Map();
      rows.forEach(row => {
        const price = positiveFiniteNumber(row.harga_bulanan_norm);
        const category = String(row[field] ?? '').trim();
        const kecamatan = String(row.kecamatan ?? '').trim();
        if (price === null || !category || !kecamatan) return;

        const key = JSON.stringify([category, kecamatan]);
        if (!groups.has(key)) groups.set(key, { category, kecamatan, prices: [] });
        groups.get(key).prices.push(price);
      });

      return [...groups.values()].map(group => ({
        ...group,
        n: group.prices.length,
        mean: mean(group.prices),
        median: median(group.prices)
      }));
    }

    function renderGroupedPriceChart(plotId, emptyId, summaries, metric, colors) {
      const categories = [...new Set(summaries.map(group => group.category))]
        .sort((a, b) => a.localeCompare(b, 'id'));
      const kecamatans = [...new Set(summaries.map(group => group.kecamatan))]
        .sort((a, b) => a.localeCompare(b, 'id'));
      if (!categories.length || !kecamatans.length) {
        setPlotEmptyState(plotId, emptyId, 'Tidak ada data harga valid untuk perbandingan pada filter ini.');
        return;
      }

      const groups = new Map(summaries.map(group => [
        JSON.stringify([group.category, group.kecamatan]),
        group
      ]));
      const metricLabel = metric === 'median' ? 'Median' : 'Rata-rata';
      const traces = categories.map(category => {
        const categoryGroups = kecamatans.map(kecamatan =>
          groups.get(JSON.stringify([category, kecamatan]))
        );
        return {
          x: kecamatans,
          y: categoryGroups.map(group => group ? group[metric] : null),
          name: category,
          type: 'bar',
          marker: {
            color: categoryGroups.map(group =>
              group && group.n < 5 ? '#94a3b8' : (colors[category] || '#2563eb')
            )
          },
          customdata: categoryGroups.map(group => group ? group.n : 0),
          hovertemplate: `%{x}<br>${category}<br>${metricLabel}: Rp %{y:,.0f}<br>Jumlah observasi: %{customdata}<extra></extra>`
        };
      });

      if (!setPlotEmptyState(plotId, emptyId, '')) return;
      Plotly.react(plotId, traces, baseDarkLayout({
        barmode: 'group',
        xaxis: { title: 'Kecamatan', tickangle: -30 },
        yaxis: { title: `${metricLabel} harga sewa (Rp/bulan)`, tickprefix: 'Rp ', tickformat: ',.0f' },
        hovermode: 'x unified',
        margin: { t: 24, r: 18, b: 90, l: 82 }
      }), PLOTLY_CONFIG);
    }

    function setApiLoading(isLoading) {
      document.getElementById('apiLoadingNotice').classList.toggle('hidden', !isLoading);
    }

    function setApiFallbackNotice(status, message) {
      const notice = document.getElementById('apiFallbackNotice');
      notice.textContent = message;
      notice.className = message ? `api-notice api-notice-${status}` : 'api-notice hidden';
    }

    let CURRENT_DATA_SOURCE = 'unavailable';
    const ISSUE44_REQUIRED_FIELDS = [
      'kecamatan',
      'desa_kelurahan',
      'kategori_penghuni',
      'luas_kamar_m2',
      'kategori_lantai',
      'periode_sewa',
      'harga_bulanan_norm'
    ];

    function getIssue44DatasetWarning(snapshot, currentRecords) {
      if (!snapshot || snapshot.dataset_id !== 'survey_clean_v1' || !snapshot.source_raw_file) {
        return 'Analisis Issue #44 disembunyikan: API tidak mengidentifikasi dataset aktif.';
      }
      const { raw_rows: rawRows, staging_rows: stagingRows, accepted_rows: acceptedRows, rejected_rows: rejectedRows } = snapshot;
      if (
        ![rawRows, stagingRows, acceptedRows, rejectedRows].every(Number.isInteger) ||
        rawRows < stagingRows ||
        stagingRows !== acceptedRows + rejectedRows
      ) {
        return 'Analisis Issue #44 disembunyikan: jumlah pada metadata raw, staging, accepted, dan rejected tidak konsisten.';
      }
      const records = snapshot.records;
      if (!Array.isArray(records) || records.length !== acceptedRows) {
        const count = Array.isArray(records) ? records.length : 0;
        return `Analisis Issue #44 disembunyikan: API mengirim ${count} baris, tetapi metadata mencatat ${acceptedRows} accepted.`;
      }
      if (!Array.isArray(currentRecords) || currentRecords.length !== records.length) {
        return 'Analisis Issue #44 disembunyikan: jumlah data analisis tidak sama dengan Overview.';
      }

      const recordIds = records.map(record => String(record.id_kost || ''));
      const currentIds = currentRecords.map(record => String(record.id_kost || ''));
      if (
        recordIds.some(id => !id) ||
        new Set(recordIds).size !== recordIds.length ||
        new Set(currentIds).size !== currentIds.length ||
        recordIds.some(id => !currentIds.includes(id))
      ) {
        return 'Analisis Issue #44 disembunyikan: baris accepted berbeda dari data Overview.';
      }

      const allRowsAcceptedAndComplete = records.every(record =>
        Number(record.accepted_for_analysis) === 1 &&
        ISSUE44_REQUIRED_FIELDS.every(field =>
          record[field] !== null &&
          record[field] !== undefined &&
          String(record[field]).trim() !== ''
        ) &&
        Number.isFinite(Number(record.harga_bulanan_norm)) &&
        Number(record.harga_bulanan_norm) > 0
      );
      return allRowsAcceptedAndComplete
        ? ''
        : 'Analisis Issue #44 disembunyikan: API tidak mengirim seluruh baris accepted dengan variabel analisis lengkap.';
    }

    function setIssue44DataAvailability(isAvailable, message, metadata = null) {
      ['issue44KecamatanChart', 'issue44KecamatanTable', 'issue44VillageTable']
        .forEach(id => document.getElementById(id).classList.toggle('hidden', !isAvailable));
      const showPublic = publicDashboard();
      document.getElementById('issue44FactorPanels').classList.toggle('hidden', !isAvailable && !showPublic);
      if (showPublic) document.getElementById('issue44KecamatanChart').classList.toggle('hidden', false);
      document.querySelectorAll('[data-public-text]').forEach(element => {
        element.dataset.adminText ??= element.textContent;
        element.textContent = showPublic ? element.dataset.publicText : element.dataset.adminText;
      });
      ['issue44GeographyUnavailable', 'issue44FactorsUnavailable'].forEach(id => {
        const notice = document.getElementById(id);
        notice.textContent = message;
        notice.classList.toggle('hidden', isAvailable || showPublic);
      });
      ['issue44GeographyProvenance', 'issue44FactorsProvenance'].forEach(id => {
        const provenance = document.getElementById(id);
        provenance.classList.toggle('hidden', !isAvailable);
        if (isAvailable && metadata) {
          provenance.textContent = `Dataset aktif ${metadata.source_raw_file}: ${metadata.raw_rows} raw, ${metadata.staging_rows} staging, ${metadata.accepted_rows} accepted digunakan oleh Overview dan analisis Issue #44.`;
        }
      });
    }

    function linearTrend(rows, xKey, yKey) {
      const points = rows
        .map(row => ({
          x: positiveFiniteNumber(row[xKey]),
          y: positiveFiniteNumber(row[yKey])
        }))
        .filter(point => point.x !== null && point.y !== null);
      if (points.length < 2) return null;
      const xMean = mean(points.map(point => point.x));
      const yMean = mean(points.map(point => point.y));
      const denominator = points.reduce((sum, point) => sum + Math.pow(point.x - xMean, 2), 0);
      if (!denominator) return null;
      const slope = points.reduce((sum, point) => sum + (point.x - xMean) * (point.y - yMean), 0) / denominator;
      const intercept = yMean - slope * xMean;
      const minX = Math.min(...points.map(point => point.x));
      const maxX = Math.max(...points.map(point => point.x));
      return {
        x: [minX, maxX],
        y: [slope * minX + intercept, slope * maxX + intercept]
      };
    }

    async function syncWithBackendApi() {
      let apiResponded = false;
      let apiPayloadApplied = false;
      setApiLoading(true);
      setApiFallbackNotice('', '');
      try {
        const res = await TobaKostApi.analytics();
        apiResponded = true;
        if (!res.ok) {
          let detail = '';
          try {
            const body = await res.json();
            detail = body.message ? `: ${body.message}` : '';
          } catch (parseError) {
            console.warn('Respons error API tidak berisi JSON.', parseError);
          }
          const error = new Error(`API merespons HTTP ${res.status}${detail}`);
          error.httpStatus = res.status;
          throw error;
        }
        const fresh = await res.json();
        if (!fresh || !Array.isArray(fresh.records)) throw new Error('Respons API tidak berisi daftar records yang valid.');
        APP_PAYLOAD = fresh;
        ALL_RECORDS = fresh.records;
        CURRENT_DATA_SOURCE = 'api';
        apiPayloadApplied = true;
        if (fresh.row_access_restricted) {
          setIssue44DataAvailability(
            false,
            'Rincian survei per observasi hanya tersedia bagi pihak berwenang.'
          );
        } else {
          try {
            const issue44Response = await TobaKostApi.issue44();
            if (!issue44Response.ok) {
              throw new Error(`Endpoint snapshot Issue #44 merespons HTTP ${issue44Response.status}.`);
            }
            const issue44Data = await issue44Response.json();
            const issue44Warning = getIssue44DatasetWarning(issue44Data, ALL_RECORDS);
            if (issue44Warning) throw new Error(issue44Warning);
            setIssue44DataAvailability(true, '', issue44Data);
          } catch (issue44Error) {
            const detail = issue44Error instanceof Error ? issue44Error.message : String(issue44Error);
            setIssue44DataAvailability(false, `Analisis Issue #44 disembunyikan: kohort accepted aktif tidak dapat diverifikasi (${detail}).`);
            console.error('Kohort accepted aktif tidak tersedia atau tidak valid; panel analisis disembunyikan.', issue44Error);
          }
        }
        populateGlobalFilterOptions();
        const bestAlgorithm = fresh.best_algorithm || null;
        if (bestAlgorithm) {
          const selector = document.getElementById('predAlgo');
          Array.from(selector.options).forEach(option => {
            const label = modelDisplayName(option.value);
            option.textContent = option.value === bestAlgorithm
              ? `${label} · Terbaik berdasarkan CV MAE`
              : label;
          });
          selector.value = bestAlgorithm;
        }
        if (fresh.row_access_restricted) {
          const totalCount = Number(fresh.total_records || 0);
          setDataSourceStatus(
            `Data survei · ${totalCount} observasi`,
            'Survei kos Kabupaten Toba',
            'Ringkasan data survei siap digunakan.',
            'online'
          );
        } else {
          setDataSourceStatus(`Data survei · ${ALL_RECORDS.length} observasi`, 'Survei kos Kabupaten Toba', 'Data survei siap digunakan.', 'online');
        }
        setApiFallbackNotice('', '');
        applyGlobalFilter();
        await runPredictionCalculator();
      } catch (e) {
        const count = ALL_RECORDS.length;
        const detail = e instanceof Error ? e.message : String(e);
        const issue44Warning = CURRENT_DATA_SOURCE === 'api'
          ? apiPayloadApplied
            ? `Payload API diterima; data API (${count} sampel) tetap digunakan, tetapi pemrosesan lanjutan gagal. Analisis Issue #44 disembunyikan karena validitas pemrosesan tidak dapat dipastikan.`
            : `Pembaruan API gagal; data API sebelumnya (${count} sampel) tetap digunakan. Analisis Issue #44 disembunyikan sampai payload baru terverifikasi.`
          : 'Dataset API aktif tidak tersedia. Snapshot HTML legacy tidak digunakan; analisis Issue #44 disembunyikan sampai kohort accepted dapat diverifikasi.';
        setIssue44DataAvailability(false, issue44Warning);
        if (CURRENT_DATA_SOURCE === 'api') {
          const label = apiPayloadApplied
            ? 'Sebagian tampilan belum siap'
            : 'Pembaruan data tertunda';
          setDataSourceStatus(label, 'Data survei', label, 'error');
          setApiFallbackNotice('error', 'Pembaruan belum berhasil. Ringkasan yang terakhir berhasil dimuat masih tersedia.');
          console.error('Pemrosesan atau pembaruan API gagal; mempertahankan data API yang sudah dimuat.', e);
        } else {
          const status = apiResponded ? 'error' : 'offline';
          const label = apiResponded ? 'Data belum dapat dimuat' : 'Koneksi data terputus';
          setDataSourceStatus(label, 'Data survei belum tersedia', label, status);
          setApiFallbackNotice(status, 'Data survei belum dapat dimuat. Muat ulang halaman untuk mencoba lagi.');
          console.warn('Data warehouse aktif tidak tersedia; snapshot legacy tidak digunakan.', e);
        }
      } finally {
        setApiLoading(false);
      }
    }

    function setDataSourceStatus(label, sourceLabel, detail, status) {
      const badge = document.getElementById('apiBadge');
      const source = document.getElementById('dataSourceText');
      badge.textContent = label;
      badge.title = detail;
      badge.className = 'data-status data-status-' + status;
      source.textContent = sourceLabel;
      source.title = detail;
    }

    function resizeVisiblePlots(container = document) {
      if (typeof Plotly === 'undefined') return;
      container.querySelectorAll('.js-plotly-plot').forEach(plot => {
        if (!plot.getClientRects().length) return;
        Plotly.Plots.resize(plot)?.catch(error => {
          if (plot.getClientRects().length) console.warn('Ukuran grafik tidak dapat diperbarui.', error);
        });
      });
    }

    let plotResizeTimer;
    window.addEventListener('resize', () => {
      clearTimeout(plotResizeTimer);
      plotResizeTimer = setTimeout(() => resizeVisiblePlots(), 100);
    });

    function switchTab(tabId, btnEl) {
      document.querySelectorAll('.tab-section').forEach(s => s.classList.add('hidden'));
      const target = document.getElementById(tabId);
      if (!target) return;
      target.classList.remove('hidden');
      document.querySelectorAll('.sidebar-btn').forEach(b => b.classList.remove('active'));
      if (btnEl) btnEl.classList.add('active');
      closeMobileSidebar();

      setTimeout(() => {
        if (tabId === 'tab3' && publicDashboard()) renderPublicEdaDetails();
        resizeVisiblePlots(target);
        if (tabId === 'tab4') initOrUpdateMap();
      }, 60);
    }

    const SECTION_TABS = {
      overview: ['tab1', 'tab2'],
      location: ['tab3', 'tab4'],
      discovery: ['tab5', 'tab6'],
      'machine-learning': ['tab7', 'tab8', 'tab9'],
      'data-admin': ['tab10']
    };

    function switchSection(sectionId, btnEl) {
      const tabIds = SECTION_TABS[sectionId] || SECTION_TABS.overview;
      document.querySelectorAll('.tab-section').forEach(section => section.classList.add('hidden'));
      tabIds.forEach(tabId => {
        const section = document.getElementById(tabId);
        if (section) section.classList.remove('hidden');
      });
      document.querySelectorAll('.sidebar-btn').forEach(button => button.classList.remove('active'));
      if (btnEl) btnEl.classList.add('active');
      closeMobileSidebar();
      setTimeout(() => {
        tabIds.forEach(tabId => {
          const target = document.getElementById(tabId);
          if (!target) return;
          resizeVisiblePlots(target);
        });
        if (tabIds.includes('tab4')) initOrUpdateMap();
      }, 60);
    }

    async function loadCapabilities() {
      try {
        const res = await TobaKostApi.capabilities();
        const capabilities = await res.json();
        const isAdmin = capabilities.role === 'admin';
        const adminPanel = document.getElementById('adminWritePanel');
        if (adminPanel) adminPanel.classList.toggle('hidden', !isAdmin);
        const clearBtn = document.getElementById('btnClearAdminKey');
        if (clearBtn) clearBtn.classList.toggle('hidden', !isAdmin);
        const authStatus = document.getElementById('adminAuthStatus');
        if (authStatus) {
          authStatus.textContent = isAdmin
            ? 'Status: Mode Admin aktif — inspeksi baris SQLite, ekspor CSV, dan tambah data terbuka untuk sesi tab ini.'
            : 'Status: Mode publik aktif (tanpa login).';
          authStatus.className = isAdmin ? 'text-xs text-emerald-600 font-semibold' : 'text-xs text-slate-500';
        }
        return capabilities;
      } catch (error) {
        console.warn('Capability API tidak tersedia; menggunakan role user.', error);
        return { role: 'user' };
      }
    }

    async function activateAdminSessionKey() {
      const input = document.getElementById('adminApiKeyInput');
      const statusEl = document.getElementById('adminAuthStatus');
      const key = (input?.value || '').trim();
      if (!key) {
        if (statusEl) {
          statusEl.textContent = 'Masukkan TOBAKOST_ADMIN_API_KEY terlebih dahulu.';
          statusEl.className = 'text-xs text-amber-600 font-medium';
        }
        return;
      }
      if (typeof TobaKostApi?.setAdminKey === 'function') TobaKostApi.setAdminKey(key);
      const capabilities = await loadCapabilities();
      if (capabilities.role !== 'admin') {
        if (typeof TobaKostApi?.setAdminKey === 'function') TobaKostApi.setAdminKey('');
        if (statusEl) {
          statusEl.textContent = 'Kunci API tidak valid atau TOBAKOST_ADMIN_API_KEY belum diaktifkan di server. Tetap di mode publik.';
          statusEl.className = 'text-xs text-rose-600 font-medium';
        }
        return;
      }
      if (input) input.value = '';
      await syncWithBackendApi();
      renderTab10();
    }

    async function clearAdminSessionKey() {
      if (typeof TobaKostApi?.setAdminKey === 'function') TobaKostApi.setAdminKey('');
      await loadCapabilities();
      await syncWithBackendApi();
      renderTab10();
    }

    const ALL_16_KECAMATAN_TOBA = [
      'Ajibata', 'Balige', 'Bonatua Lunasi', 'Borbor',
      'Habinsaran', 'Laguboti', 'Lumban Julu', 'Nassau',
      'Parmaksian', 'Pintu Pohan Meranti', 'Porsea', 'Siantar Narumonda',
      'Sigumpar', 'Silaen', 'Tampahan', 'Uluan'
    ];

    let SUMMARY_FILTER_TIMER = null;
    let SUMMARY_REQUEST_ID = 0;
    const PUBLIC_SURVEY_FILTERS = {
      filterKategori: ['occupant', 'Kategori penghuni', 'Semua kategori'],
      filterStatusPenyewa: ['tenant', 'Status penyewa', 'Semua status'],
      filterJenisKos: ['lodging_type', 'Jenis kos', 'Semua jenis kos'],
      filterPeriode: ['period', 'Periode sewa', 'Semua periode']
    };
    const PUBLIC_LISTING_FILTERS = {
      filterKecamatan: 'kecamatan',
      filterHargaMin: 'harga_min',
      filterHargaMax: 'harga_max',
      filterAreaMin: 'luas_min',
      filterPublicFacility: 'fasilitas'
    };
    let publicFilter = {};
    let listingSummary = null;
    const restrictedCatalogueMessage = 'Ringkasan kombinasi ini tidak dapat ditampilkan. Longgarkan filter atau reset semua filter.';

    function publicDashboard() {
      return CURRENT_DATA_SOURCE === 'api' && APP_PAYLOAD?.row_access_restricted === true;
    }

    function publishedDistricts() {
      const districts = APP_PAYLOAD?.survey_eda?.kecamatan;
      if (!publicDashboard() || !Array.isArray(districts)) return [];
      return districts.filter(row => row && typeof row.label === 'string' && row.label
        && Number.isSafeInteger(row.count) && row.count >= 10
        && Number.isFinite(row.median) && row.median > 0);
    }

    function populateFilterSelect(selectId, values, allLabel) {
      const select = document.getElementById(selectId);
      if (!select) return;
      const selectedValue = select.value;
      select.options.length = 0;

      const allOption = document.createElement('option');
      allOption.value = 'ALL';
      allOption.textContent = allLabel;
      select.appendChild(allOption);

      values.forEach(value => {
        const option = document.createElement('option');
        option.value = value;
        option.textContent = value;
        select.appendChild(option);
      });

      select.value = values.includes(selectedValue) ? selectedValue : 'ALL';
    }

    function populateGlobalFilterOptions() {
      const isPublic = publicDashboard();
      const districtNames = isPublic ? publishedDistricts().map(row => row.label)
        : ALL_RECORDS.map(row => String(row.kecamatan || '').trim());
      const districts = [...new Set(districtNames
        .filter(Boolean))]
        .sort((a, b) => a.localeCompare(b, 'id'));
      const years = [...new Set(ALL_RECORDS
        .map(row => String(row.tahun_mulai_sewa || '').trim())
        .filter(Boolean))]
        .sort((a, b) => a.localeCompare(b, 'id', { numeric: true }));
      const tenantStatuses = [...new Set(ALL_RECORDS
        .map(row => String(row.status_penyewa || '').trim())
        .filter(Boolean))]
        .sort((a, b) => a.localeCompare(b, 'id'));

      populateFilterSelect('filterKecamatan', districts, `Semua Kecamatan (${districts.length} Kecamatan)`);
      const yearControl = document.getElementById('filterTahun');
      populateFilterSelect('filterTahun', years.length > 1 ? years : [], 'Semua Tahun');
      document.getElementById('globalYearFilter').classList.toggle('hidden', isPublic || years.length < 2);
      if (years.length < 2) yearControl.value = 'ALL';
      document.getElementById('publicFilterScope').classList.toggle('hidden', !isPublic);
      document.getElementById('globalResearchFacility').classList.toggle('hidden', isPublic);
      updateCatalogueFilterVisibility();

      const adminOptions = {
        filterKategori: ['putri', 'putra', 'campur'],
        filterStatusPenyewa: tenantStatuses,
        filterJenisKos: ['ekonomi', 'eksekutif'],
        filterPeriode: ['bulanan', 'tahunan']
      };
      for (const [id, [key, , allLabel]] of Object.entries(PUBLIC_SURVEY_FILTERS)) {
        const choices = isPublic
          ? (APP_PAYLOAD.public_price_groups?.[key] || []).map(row => row.label)
          : adminOptions[id];
        populateFilterSelect(id, choices, allLabel);
        const control = document.getElementById(id);
        control.closest?.('div')?.classList.toggle('hidden', isPublic && choices.length === 0);
        if (id !== 'filterStatusPenyewa') {
          for (const option of Array.from(control.options).slice(1)) {
            option.textContent = option.value.replace(/^./, first => first.toUpperCase());
          }
        }
      }
    }

    function updateCatalogueFilterVisibility() {
      const isPublic = publicDashboard();
      const hasListings = Boolean(publicCatalog?.listings.length);
      document.getElementById('globalCatalogueFilters').classList.toggle('hidden', !isPublic || !hasListings);
      document.getElementById('globalPriceFilters').classList.toggle('hidden', isPublic && !hasListings);
      if (isPublic) {
        document.getElementById('publicFilterScope').textContent = hasListings
          ? 'Kecamatan, tarif, luas, dan fasilitas bisa digabung pada katalog berizin. Filter survei dipilih satu per satu.'
          : 'Filter survei dipilih satu per satu. Gabungan tarif, luas, dan fasilitas tersedia saat katalog berizin dapat dimuat.';
      }
    }

    function pickPublicFilter(changedId) {
      const value = id => document.getElementById(id).value;
      const active = id => value(id) !== '' && value(id) !== 'ALL';
      if (changedId && active(changedId)) {
        const reset = Object.hasOwn(PUBLIC_SURVEY_FILTERS, changedId)
          ? [...Object.keys(PUBLIC_SURVEY_FILTERS), ...Object.keys(PUBLIC_LISTING_FILTERS)]
          : Object.keys(PUBLIC_SURVEY_FILTERS);
        reset.filter(id => id !== changedId).forEach(id => {
          const control = document.getElementById(id);
          control.value = control.type === 'number' ? '' : 'ALL';
        });
      }

      for (const [id, [key, name]] of Object.entries(PUBLIC_SURVEY_FILTERS)) {
        if (!active(id)) continue;
        const group = (APP_PAYLOAD.public_price_groups?.[key] || []).find(row => row.label === value(id));
        if (group) return { survey: { key, name, group } };
      }

      if (!publicCatalog?.listings.length) {
        const group = publishedDistricts().find(row => row.label === value('filterKecamatan'));
        return group ? { survey: { key: 'district', name: 'Kecamatan', group } } : {};
      }

      const filters = Object.fromEntries(Object.entries(PUBLIC_LISTING_FILTERS)
        .filter(([id]) => active(id)).map(([id, key]) => [key, value(id)]));
      return Object.keys(filters).length ? { catalogue: filters } : {};
    }

    function setSampleCount(count, total, unit = 'sampel', message = '') {
      const available = Number.isSafeInteger(count) && Number.isSafeInteger(total);
      document.getElementById('globalSampleCount').classList.toggle('hidden', !available);
      const status = document.getElementById('globalSampleStatus');
      status.classList.toggle('hidden', available);
      status.textContent = available ? '' : message;
      document.getElementById('filteredCount').textContent = available ? formatKpiCount(count) : '';
      document.getElementById('totalCount').textContent = available ? formatKpiCount(total) : '';
      document.getElementById('globalSampleUnit').textContent = unit;
    }

    function getSummaryFilters() {
      if (publicDashboard()) return {};
      const filters = {};
      const filterControls = [
        ['kecamatan', 'filterKecamatan'],
        ['kategori_penghuni', 'filterKategori'],
        ['status_penyewa', 'filterStatusPenyewa'],
        ['jenis_kos', 'filterJenisKos'],
        ['sewa_tahunan_bulanan', 'filterPeriode'],
        ['tahun_mulai_sewa', 'filterTahun'],
        ['harga_min', 'filterHargaMin'],
        ['harga_max', 'filterHargaMax'],
        ['fasilitas', 'filterFasilitas']
      ];

      filterControls.forEach(([name, id]) => {
        const value = document.getElementById(id).value;
        if (value !== '' && value !== 'ALL') filters[name] = value;
      });
      return filters;
    }

    function setSummaryApiError(message) {
      const notice = document.getElementById('summaryApiError');
      notice.textContent = message;
      notice.classList.toggle('hidden', !message);
    }

    function setSummaryEmptyState(message) {
      const emptyState = document.getElementById('summaryEmptyState');
      emptyState.textContent = message;
      emptyState.classList.toggle('hidden', !message);
    }

    const countDistricts = rows => new Set(rows.map(row => normalizeLabel(row.kecamatan)).filter(Boolean)).size;
    const countUniqueUnits = rows => new Set(rows.map(row => row.kode_unit_kos)
      .filter(code => code !== null && code !== undefined)).size;
    const formatKpiCount = value => value.toLocaleString('id-ID');

    function renderKpiComparisons(observations, units, districts, medianPrice) {
      const allRows = CURRENT_DATA_SOURCE === 'api' ? ALL_RECORDS : [];
      const setText = (id, text) => {
        const element = document.getElementById(id);
        if (element) element.textContent = text;
      };
      if (publicDashboard()) {
        const published = publishedDistricts();
        const modelReady = APP_PAYLOAD?.survey_eda?.quality?.model_ready;
        const selected = document.getElementById('filterKecamatan')?.value;
        const focus = published.find(row => row.label === selected);
        const areaMedian = focus?.median ?? chartMedian(published.map(row => row.median));
        setText('kpiSubDesa', Number.isSafeInteger(modelReady)
          ? formatKpiCount(modelReady) + ' observasi siap model sebagai pembanding'
          : 'Jumlah observasi siap model belum tersedia');
        setText('kpiUniqueBaseline', published.length
          ? formatKpiCount(published.reduce((sum, row) => sum + row.count, 0)) + ' observasi di kecamatan terpublikasi'
          : 'Agregat kecamatan belum tersedia');
        setText('kpiDistrictBaseline', published.length + ' dari ' + ALL_16_KECAMATAN_TOBA.length + ' kecamatan memiliki agregat publik');
        setText('kpiMedianBaseline', areaMedian === null ? 'Agregat tarif kecamatan belum tersedia'
          : (focus ? 'Median ' + focus.label : 'Median antar-kecamatan terpublikasi') + ': ' + fmtRp(areaMedian));
        return;
      }
      const benchmarkText = (count, total, label) => total
        ? formatKpiCount(count) + ' dari ' + formatKpiCount(total) + ' ' + label + ' dalam survei'
        : 'Menunggu data pembanding';
      setText('kpiSubDesa', benchmarkText(observations, allRows.length, 'observasi'));
      setText('kpiUniqueBaseline', benchmarkText(units, countUniqueUnits(allRows), 'unit unik'));
      setText('kpiDistrictBaseline', benchmarkText(districts, countDistricts(allRows), 'kecamatan'));
      const overallMedian = chartMedian(allRows.map(row => positiveFiniteNumber(row.harga_bulanan_norm))
        .filter(price => price !== null));
      let priceComparison = 'Median seluruh survei belum tersedia';
      if (overallMedian !== null) {
        priceComparison = 'Median seluruh survei: ' + fmtRp(overallMedian);
        if (medianPrice !== null) {
          const difference = Math.round(medianPrice - overallMedian);
          if (difference) {
            priceComparison += ' (' + fmtRp(Math.abs(difference)) + (difference > 0 ? ' lebih tinggi)' : ' lebih rendah)');
          }
        }
      }
      setText('kpiMedianBaseline', priceComparison);
    }

    function updateSummaryKpis(summary) {
      const priceStatistics = summary.price_statistics;
      const counts = [summary.total_data, summary.total_kos, summary.valid_price_count];
      if (!counts.every(value => Number.isSafeInteger(value) && value >= 0) ||
          summary.total_kos > summary.total_data ||
          summary.valid_price_count > summary.total_data ||
          !priceStatistics || typeof priceStatistics !== 'object') {
        throw new Error('Struktur respons API ringkasan tidak valid.');
      }

      const publicScope = summary.privacy_mode === 'fixed_public_cohort';
      const prices = [priceStatistics.mean, priceStatistics.median];
      if (!publicScope) prices.push(priceStatistics.minimum, priceStatistics.maximum);
      const hasValidPrices = summary.valid_price_count > 0;
      const validPriceStatistics = hasValidPrices
        ? prices.every(value => typeof value === 'number' && Number.isFinite(value) && value > 0)
        : prices.every(value => value === null);
      if (!validPriceStatistics) {
        throw new Error('Statistik harga pada respons API ringkasan tidak konsisten.');
      }

      if (publicScope && summary.suppressed) {
        ['kpiTotalUnit', 'kpiTotalKos', 'kpiMeanHarga', 'kpiMedianHarga'].forEach(id => {
          document.getElementById(id).textContent = '—';
        });
        setSummaryEmptyState(summary.message);
        return;
      }

      const countText = value => value.toLocaleString('id-ID');
      const priceText = value => value === null ? '—' : fmtRp(value);
      document.getElementById('kpiTotalUnit').textContent = `${countText(summary.total_data)} Unit`;
      document.getElementById('kpiTotalKos').textContent = `${countText(summary.total_kos)} unit`;
      document.getElementById('kpiMeanHarga').textContent = priceText(priceStatistics.mean);
      document.getElementById('kpiMedianHarga').textContent = priceText(priceStatistics.median);
      renderKpiComparisons(summary.total_data, summary.total_kos, countDistricts(FILTERED_RECORDS), priceStatistics.median);

      const emptyMessage = summary.total_data === 0
        ? summary.message || 'Tidak ada observasi yang cocok dengan filter aktif.'
        : summary.valid_price_count === 0
          ? summary.message || 'Data tersedia, tetapi tidak ada harga bulanan valid.'
          : '';
      setSummaryEmptyState(emptyMessage);
    }

    function scheduleSummaryRefresh() {
      const requestId = ++SUMMARY_REQUEST_ID;
      clearTimeout(SUMMARY_FILTER_TIMER);
      setSummaryApiError('');
      setSummaryEmptyState('');
      if (CURRENT_DATA_SOURCE !== 'api' || publicFilter.survey) return;
      SUMMARY_FILTER_TIMER = setTimeout(async () => {
        try {
          const response = publicFilter.catalogue
            ? await TobaKostApi.listingSummary(publicFilter.catalogue)
            : await TobaKostApi.summary(getSummaryFilters());
          if (!response.ok) {
            let detail = '';
            try {
              const body = await response.json();
              detail = body.message ? `: ${body.message}` : '';
            } catch (parseError) {
              console.warn('Respons error API ringkasan tidak berisi JSON.', parseError);
            }
            throw new Error(`API ringkasan merespons HTTP ${response.status}${detail}`);
          }

          const summary = await response.json();
          if (requestId !== SUMMARY_REQUEST_ID) return;
          if (publicFilter.catalogue) {
            if (!summary || typeof summary.suppressed !== 'boolean' ||
                (!summary.suppressed && (!Number.isSafeInteger(summary.count) ||
                  summary.count < 10 || !Number.isFinite(summary.mean) || !Number.isFinite(summary.median)))) {
              throw new Error('Ringkasan katalog tidak valid.');
            }
            listingSummary = summary;
            renderPublicOverview();
            renderPublicDistributions();
            setupPlotDownloads();
            return;
          }
          if (!summary || summary.status !== 'ok') {
            throw new Error(summary && summary.message ? summary.message : 'Respons API ringkasan tidak valid.');
          }
          updateSummaryKpis(summary);
          setSummaryApiError('');
        } catch (error) {
          if (requestId === SUMMARY_REQUEST_ID) {
            if (publicFilter.catalogue) {
              listingSummary = { suppressed: true, status: 'error' };
              renderPublicOverview();
              renderPublicDistributions();
              setSummaryApiError('Ringkasan katalog gagal dimuat. Periksa batas filter atau coba lagi.');
              return;
            }
            setSummaryApiError(
              'Ringkasan API gagal dimuat untuk filter aktif. KPI tetap menampilkan perhitungan lokal dari data terfilter.'
            );
            console.warn('API ringkasan tidak tersedia; KPI lokal tetap mengikuti filter aktif.', error);
          }
        }
      }, 250);
    }

    function matchesFacilityFilter(r, facility) {
      const normalize = value => String(value ?? '').trim().toLowerCase().replace(/\s+/g, ' ');
      const matchesValue = (value, acceptedValues) => acceptedValues.includes(normalize(value));
      const hasToken = (value, acceptedValues) => String(value ?? '')
        .split(',')
        .some(token => acceptedValues.includes(normalize(token)));
      const hasFlag = value => Number(value) === 1;
      const selectedFilter = normalize(facility);

      if (!selectedFilter || selectedFilter === 'all') return true;

      switch (selectedFilter) {
        case 'dipan': return hasFlag(r.ada_dipan) || hasToken(r.fasilitas_kamar_detail, ['dipan', 'rangka tempat tidur / dipan']);
        case 'kasur': return hasFlag(r.ada_kasur) || hasToken(r.fasilitas_kamar_detail, ['kasur']);
        case 'lemari': return hasFlag(r.ada_lemari) || hasToken(r.fasilitas_kamar_detail, ['lemari']);
        case 'meja_belajar': return hasFlag(r.ada_meja_belajar) || hasToken(r.fasilitas_kamar_detail, ['meja & kursi', 'meja saja', 'meja']);
        case 'tv': return hasFlag(r.ada_tv) || hasToken(r.fasilitas_kamar_detail, ['televisi', 'televisi (tv)']);
        case 'cermin': return hasFlag(r.ada_cermin) || hasToken(r.fasilitas_kamar_detail, ['cermin']);
        case 'kulkas_mini': return hasFlag(r.ada_kulkas_pribadi) || hasToken(r.fasilitas_kamar_detail, ['kulkas mini/pribadi', 'kulkas mini', 'kulkas pribadi']);
        case 'ventilasi': return hasToken(r.fasilitas_kamar_detail, ['ventilasi', 'ventilasi jendela']);
        case 'gorden': return hasToken(r.fasilitas_kamar_detail, ['gorden']);
        case 'rak_sepatu': return hasToken(r.fasilitas_kamar_detail, ['rak sepatu']);
        case 'gantungan_baju': return hasToken(r.fasilitas_kamar_detail, ['gantungan baju']);
        case 'kamar_kosong': return hasToken(r.fasilitas_kamar_detail, ['kamar kosong']) || matchesValue(r.fasilitas, ['kamar kosong (tanpa furnitur)']);
        case 'ac': return matchesValue(r.ac_non_ac, ['ac']);
        case 'non_ac': return matchesValue(r.ac_non_ac, ['non-ac']);
        case 'km_dalam': return matchesValue(r.tipe_kamar_mandi, ['dalam']);
        case 'km_luar': return matchesValue(r.tipe_kamar_mandi, ['luar']);
        case 'kloset_duduk': return hasFlag(r.kloset_duduk) || hasToken(r.kelengkapan_kamar_mandi, ['menggunakan kloset duduk', 'toilet duduk', 'kloset duduk']);
        case 'kloset_jongkok': return hasFlag(r.kloset_jongkok) || hasToken(r.kelengkapan_kamar_mandi, ['menggunakan kloset jongkok', 'toilet jongkok', 'kloset jongkok']);
        case 'shower': return hasFlag(r.ada_shower) || hasToken(r.kelengkapan_kamar_mandi, ['shower']);
        case 'water_heater': return hasFlag(r.ada_water_heater) || hasToken(r.kelengkapan_kamar_mandi, ['water heater']);
        case 'bak_mandi': return hasToken(r.kelengkapan_kamar_mandi, ['bak mandi']);
        case 'air_pdam': return matchesValue(r.sumber_air_utama, ['air pdam']);
        case 'air_sumur_bor': return matchesValue(r.sumber_air_utama, ['air sumur bor']);
        case 'air_sumur_gali': return matchesValue(r.sumber_air_utama, ['air sumur gali']);
        case 'air_gunung': return matchesValue(r.sumber_air_utama, ['air gunung']);
        case 'wifi': return matchesValue(r.wifi_non_wifi, ['wifi']);
        case 'non_wifi': return matchesValue(r.wifi_non_wifi, ['non-wifi']);
        case 'dapur_pribadi': return matchesValue(r.dapur, ['pribadi']) || matchesValue(r.fasilitas_dapur_kulkas, ['dapur pribadi dan kulkas pribadi dikamar']);
        case 'dapur_bersama_kulkas': return matchesValue(r.fasilitas_dapur_kulkas, ['dapur bersama dengan kulkas']);
        case 'dapur_bersama_tanpa_kulkas': return matchesValue(r.fasilitas_dapur_kulkas, ['dapur bersama tanpa kulkas']);
        case 'kulkas_bersama': return matchesValue(r.fasilitas_dapur_kulkas, ['hanya kulkas bersama']);
        case 'tanpa_dapur': return matchesValue(r.dapur, ['tidak ada']) || matchesValue(r.fasilitas_dapur_kulkas, ['tidak ada fasilitas dapur dan kulkas']);
        case 'laundry_kos': return matchesValue(r.fasilitas_cuci_jemur, ['tersedia layanan laundry kos (gratis/berbayar)']);
        case 'mesin_cuci_jemur': return matchesValue(r.fasilitas_cuci_jemur, ['tersedia mesin cuci bersama dan area jemuran']);
        case 'mesin_cuci_saja': return matchesValue(r.fasilitas_cuci_jemur, ['hanya mesin cuci bersama']);
        case 'jemuran_saja': return matchesValue(r.fasilitas_cuci_jemur, ['hanya area penjemuran', 'hanya area penjemuran tanpa mesin cuci']);
        case 'tanpa_cuci_jemur': return matchesValue(r.fasilitas_cuci_jemur, ['tidak ada area jemuran & mesin cuci', 'tidak ada area jemuran dan mesin cuci']);
        case 'penjaga_cctv': return matchesValue(r.keamanan_kos, ['penjaga & cctv']);
        case 'penjaga_satpam': return matchesValue(r.keamanan_kos, ['penjaga/satpam']);
        case 'cctv':
        case 'cctv_saja': return matchesValue(r.keamanan_kos, ['cctv', 'cctv saja']);
        case 'tanpa_keamanan': return matchesValue(r.keamanan_kos, ['tidak ada']);
        case 'parkir_mobil_motor': return matchesValue(r.lahan_parkir, ['mobil & motor']);
        case 'parkir_motor': return matchesValue(r.lahan_parkir, ['motor', 'motor saja']);
        case 'tanpa_parkir': return matchesValue(r.lahan_parkir, ['tidak ada']);
        case 'bebas_24jam': return matchesValue(r.aturan_jam_malam_masuk, ['bebas 24 jam']);
        case 'jam_malam': return matchesValue(r.aturan_jam_malam_masuk, ['ada batas jam malam']);
        case 'listrik_termasuk': return matchesValue(r.skema_biaya_listrik, ['termasuk sewa']);
        case 'listrik_token': return matchesValue(r.skema_biaya_listrik, ['token sendiri']);
        default: return false;
      }
    }

    function applyGlobalFilter(changedId) {
      const kec = document.getElementById('filterKecamatan').value;
      const kat = document.getElementById('filterKategori').value;
      const statusPenyewa = document.getElementById('filterStatusPenyewa').value;
      const jenisKos = document.getElementById('filterJenisKos').value;
      const per = document.getElementById('filterPeriode').value;
      const tahun = document.getElementById('filterTahun').value;
      const minPrice = Number(document.getElementById('filterHargaMin').value);
      const maxPrice = Number(document.getElementById('filterHargaMax').value);
      const facility = document.getElementById('filterFasilitas').value;

      const filters = {
        kec,
        kat,
        statusPenyewa,
        jenisKos,
        per,
        tahun,
        minPrice,
        maxPrice,
        facility,
        minPriceActive: document.getElementById('filterHargaMin').value !== '',
        maxPriceActive: document.getElementById('filterHargaMax').value !== ''
      };
      const isPublic = publicDashboard();
      FILTERED_RECORDS = isPublic ? [] : ALL_RECORDS.filter(r => matchesGlobalFilters(r, filters));
      publicFilter = isPublic ? pickPublicFilter(changedId) : {};
      listingSummary = null;
      const scopeNote = document.getElementById('publicAnalyticScopeNote');
      const scopeLabel = publicFilter.survey
        ? `${publicFilter.survey.name}: ${publicFilter.survey.group.label}`
        : publicFilter.catalogue ? 'Katalog listing berizin' : '';
      scopeNote.classList.toggle('hidden', !scopeLabel);
      scopeNote.textContent = scopeLabel
        ? `Filter aktif · ${scopeLabel}. KPI dan grafik terkait mengikuti filter. Grafik survei lainnya tetap mencakup Kabupaten Toba.`
        : '';

      if (!isPublic) {
        const available = CURRENT_DATA_SOURCE === 'api';
        setSampleCount(available ? FILTERED_RECORDS.length : null, ALL_RECORDS.length,
          'sampel', 'Jumlah sampel menunggu data survei.');
      }

      renderTab1();
      renderTab2();
      renderTab3();
      renderTab4();
      runKostFinder();
      renderTab6();
      populateEvalDropdown();
      renderTab9();
      renderTab10();
      refreshTableControls();
      setupPlotDownloads();
      if (!document.getElementById('tab4').classList.contains('hidden')) initOrUpdateMap();
      scheduleSummaryRefresh();
    }

    function matchesGlobalFilters(r, filters) {
      if (filters.kec !== 'ALL' && r.kecamatan !== filters.kec) return false;
      if (filters.kat !== 'ALL' && normalizeCategory(r.kategori_penghuni) !== filters.kat) return false;
      if (filters.statusPenyewa !== 'ALL' &&
          normalizeLabel(r.status_penyewa) !== normalizeLabel(filters.statusPenyewa)) return false;
      if (filters.jenisKos !== 'ALL' && String(r.jenis_kos || '').toLowerCase() !== filters.jenisKos) return false;
      if (filters.per !== 'ALL' && r.sewa_tahunan_bulanan !== filters.per) return false;
      if (filters.tahun !== 'ALL' && String(r.tahun_mulai_sewa) !== filters.tahun) return false;
      if (filters.minPriceActive && r.harga_bulanan_norm < filters.minPrice) return false;
      if (filters.maxPriceActive && r.harga_bulanan_norm > filters.maxPrice) return false;
      if (!matchesFacilityFilter(r, filters.facility)) return false;
      return true;
    }

    function resetGlobalFilter() {
      document.getElementById('filterKecamatan').value = 'ALL';
      document.getElementById('filterKategori').value = 'ALL';
      document.getElementById('filterStatusPenyewa').value = 'ALL';
      document.getElementById('filterJenisKos').value = 'ALL';
      document.getElementById('filterPeriode').value = 'ALL';
      document.getElementById('filterTahun').value = 'ALL';
      document.getElementById('filterHargaMin').value = '';
      document.getElementById('filterHargaMax').value = '';
      document.getElementById('filterAreaMin').value = '';
      document.getElementById('filterPublicFacility').value = 'ALL';
      document.getElementById('filterFasilitas').value = 'ALL';
      KOST_TYPE_FILTER = 'ALL';
      applyGlobalFilter();
    }

    function toggleSidebar() {
      document.body.classList.toggle('sidebar-collapsed');
      try {
        localStorage.setItem('tobakost-sidebar-collapsed', document.body.classList.contains('sidebar-collapsed') ? '1' : '0');
      } catch (e) {
        console.warn('Preferensi sidebar tidak dapat disimpan.', e);
      }
      setTimeout(() => resizeVisiblePlots(), 220);
    }

    function toggleMobileSidebar() {
      document.body.classList.toggle('mobile-sidebar-open');
    }

    function closeMobileSidebar() {
      document.body.classList.remove('mobile-sidebar-open');
    }

    function setupPlotDownloads() {
      document.querySelectorAll('.js-plotly-plot').forEach(plot => {
        const card = plot.closest('.card-dark');
        if (!card || card.querySelector('.plot-download')) return;
        const title = Array.from(card.children).find(child => child.tagName === 'H3');
        if (!title) return;

        const header = document.createElement('div');
        header.className = 'plot-card-header';
        card.insertBefore(header, title);
        header.append(title);

        const button = document.createElement('button');
        button.type = 'button';
        button.className = 'plot-download';
        button.textContent = 'Unduh PNG';
        button.setAttribute('aria-label', `Unduh grafik ${title.textContent.trim()} sebagai PNG`);
        button.addEventListener('click', () => {
          button.disabled = true;
          Promise.resolve(Plotly.downloadImage(plot, {
            format: 'png',
            filename: plot.id || 'tobakost-grafik',
            width: 1200,
            height: 720,
            scale: 2
          })).catch(error => {
            console.error('Grafik gagal diunduh.', error);
            window.alert(`Grafik gagal diunduh: ${error.message}`);
          }).finally(() => { button.disabled = false; });
        });
        header.append(button);
      });
    }

    let overviewDistrictPlot = null;

    function bindOverviewDistrictFilter(plot) {
      if (!plot || plot === overviewDistrictPlot || typeof plot.on !== 'function') return;
      overviewDistrictPlot = plot;
      plot.on('plotly_click', event => {
        const district = event.points?.[0]?.x;
        const filter = document.getElementById('filterKecamatan');
        if (!filter || !Array.from(filter.options).some(option => option.value === district)) return;
        filter.value = filter.value === district ? 'ALL' : district;
        applyGlobalFilter('filterKecamatan');
      });
    }

    let publicDistrictPlot = null;

    function renderPublicDistrictTreemap() {
      const card = document.getElementById('publicDistrictChart');
      if (!card) return;
      const isPublic = publicDashboard();
      card.classList.toggle('hidden', !isPublic);
      if (!isPublic) return;
      const districts = publishedDistricts();
      if (!setPlotEmptyState('plotPublicDistrictTree', 'plotPublicDistrictTreeEmpty',
        districts.length ? '' : 'Agregat kecamatan belum tersedia.')) return;

      const filter = document.getElementById('filterKecamatan');
      const plot = Plotly.react('plotPublicDistrictTree', [{
        type: 'treemap',
        ids: ['toba', ...districts.map(row => row.label)],
        labels: ['Kabupaten Toba', ...districts.map(row => row.label)],
        parents: ['', ...districts.map(() => 'toba')],
        values: [districts.reduce((sum, row) => sum + row.count, 0), ...districts.map(row => row.count)],
        branchvalues: 'total',
        marker: { colors: ['#334155', ...districts.map(row => row.label === filter?.value ? '#0f766e' : '#2563eb')] },
        textinfo: 'label+value', textfont: { color: '#ffffff', size: 12 },
        hovertemplate: '<b>%{label}</b><br>%{value} observasi terpublikasi<extra></extra>'
      }], baseDarkLayout({ uniformtext: { minsize: 10, mode: 'hide' }, margin: { t: 12, r: 8, b: 12, l: 8 } }), PLOTLY_CONFIG);
      plot?.then?.(chart => {
        if (chart === publicDistrictPlot || typeof chart.on !== 'function') return;
        publicDistrictPlot = chart;
        chart.on('plotly_treemapclick', event => {
          const point = event.points?.[0];
          const id = point?.id ?? point?.label;
          if (!filter || !id) return;
          if (id === 'toba' || Array.from(filter.options).some(option => option.value === id)) {
            filter.value = filter.value === id || id === 'toba' ? 'ALL' : id;
            applyGlobalFilter('filterKecamatan');
          }
          return false;
        });
      });
    }

    const PUBLIC_GROUP_NOTICE = 'Agregat tidak ditampilkan jika kelompok atau komplemennya terlalu kecil.';
    const ADMIN_DETAIL_NOTICE = 'Rincian ini tersedia untuk admin berizin. Mode publik hanya menampilkan ringkasan agregat.';
    const publicPriceGroups = (key) => {
      const selected = publicFilter.survey;
      if (selected?.key === key) return [selected.group];
      if (key === 'district' && publicFilter.catalogue) return listingSummary?.districts || [];
      return APP_PAYLOAD.public_price_groups?.[key] || [];
    };

    function renderPublicPriceChart(plotId, groups, metric, label, type = 'bar', mode = 'lines+markers') {
      if (!setPlotEmptyState(plotId, `${plotId}Empty`, groups.length ? '' : PUBLIC_GROUP_NOTICE)) return;
      Plotly.react(plotId, [{
        type, mode: type === 'scatter' ? mode : undefined,
        x: groups.map(group => group.label),
        y: groups.map(group => group[metric]),
        customdata: groups.map(group => group.count),
        marker: { color: '#2563eb' },
        hovertemplate: '<b>%{x}</b><br>Rp %{y:,.0f}/bulan<br>Jumlah observasi: %{customdata}<extra></extra>'
      }], baseDarkLayout({
        xaxis: { type: 'category', automargin: true },
        yaxis: { title: `${label} (Rp/bulan)`, tickprefix: 'Rp ', tickformat: ',.0f' }
      }), PLOTLY_CONFIG);
    }

    function drawOverviewDistrictPlot(traces) {
      const plot = Plotly.react('plotKecamatanBar', traces, baseDarkLayout({
        barmode: 'group', hovermode: 'x unified',
        xaxis: { tickangle: -45 },
        yaxis: { title: 'Tarif bulanan', tickprefix: 'Rp', tickformat: ',.0f', rangemode: 'tozero' },
        legend: { y: 1.16 }, margin: { t: 62, r: 12, b: 72, l: 64 }
      }), PLOTLY_CONFIG);
      plot?.then?.(bindOverviewDistrictFilter);
    }

    function drawFacilityPrevalencePlot(traces) {
      Plotly.react('plotFacilityPrevalence', traces, baseDarkLayout({
        barmode: 'group',
        yaxis: { title: 'Proporsi sampel (%)', ticksuffix: '%', range: [0, 100] },
        legend: { orientation: 'h', y: 1.15 }, margin: { t: 60, r: 12, b: 60, l: 58 }
      }), PLOTLY_CONFIG);
    }

    function drawDistrictDistributionPlot(traces) {
      Plotly.react('plotBoxKecamatan', traces, baseDarkLayout({
        boxmode: 'group', hovermode: 'closest',
        yaxis: { title: 'Tarif Bulanan (Rp)', tickprefix: 'Rp ', tickformat: ',.0f' }
      }), PLOTLY_CONFIG);
    }

    function drawAreaHistogramPlot(traces) {
      Plotly.react('plotDistribusiLuasKamar', traces, baseDarkLayout({
        xaxis: { title: 'Luas kamar (m²)' },
        yaxis: { title: 'Jumlah observasi kamar', rangemode: 'tozero' },
        hovermode: 'closest'
      }), PLOTLY_CONFIG);
    }

    function renderPublicOverview() {
      const selected = publicFilter.survey;
      const catalogue = Boolean(publicFilter.catalogue);
      const result = catalogue ? listingSummary : selected?.group;
      const scoped = catalogue || Boolean(selected);
      const district = selected ? [selected.group] : publicPriceGroups('district');
      const stats = catalogue ? listingSummary?.facility_groups || {} : APP_PAYLOAD.survey_eda?.facility_groups || {};
      const total = APP_PAYLOAD.total_records;
      const unavailable = catalogue && (!listingSummary || listingSummary.suppressed);
      const noResult = listingSummary?.status === 'error' ? 'Ringkasan katalog gagal dimuat.'
        : listingSummary ? restrictedCatalogueMessage : 'Memuat ringkasan katalog…';
      const scopeLabel = selected ? `${selected.name}: ${selected.group.label}` : 'Katalog listing berizin';
      const setText = (id, text) => { document.getElementById(id).textContent = text; };
      setText('overviewDistrictPriceTitle', selected
        ? 'Rata-rata dan Median Tarif Kelompok Terpilih'
        : 'Rata-rata dan Median Tarif per Kecamatan');
      setText('overviewDistrictPriceNote', selected ? scopeLabel : catalogue
        ? 'Ringkasan tarif dari listing yang cocok dengan filter.'
        : 'Klik batang untuk menyorot kecamatan pada peta dan treemap.');
      setText('kpiObservationLabel', catalogue ? 'Listing yang cocok' : 'Jumlah observasi');
      setText('kpiTotalKosLabel', catalogue ? 'Total listing berizin' : 'Jumlah unit kos unik');
      const facilities = Object.entries(stats).map(([label, values]) => [label, ...Object.values(values)])
        .filter(([, yes, no]) => yes?.count >= 10 && no?.count >= 10);

      document.getElementById('kpiKecamatanCount').textContent = formatKpiCount(publishedDistricts().length);
      document.getElementById('kpiMeanCtx').textContent = 'Rata-rata seluruh kohort publik.';
      document.getElementById('kpiMedianCtx').textContent = 'Tarif publik dibulatkan.';
      setText('periodCakupan', 'Ringkasan mencakup seluruh Kabupaten Toba.');
      document.getElementById('periodCakupan').classList.toggle('hidden', scoped);
      if (scoped) {
        const count = unavailable ? null : result.count;
        setSampleCount(count, catalogue ? listingSummary?.total_listings : total,
          catalogue ? 'listing' : 'sampel', unavailable ? noResult : '');
        setText('kpiTotalUnit', count === null ? '—' : formatKpiCount(count));
        setText('kpiTotalKos', catalogue && Number.isSafeInteger(result?.total_listings)
          ? formatKpiCount(result.total_listings) : '—');
        setText('kpiKecamatanCount', catalogue && count !== null
          ? formatKpiCount(result.districts.length)
          : selected?.key === 'district' ? '1' : '—');
        setText('kpiMeanHarga', unavailable ? '—' : fmtRp(result.mean));
        setText('kpiMedianHarga', unavailable ? '—' : fmtRp(result.median));
        setText('kpiSubDesa', catalogue ? 'Listing dalam cakupan filter' : 'Observasi dalam kelompok terpilih');
        setText('kpiUniqueBaseline', catalogue ? 'Seluruh entri katalog publik' : 'Unit unik tidak dirinci per kelompok');
        setText('kpiDistrictBaseline', catalogue ? 'Kecamatan dengan agregat yang ditampilkan'
          : selected?.key === 'district' ? selected.group.label : 'Kecamatan tidak dirinci per kelompok');
        setText('kpiMedianBaseline', scopeLabel);
        setText('kpiMeanCtx', scopeLabel);
      } else {
        setSampleCount(total, total, 'sampel', 'Jumlah sampel menunggu data survei.');
      }
      for (const [metric, label, suffix] of [['median', 'Median', 'Median'], ['mean', 'Rata-rata', 'Mean']]) {
        renderPublicPriceChart('plotStatus' + suffix, publicPriceGroups('tenant'), metric, label);
        renderPublicPriceChart('plotKategoriKecamatan' + suffix, publicPriceGroups('occupant'), metric, label);
      }

      if (setPlotEmptyState('plotKecamatanBar', 'plotKecamatanBarEmpty', district.length ? '' : catalogue ? noResult : PUBLIC_GROUP_NOTICE)) {
        drawOverviewDistrictPlot( [['mean', 'Rata-rata', '#2563eb'], ['median', 'Median', '#10b981']]
          .map(([metric, name, color]) => ({
            type: 'bar', name,
            x: district.map(group => group.label), y: district.map(group => group[metric]),
            customdata: district.map(group => group.count), marker: { color },
            hovertemplate: '<b>%{x}</b><br>Rp %{y:,.0f}/bulan<br>Jumlah observasi: %{customdata}<extra>%{fullData.name}</extra>'
          })));
      }
      if (setPlotEmptyState('plotFacilityPrevalence', 'plotFacilityPrevalenceEmpty', facilities.length ? '' : PUBLIC_GROUP_NOTICE)) {
        drawFacilityPrevalencePlot([[1, 'Tersedia / Dalam', '#10b981'], [2, 'Tidak tersedia / Luar', '#94a3b8']]
          .map(([index, name, color]) => ({
            type: 'bar', name, marker: { color },
            x: facilities.map(group => group[0]),
            y: facilities.map(group => 100 * group[index].count / (group[1].count + group[2].count)),
            customdata: facilities.map(group => group[index].count),
            hovertemplate: '<b>%{x}</b><br>Proporsi: %{y:.1f}%<br>Jumlah observasi: %{customdata}<extra>%{fullData.name}</extra>'
          })));
      }
    }

    function renderPublicDistributionChart(plotId, groups, options = {}) {
      if (!setPlotEmptyState(plotId, `${plotId}Empty`, groups.length ? '' : PUBLIC_GROUP_NOTICE)) return;
      const labels = groups.map(group => `${group.label} (n=${group.count})`);
      const hasQuartiles = groups.every(group => Number.isFinite(group.q1) && Number.isFinite(group.q3));
      const traces = hasQuartiles
        ? [
            {
              type: 'box',
              name: 'Sebaran Q1–Q3 & Median',
              boxpoints: false,
              x: labels,
              q1: groups.map(group => group.q1),
              median: groups.map(group => group.median),
              q3: groups.map(group => group.q3),
              lowerfence: groups.map(group => group.q1),
              upperfence: groups.map(group => group.q3),
              marker: { color: options.boxColor || '#2563eb' },
              line: { color: options.boxColor || '#2563eb' },
              hoverinfo: 'y+name'
            },
            {
              type: 'scatter',
              mode: 'lines+markers',
              name: 'Rata-rata (Mean)',
              x: labels,
              y: groups.map(group => group.mean),
              customdata: groups.map(group => [group.count, group.q1, group.median, group.q3]),
              line: { color: '#f59e0b', width: 2.2, dash: 'dot' },
              marker: { color: '#d97706', size: 8 },
              hovertemplate: '<b>%{x}</b><br>Rata-rata: Rp %{y:,.0f}<br>Median: Rp %{customdata[2]:,.0f}<br>Q1–Q3: Rp %{customdata[1]:,.0f} – Rp %{customdata[3]:,.0f}<extra></extra>'
            }
          ]
        : [
            {
              type: 'bar',
              name: 'Median',
              x: labels,
              y: groups.map(group => group.median),
              customdata: groups.map(group => group.count),
              marker: { color: options.boxColor || '#2563eb' },
              hovertemplate: '<b>%{x}</b><br>Median: Rp %{y:,.0f}/bulan<br>n = %{customdata}<extra></extra>'
            }
          ];
      Plotly.react(plotId, traces, baseDarkLayout({
        xaxis: { type: 'category', title: options.xaxisTitle || '', automargin: true },
        yaxis: { title: 'Tarif Bulanan (Rp)', tickprefix: 'Rp ', tickformat: ',.0f', rangemode: 'tozero' },
        legend: { orientation: 'h', y: -0.22, x: 0.5, xanchor: 'center' },
        margin: { t: 24, r: 20, b: 68, l: 74 }
      }), PLOTLY_CONFIG);
    }

    function renderPublicDistributions() {
      const districts = publicPriceGroups('district');
      if (setPlotEmptyState('plotBoxKecamatan', 'plotBoxKecamatanEmpty', districts.length ? '' : PUBLIC_GROUP_NOTICE)) {
        drawDistrictDistributionPlot([{
          type: 'box', name: 'Rentang Q1–Q3', boxpoints: false,
          x: districts.map(row => row.label), q1: districts.map(row => row.q1),
          median: districts.map(row => row.median), q3: districts.map(row => row.q3),
          lowerfence: districts.map(row => row.q1), upperfence: districts.map(row => row.q3),
          marker: { color: '#2563eb' }
        }]);
      }
      const { edges = [], counts = [] } = APP_PAYLOAD.survey_eda?.area_histogram || {};
      if (setPlotEmptyState('plotDistribusiLuasKamar', 'plotDistribusiLuasKamarEmpty', counts.length ? '' : PUBLIC_GROUP_NOTICE)) {
        drawAreaHistogramPlot([{
          type: 'bar', marker: { color: '#0f766e' },
          x: counts.map((_, i) => `${Math.round(edges[i] * 10) / 10}–${Math.round(edges[i + 1] * 10) / 10} m²`),
          y: counts
        }]);
      }
      const capacityGroups = publicPriceGroups('capacity');
      if (capacityGroups.length) {
        renderPublicDistributionChart('plotTahunSewa', capacityGroups, {
          xaxisTitle: 'Kapasitas Penghuni Kamar',
          boxColor: '#0284c7'
        });
      } else {
        renderPublicPriceChart('plotTahunSewa', publicPriceGroups('year'), 'mean', 'Rata-rata', 'scatter');
      }
      const periods = publicPriceGroups('period').map(group => ({
        ...group, label: group.label === 'bulanan' ? 'Per bulan' : 'Per tahun'
      }));
      renderPublicPriceChart('plotPeriodeSewa', periods, 'median', 'Median');
      document.getElementById('plotTipeTarifNote').textContent = 'Lantai 2 ke atas digabungkan pada mode publik.';
      renderPublicPriceChart('plotTipeTarif', publicPriceGroups('floor'), 'median', 'Median');
    }

    function renderPublicEdaDetails() {
      renderPublicPriceChart('plotFurniturKategori', publicPriceGroups('furniture'), 'median', 'Median');
      renderPublicPriceChart('plotKeamananTarif', publicPriceGroups('security'), 'median', 'Median');
      renderPublicPriceChart('plotListrikParkirTarif', publicPriceGroups('parking'), 'median', 'Median');
      const facilityGroups = publicPriceGroups('facility_count').length
        ? publicPriceGroups('facility_count')
        : publicPriceGroups('score');
      renderPublicDistributionChart('plotFasilitasTarif', facilityGroups, {
        xaxisTitle: publicPriceGroups('facility_count').length ? 'Jumlah Fasilitas Kamar' : 'Skor Kelengkapan Fasilitas',
        boxColor: '#10b981'
      });

      const waterId = 'plotSumberAirTarif';
      const waterMatrix = APP_PAYLOAD.public_crosstabs?.water_utilities;
      if (waterMatrix && Array.isArray(waterMatrix.y) && waterMatrix.y.length >= 2) {
        if (!setPlotEmptyState(waterId, `${waterId}Empty`, '')) return;
        const isNarrow = typeof window !== 'undefined' && window.innerWidth < 640;
        const shortX = {
          'Non-Wi-Fi': 'Non-WiFi',
          'Wi-Fi': 'Wi-Fi',
          'Listrik Termasuk': 'Listrik Incl.',
          'Token Sendiri': 'Token'
        };
        const shortY = {
          'Air Gunung': 'Gunung',
          'Air PDAM': 'PDAM',
          'Air Sumur Bor': 'Sumur Bor',
          'Air Sumur Gali': 'Sumur Gali'
        };
        const xLabels = isNarrow ? waterMatrix.x.map(label => shortX[label] || label) : waterMatrix.x;
        const yLabels = isNarrow ? waterMatrix.y.map(label => shortY[label] || label) : waterMatrix.y;
        const textMatrix = waterMatrix.z.map((row, ri) =>
          row.map((val, ci) => {
            const nVal = waterMatrix.counts?.[ri]?.[ci];
            if (val === null || val === undefined) return 'n<10';
            if (isNarrow) return `${Math.round(val / 1000)}rb<br>n=${nVal}`;
            return `${fmtRp(val)}<br>(n=${nVal})`;
          })
        );
        const hoverCustom = waterMatrix.z.map((row, ri) =>
          row.map((_, ci) => [waterMatrix.y[ri], waterMatrix.x[ci], waterMatrix.counts?.[ri]?.[ci] ?? 0])
        );
        Plotly.react(waterId, [{
          type: 'heatmap',
          x: xLabels,
          y: yLabels,
          z: waterMatrix.z,
          customdata: hoverCustom,
          text: textMatrix,
          texttemplate: '%{text}',
          textfont: { size: isNarrow ? 9 : 11 },
          colorscale: 'Blues',
          hoverongaps: false,
          showscale: !isNarrow,
          colorbar: { title: 'Median', tickprefix: 'Rp ' },
          hovertemplate: '<b>%{customdata[0]} × %{customdata[1]}</b><br>Median: Rp %{z:,.0f}/bln<br>Observasi: %{customdata[2]}<extra></extra>'
        }], baseDarkLayout({
          margin: isNarrow ? { l: 72, t: 18, r: 10, b: 56 } : { l: 118, t: 24, r: 24, b: 68 },
          xaxis: { type: 'category', tickangle: isNarrow ? -20 : -15, automargin: true },
          yaxis: { type: 'category', automargin: true }
        }), PLOTLY_CONFIG);
        return;
      }

      const water = publicPriceGroups('water');
      renderPublicPriceChart(waterId, water, 'median', 'Median', 'bar');
    }

    function renderTab1() {
      renderPublicDistrictTreemap();
      if (publicDashboard()) {
        renderPublicOverview();
        return;
      }
      document.getElementById('periodCakupan').classList.toggle('hidden', false);
      document.getElementById('kpiObservationLabel').textContent = 'Jumlah observasi';
      document.getElementById('kpiTotalKosLabel').textContent = 'Jumlah unit kos unik';
      const rows = FILTERED_RECORDS;
      const validPriceRows = rows.filter(r => positiveFiniteNumber(r.harga_bulanan_norm) !== null);
      const prices = validPriceRows.map(r => positiveFiniteNumber(r.harga_bulanan_norm));
      const allPrices = ALL_RECORDS.map(r => positiveFiniteNumber(r.harga_bulanan_norm)).filter(price => price !== null);
      const years = rows.map(r => Number(String(r.tahun_mulai_sewa).match(/\d{4}/)?.[0])).filter(Number.isFinite);
           const fmtPct = (v) => Math.abs(v).toFixed(1) + '%';
               const rp = (v) => fmtRp(v).replace(/\s/g, '&nbsp;');
      const chip = (cls, html) => `<span class="kpi-chip ${cls}">${html}</span>`;
      const arrow = (v) => (v >= 0 ? '&#9650;' : '&#9660;');
      const tone = (v) => (v > 0 ? 'up' : (v < 0 ? 'down' : 'flat'));
      const quant = (arr, p) => {
        if (!arr.length) return 0;
        const s = [...arr].sort((a, b) => a - b);
        const i = (s.length - 1) * p, lo = Math.floor(i), hi = Math.ceil(i);
        return s[lo] + (s[hi] - s[lo]) * (i - lo);
      };
      const setHtml = (id, html) => { document.getElementById(id).innerHTML = html; };
      const dataAvailable = CURRENT_DATA_SOURCE === 'api';
      const unitCount = countUniqueUnits(rows);
      const districtCount = countDistricts(rows);
      document.getElementById('kpiTotalUnit').textContent = dataAvailable ? formatKpiCount(rows.length) + ' Unit' : '\u2014';
      document.getElementById('kpiTotalKos').textContent = dataAvailable ? formatKpiCount(unitCount) + ' unit' : '\u2014';
      document.getElementById('kpiKecamatanCount').textContent = dataAvailable ? formatKpiCount(districtCount) : '\u2014';
      renderKpiComparisons(rows.length, unitCount, districtCount, chartMedian(prices));

      // KPI 2 (utama): rata-rata tarif + pembanding median & seluruh data
      document.getElementById('kpiMeanHarga').textContent = prices.length ? fmtRp(mean(prices)) : '—';
      if (prices.length) {
        const mu = mean(prices), md = median(prices), dMed = mu - md;
        let chips = chip(tone(dMed), `${arrow(dMed)} ${fmtRp(Math.abs(dMed))} (${fmtPct(md ? dMed / md * 100 : 0)}) ${dMed >= 0 ? 'di atas' : 'di bawah'} median`);
        if (rows.length < ALL_RECORDS.length) {
          const allMu = mean(allPrices);
          const d = allMu ? (mu - allMu) / allMu * 100 : 0;
          chips += ' ' + chip(tone(d), `${arrow(d)} ${fmtPct(d)} vs seluruh data`);
        }
        setHtml('kpiMeanCtx', chips + '<div style="margin-top:8px">Tarif bulanan per unit (kontrak tahunan dikonversi ke bulanan)</div>');
      } else {
        setHtml('kpiMeanCtx', 'Tidak ada sampel');
      }

      // KPI 3: median + kisaran umum
      document.getElementById('kpiMedianHarga').textContent = prices.length ? fmtRp(median(prices)) : '—';
      setHtml('kpiMedianCtx', prices.length
      ? `Kisaran umum (P25-P75):<br/><strong>${rp(quant(prices, 0.25))} - ${rp(quant(prices, 0.75))}</strong><br/>Termurah ${rp(Math.min(...prices))}<br/>Termahal ${rp(Math.max(...prices))}`
        : 'Tidak ada sampel');

      document.getElementById('periodCakupan').textContent = !dataAvailable
        ? 'Menunggu data API warehouse aktif.'
        : years.length
          ? `Periode mulai sewa dalam data: ${Math.min(...years)}–${Math.max(...years)} · ${rows.length} sampel setelah filter`
          : `Tidak ada data periode untuk filter ini · ${rows.length} sampel`;
      const kecList = ALL_16_KECAMATAN_TOBA;
      const activeKecs = kecList.filter(k => validPriceRows.some(r => r.kecamatan === k));
      const meanByKec = activeKecs.map(k => Math.round(mean(validPriceRows.filter(r => r.kecamatan === k).map(r => positiveFiniteNumber(r.harga_bulanan_norm)))));
      const medByKec = activeKecs.map(k => Math.round(median(validPriceRows.filter(r => r.kecamatan === k).map(r => positiveFiniteNumber(r.harga_bulanan_norm)))));

      if (setPlotEmptyState(
        'plotKecamatanBar',
        'plotKecamatanBarEmpty',
        activeKecs.length ? '' : 'Tidak ada data harga valid untuk ditampilkan pada kecamatan yang sesuai filter.'
      )) {
        drawOverviewDistrictPlot([
          { x: activeKecs, y: meanByKec, name: 'Rata-rata (Mean)', type: 'bar', marker: { color: '#3b82f6' } },
          { x: activeKecs, y: medByKec, name: 'Nilai Tengah (Median)', type: 'bar', marker: { color: '#10b981' } }
        ]);
      }

      const facilityGroups = [
        { label: 'AC', yes: rows.filter(r => r.ac_non_ac === 'ac'), no: rows.filter(r => r.ac_non_ac === 'non-ac') },
        { label: 'Wi-Fi', yes: rows.filter(r => r.wifi_non_wifi === 'wifi'), no: rows.filter(r => r.wifi_non_wifi === 'non-wifi') },
        { label: 'KM Dalam', yes: rows.filter(r => r.tipe_kamar_mandi === 'dalam'), no: rows.filter(r => r.tipe_kamar_mandi === 'luar') }
      ];
      const yesGroups = facilityGroups.filter(group => group.yes.length > 0);
      const noGroups = facilityGroups.filter(group => group.no.length > 0);
      const facilityTraces = [
        yesGroups.length ? {
          x: yesGroups.map(group => group.label),
          y: yesGroups.map(group => group.yes.length / (group.yes.length + group.no.length) * 100),
          customdata: yesGroups.map(group => group.yes.length),
          name: 'Tersedia / Dalam',
          type: 'bar',
          marker: { color: '#10b981' },
          hovertemplate: '<b>%{x} (Tersedia / Dalam)</b><br>Proporsi: %{y:.1f}%<br>Jumlah unit: %{customdata}<extra></extra>'
        } : null,
        noGroups.length ? {
          x: noGroups.map(group => group.label),
          y: noGroups.map(group => group.no.length / (group.yes.length + group.no.length) * 100),
          customdata: noGroups.map(group => group.no.length),
          name: 'Tidak tersedia / Luar',
          type: 'bar',
          marker: { color: '#94a3b8' },
          hovertemplate: '<b>%{x} (Tidak tersedia / Luar)</b><br>Proporsi: %{y:.1f}%<br>Jumlah unit: %{customdata}<extra></extra>'
        } : null
      ].filter(Boolean);
      if (setPlotEmptyState(
        'plotFacilityPrevalence',
        'plotFacilityPrevalenceEmpty',
        facilityTraces.length ? '' : 'Tidak ada data fasilitas untuk filter ini.'
      )) {
        drawFacilityPrevalencePlot(facilityTraces);
      }

      const statusColors = {
        Keluarga: '#7c3aed',
        Mahasiswa: '#2563eb',
        Pelajar: '#d97706',
        Pekerja: '#059669'
      };
      const categoryColors = Object.fromEntries(CATEGORY_META.map(item => [item.label, item.color]));
      renderGroupedPriceChart(
        'plotStatusMedian',
        'plotStatusMedianEmpty',
        summarizeByGroup(validPriceRows, 'status_penyewa'),
        'median',
        statusColors
      );
      renderGroupedPriceChart(
        'plotStatusMean',
        'plotStatusMeanEmpty',
        summarizeByGroup(validPriceRows, 'status_penyewa'),
        'mean',
        statusColors
      );
      renderGroupedPriceChart(
        'plotKategoriKecamatanMedian',
        'plotKategoriKecamatanMedianEmpty',
        summarizeByGroup(validPriceRows, 'kategori_penghuni'),
        'median',
        categoryColors
      );
      renderGroupedPriceChart(
        'plotKategoriKecamatanMean',
        'plotKategoriKecamatanMeanEmpty',
        summarizeByGroup(validPriceRows, 'kategori_penghuni'),
        'mean',
        categoryColors
      );

      const tbody = document.querySelector('#tableRingkasanKec tbody');
      const tableEmptyState = document.getElementById('tableRingkasanKecEmpty');
      tableEmptyState.textContent = activeKecs.length
        ? ''
        : 'Tidak ada data harga valid untuk kecamatan yang sesuai dengan filter saat ini.';
      tableEmptyState.classList.toggle('hidden', activeKecs.length > 0);
      tbody.innerHTML = activeKecs.map(k => {
        const sub = validPriceRows.filter(r => r.kecamatan === k);
        const p = sub.map(r => positiveFiniteNumber(r.harga_bulanan_norm));
        const dCount = new Set(sub.map(r => r.desa_kelurahan)).size;
        return `<tr>
          <td class="font-semibold text-white">${k}</td>
          <td>${sub.length} unit</td>
          <td>${dCount} desa</td>
          <td>${fmtRp(mean(p))}</td>
          <td>${fmtRp(median(p))}</td>
          <td>${fmtRp(Math.min(...p))}</td>
          <td>${fmtRp(Math.max(...p))}</td>
        </tr>`;
      }).join('');

      const villageGroups = new Map();
      validPriceRows.forEach(row => {
        const kecamatan = String(row.kecamatan ?? '').trim() || 'Tidak tercatat';
        const desa = String(row.desa_kelurahan ?? '').trim() || 'Tidak tercatat';
        const key = JSON.stringify([kecamatan, desa]);
        if (!villageGroups.has(key)) villageGroups.set(key, { kecamatan, desa, prices: [] });
        villageGroups.get(key).prices.push(positiveFiniteNumber(row.harga_bulanan_norm));
      });
      const villageSummaries = [...villageGroups.values()].map(group => ({
        ...group,
        mean: mean(group.prices),
        median: median(group.prices),
        minimum: Math.min(...group.prices),
        maximum: Math.max(...group.prices)
      })).sort((a, b) =>
        a.kecamatan.localeCompare(b.kecamatan, 'id') ||
        a.desa.localeCompare(b.desa, 'id')
      );
      const villageTbody = document.querySelector('#tableRingkasanDesa tbody');
      const villageEmptyState = document.getElementById('tableRingkasanDesaEmpty');
      villageEmptyState.textContent = villageSummaries.length
        ? ''
        : 'Tidak ada data harga valid untuk desa/kelurahan pada filter saat ini.';
      villageEmptyState.classList.toggle('hidden', villageSummaries.length > 0);
      villageTbody.innerHTML = villageSummaries.map(group => `
        <tr>
          <td class="font-semibold text-white">${group.kecamatan}</td>
          <td>${group.desa}</td>
          <td>${group.prices.length} unit</td>
          <td>${fmtRp(group.mean)}</td>
          <td>${fmtRp(group.median)}</td>
          <td>${fmtRp(group.minimum)}</td>
          <td>${fmtRp(group.maximum)}</td>
        </tr>
      `).join('');
    }

    function renderTab2() {
      if (publicDashboard()) {
        renderPublicDistributions();
        return;
      }
      const rows = FILTERED_RECORDS;
      const validPriceRows = rows.filter(r => positiveFiniteNumber(r.harga_bulanan_norm) !== null);
      const kmDalamRows = validPriceRows.filter(r => r.tipe_kamar_mandi === 'dalam');
      const kmLuarRows = validPriceRows.filter(r => r.tipe_kamar_mandi === 'luar');
      const boxTraces = [
        kmDalamRows.length ? {
          x: kmDalamRows.map(r => r.kecamatan),
          y: kmDalamRows.map(r => positiveFiniteNumber(r.harga_bulanan_norm)),
          name: 'KM Dalam',
          type: 'box',
          marker: { color: '#3b82f6' }
        } : null,
        kmLuarRows.length ? {
          x: kmLuarRows.map(r => r.kecamatan),
          y: kmLuarRows.map(r => positiveFiniteNumber(r.harga_bulanan_norm)),
          name: 'KM Luar',
          type: 'box',
          marker: { color: '#10b981' }
        } : null
      ].filter(Boolean);
      if (setPlotEmptyState(
        'plotBoxKecamatan',
        'plotBoxKecamatanEmpty',
        boxTraces.length
          ? ''
          : validPriceRows.length
            ? 'Data harga valid tersedia, tetapi tidak ada kelompok kamar mandi yang dapat ditampilkan untuk filter ini.'
            : 'Tidak ada data harga valid yang memenuhi kriteria filter untuk box plot.'
      )) {
        drawDistrictDistributionPlot(boxTraces);
      }

      const validAreaRows = rows
        .map(row => ({ row, size: positiveFiniteNumber(row.luas_kamar_m2) }))
        .filter(item => item.size !== null);

      const sizeCounts = new Map();
      validAreaRows.forEach(({ size }) => {
        const lowerBound = Math.floor(size / 5) * 5;
        sizeCounts.set(lowerBound, (sizeCounts.get(lowerBound) || 0) + 1);
      });
      const sizeBins = [...sizeCounts.entries()].sort((a, b) => a[0] - b[0]);
      if (setPlotEmptyState(
        'plotDistribusiLuasKamar',
        'plotDistribusiLuasKamarEmpty',
        sizeBins.length ? '' : 'Tidak ada luas kamar valid (angka positif) yang memenuhi kriteria filter.'
      )) {
        drawAreaHistogramPlot([{
          x: sizeBins.map(([lowerBound]) => `${lowerBound}–<${lowerBound + 5} m²`),
          y: sizeBins.map(([, count]) => count),
          type: 'bar',
          name: 'Jumlah kamar',
          marker: { color: '#0f766e' },
          hovertemplate: '<b>%{x}</b><br>Jumlah observasi: %{y} kamar<extra></extra>'
        }]);
      }

      const years = ['2023 atau sebelumnya', '2024', '2025', '2026'];
      const meanPriceByYearAndPeriod = period => years.map(year => {
        const prices = validPriceRows
          .filter(row =>
            String(row.tahun_mulai_sewa) === year &&
            row.sewa_tahunan_bulanan === period
          )
          .map(row => positiveFiniteNumber(row.harga_bulanan_norm))
          .filter(price => price !== null);
        const result = chartMean(prices);
        return result === null ? null : Math.round(result);
      });
      const yearTraces = [
        {
          x: years,
          y: meanPriceByYearAndPeriod('bulanan'),
          name: 'Sewa Bulanan',
          type: 'scatter',
          mode: 'lines+markers',
          line: { color: '#3b82f6', width: 3 }
        },
        {
          x: years,
          y: meanPriceByYearAndPeriod('tahunan'),
          name: 'Kontrak Tahunan (Ekuivalen/Bln)',
          type: 'scatter',
          mode: 'lines+markers',
          line: { color: '#10b981', width: 3 }
        }
      ];
      const hasYearData = yearTraces.some(trace => trace.y.some(value => finiteNumber(value) !== null));
      if (setPlotEmptyState(
        'plotTahunSewa',
        'plotTahunSewaEmpty',
        hasYearData ? '' : 'Tidak ada kombinasi tahun mulai sewa dan tarif valid untuk ditampilkan.'
      )) {
        Plotly.react('plotTahunSewa', yearTraces, baseDarkLayout({
          yaxis: {
            title: 'Rata-rata Tarif (Rp/Bln)',
            tickprefix: 'Rp ',
            tickformat: ',.0f',
            gridcolor: '#e2e8f0'
          }
        }), PLOTLY_CONFIG);
      }

      const periodGroups = ['bulanan', 'tahunan'].map(period => {
        const groupRows = validPriceRows.filter(row => row.sewa_tahunan_bulanan === period);
        return {
          period,
          rows: groupRows,
          median: groupRows.length ? chartMedian(groupRows.map(row => row.harga_bulanan_norm)) : null
        };
      }).filter(group => group.rows.length);
      if (setPlotEmptyState(
        'plotPeriodeSewa',
        'plotPeriodeSewaEmpty',
        periodGroups.length ? '' : 'Tidak ada harga valid untuk perbandingan periode sewa.'
      )) {
        Plotly.react('plotPeriodeSewa', [{
          x: periodGroups.map(group => group.period === 'bulanan' ? 'Per bulan' : 'Per tahun'),
          y: periodGroups.map(group => group.median),
          customdata: periodGroups.map(group => group.rows.length),
          type: 'bar',
          marker: { color: periodGroups.map(group => group.period === 'bulanan' ? '#2563eb' : '#10b981') },
          hovertemplate: '<b>%{x}</b><br>Median ekuivalen: Rp %{y:,.0f}/bln<br>Jumlah unit: %{customdata}<extra></extra>'
        }], baseDarkLayout({
          xaxis: { title: 'Periode sewa' },
          yaxis: { title: 'Median Tarif (Rp/Bln)', tickprefix: 'Rp ', tickformat: ',.0f' }
        }), PLOTLY_CONFIG);
      }

      const floorOrder = ['1', '2', '3', '4'];
      const floorCategories = [...new Set(validPriceRows
        .map(row => String(row.kategori_lantai ?? '').trim())
        .filter(Boolean))]
        .sort((a, b) => {
          const aOrder = floorOrder.indexOf(a);
          const bOrder = floorOrder.indexOf(b);
          return (aOrder < 0 ? floorOrder.length : aOrder) -
            (bOrder < 0 ? floorOrder.length : bOrder) ||
            a.localeCompare(b, 'id', { numeric: true });
        });
      const floorGroups = floorCategories.map(category => {
        const groupRows = validPriceRows.filter(row =>
          String(row.kategori_lantai ?? '').trim() === category
        );
        return { category, rows: groupRows };
      }).filter(group => group.rows.length >= 2);
      const hiddenFloorGroups = floorCategories
        .map(category => ({
          category,
          count: validPriceRows.filter(row => String(row.kategori_lantai ?? '').trim() === category).length
        }))
        .filter(group => group.count < 2);
      document.getElementById('plotTipeTarifNote').textContent = hiddenFloorGroups.length
        ? `Kategori tidak ditampilkan karena n < 2: ${hiddenFloorGroups.map(group => `${group.category} (n=${group.count})`).join(', ')}.`
        : floorCategories.length
          ? 'Semua kategori lantai dengan data ditampilkan.'
          : 'Tidak ada kategori lantai dengan harga valid.';
      const floorLabels = floorGroups.map(group => `${group.category} lantai`);
      if (setPlotEmptyState(
        'plotTipeTarif',
        'plotTipeTarifEmpty',
        floorGroups.length ? '' : 'Tidak ada kategori lantai dengan minimal dua data harga valid.'
      )) {
        Plotly.react('plotTipeTarif', [{
          x: floorLabels,
          y: floorGroups.map(group => chartMedian(group.rows.map(r => r.harga_bulanan_norm))),
          customdata: floorGroups.map(group => group.rows.length),
          type: 'bar',
          marker: { color: '#2563eb' },
          hovertemplate: '<b>%{x}</b><br>Median tarif: Rp %{y:,.0f}/bln<br>Jumlah unit: %{customdata}<extra></extra>'
        }], baseDarkLayout({
          xaxis: { title: 'Kategori lantai', type: 'category' },
          yaxis: { title: 'Median Tarif (Rp/Bln)', tickprefix: 'Rp ', tickformat: ',.0f' }
        }), PLOTLY_CONFIG);
      }
    }

    function renderLegacyEdaCharts() {
      const rows = FILTERED_RECORDS;
      const validRows = rows
        .map(row => ({ row, price: positiveFiniteNumber(row.harga_bulanan_norm) }))
        .filter(item => item.price !== null);

      const tiers = [
        { full: 'Kamar Kosong (Tanpa Furnitur)', short: 'Kamar Kosong' },
        { full: 'Dasar (Kasur & Lemari)', short: 'Dasar (Kasur+Lemari)' },
        { full: 'Menengah (Dipan, Kasur, Lemari, Meja & Kursi)', short: 'Menengah (+Meja)' },
        { full: 'Lengkap (Dipan, Kasur, Lemari, Meja, Cermin)', short: 'Lengkap (+Cermin)' },
        { full: 'Eksekutif (Lengkap + TV & Kulkas Mini)', short: 'Eksekutif (+TV/Kulkas)' }
      ];
      const furnitureGroups = tiers.map(tier => {
        const nonAc = validRows
          .filter(item => item.row.fasilitas === tier.full && item.row.ac_non_ac === 'non-ac')
          .map(item => item.price);
        const ac = validRows
          .filter(item => item.row.fasilitas === tier.full && item.row.ac_non_ac === 'ac')
          .map(item => item.price);
        return { tier, nonAc, ac };
      }).filter(group => group.nonAc.length || group.ac.length);
      const furnitureTraces = [
        {
          y: furnitureGroups.map(group => group.tier.short),
          x: furnitureGroups.map(group => group.nonAc.length ? Math.round(median(group.nonAc)) : null),
          customdata: furnitureGroups.map(group => group.nonAc.length),
          name: 'Non-AC',
          type: 'bar',
          orientation: 'h',
          marker: { color: '#3b82f6' },
          hovertemplate: '<b>%{y}</b><br>Median tarif: Rp %{x:,.0f}/bln<br>Jumlah unit: %{customdata}<extra>%{fullData.name}</extra>'
        },
        {
          y: furnitureGroups.map(group => group.tier.short),
          x: furnitureGroups.map(group => group.ac.length ? Math.round(median(group.ac)) : null),
          customdata: furnitureGroups.map(group => group.ac.length),
          name: 'Ber-AC',
          type: 'bar',
          orientation: 'h',
          marker: { color: '#f59e0b' },
          hovertemplate: '<b>%{y}</b><br>Median tarif: Rp %{x:,.0f}/bln<br>Jumlah unit: %{customdata}<extra>%{fullData.name}</extra>'
        }
      ].filter(trace => trace.customdata.some(count => count > 0));
      if (setPlotEmptyState(
        'plotFurniturKategori',
        'plotFurniturKategoriEmpty',
        furnitureGroups.length ? '' : 'Tidak ada data harga valid untuk kategori furnitur yang dapat ditampilkan.'
      )) {
        Plotly.react('plotFurniturKategori', furnitureTraces, baseDarkLayout({
          barmode: 'group',
          margin: { t: 28, r: 20, b: 45, l: 140 },
          xaxis: { title: 'Median Tarif (Rp/Bln)', tickprefix: 'Rp ', tickformat: ',.0f', gridcolor: '#e2e8f0' }
        }), PLOTLY_CONFIG);
      }

      const waterSources = [...new Set(rows
        .map(row => String(row.sumber_air_utama ?? '').trim())
        .filter(Boolean))]
        .sort((left, right) => left.localeCompare(right, 'id'));
      const bathroomTypes = [
        { value: 'dalam', label: 'KM Dalam' },
        { value: 'luar', label: 'KM Luar' }
      ];
      const waterPrices = new Map();
      validRows.forEach(({ row, price }) => {
        const source = String(row.sumber_air_utama ?? '').trim();
        const bathroom = String(row.tipe_kamar_mandi ?? '').trim().toLowerCase();
        if (!source || !bathroomTypes.some(type => type.value === bathroom)) return;
        const key = JSON.stringify([source, bathroom]);
        if (!waterPrices.has(key)) waterPrices.set(key, []);
        waterPrices.get(key).push(price);
      });
      const waterMedians = waterSources.map(source => bathroomTypes.map(type => {
        const prices = waterPrices.get(JSON.stringify([source, type.value])) || [];
        return prices.length ? Math.round(median(prices)) : null;
      }));
      const waterCounts = waterSources.map(source => bathroomTypes.map(type =>
        (waterPrices.get(JSON.stringify([source, type.value])) || []).length
      ));
      const availableWaterMedians = waterMedians.flat().filter(Number.isFinite);
      const waterCellLabels = waterMedians.map(row => row.map(value =>
        value === null ? 'Tidak tersedia' : fmtRp(value)
      ));
      if (setPlotEmptyState(
        'plotSumberAirTarif',
        'plotSumberAirTarifEmpty',
        availableWaterMedians.length ? '' : 'Tidak ada data harga valid untuk sumber air dan tipe kamar mandi.'
      )) {
        const minWaterMedian = Math.min(...availableWaterMedians);
        const maxWaterMedian = Math.max(...availableWaterMedians);
        Plotly.react('plotSumberAirTarif', [{
          x: bathroomTypes.map(type => type.label),
          y: waterSources,
          z: waterMedians,
          text: waterCellLabels,
          customdata: waterCounts,
          type: 'heatmap',
          colorscale: [
            [0, '#eff6ff'],
            [0.25, '#dbeafe'],
            [0.5, '#bfdbfe'],
            [0.75, '#93c5fd'],
            [1, '#60a5fa']
          ],
          zauto: false,
          zmin: minWaterMedian,
          zmax: maxWaterMedian > minWaterMedian ? maxWaterMedian : minWaterMedian + 1,
          hoverongaps: true,
          texttemplate: '%{text}',
          textfont: { color: '#0f172a', size: 11 },
          hovertemplate: 'Jenis air: %{y}<br>Tipe kamar mandi: %{x}<br>Median tarif bulanan: %{text}<br>Jumlah properti (harga valid): %{customdata}<extra></extra>',
          colorbar: {
            title: 'Median (IDR)',
            tickprefix: 'Rp ',
            tickformat: ',.0f',
            thickness: 14
          }
        }], baseDarkLayout({
          margin: { t: 20, r: 95, b: 55, l: 105 },
          xaxis: { title: 'Tipe Kamar Mandi', automargin: true },
          yaxis: { title: 'Jenis Air', automargin: true, autorange: 'reversed' }
        }), PLOTLY_CONFIG);
      }

      const preferredSecurityLabels = ['Penjaga & CCTV', 'Penjaga/Satpam', 'CCTV Saja', 'CCTV', 'Tidak Ada'];
      const availableSecurityLabels = [...new Set(validRows
        .map(item => String(item.row.keamanan_kos || '').trim())
        .filter(Boolean))];
      const securityLabels = [
        ...preferredSecurityLabels.filter(label => availableSecurityLabels.includes(label)),
        ...availableSecurityLabels
          .filter(label => !preferredSecurityLabels.includes(label))
          .sort((a, b) => a.localeCompare(b, 'id'))
      ];
      const securityGroups = securityLabels.map(label => {
        const groupRows = validRows.filter(item =>
          item.row.keamanan_kos === label &&
          ['Bebas 24 Jam', 'Ada Batas Jam Malam'].includes(item.row.aturan_jam_malam_masuk)
        );
        const unrestricted = groupRows
          .filter(item => item.row.aturan_jam_malam_masuk === 'Bebas 24 Jam')
          .map(item => item.price);
        const restricted = groupRows
          .filter(item => item.row.aturan_jam_malam_masuk === 'Ada Batas Jam Malam')
          .map(item => item.price);
        return { label, unrestricted, restricted };
      }).filter(group => group.unrestricted.length || group.restricted.length);
      const securityTraces = [
        {
          x: securityGroups.map(group => group.label),
          y: securityGroups.map(group => group.unrestricted.length ? Math.round(median(group.unrestricted)) : null),
          customdata: securityGroups.map(group => group.unrestricted.length),
          name: 'Bebas 24 Jam',
          type: 'bar',
          marker: { color: '#10b981' },
          hovertemplate: '<b>%{x}</b><br>Median tarif: Rp %{y:,.0f}/bln<br>Jumlah unit: %{customdata}<extra>%{fullData.name}</extra>'
        },
        {
          x: securityGroups.map(group => group.label),
          y: securityGroups.map(group => group.restricted.length ? Math.round(median(group.restricted)) : null),
          customdata: securityGroups.map(group => group.restricted.length),
          name: 'Ada Batas Jam Malam',
          type: 'bar',
          marker: { color: '#3b82f6' },
          hovertemplate: '<b>%{x}</b><br>Median tarif: Rp %{y:,.0f}/bln<br>Jumlah unit: %{customdata}<extra>%{fullData.name}</extra>'
        }
      ].filter(trace => trace.customdata.some(count => count > 0));
      if (setPlotEmptyState(
        'plotKeamananTarif',
        'plotKeamananTarifEmpty',
        securityGroups.length ? '' : 'Tidak ada data harga valid untuk kategori keamanan dan aturan jam malam.'
      )) {
        Plotly.react('plotKeamananTarif', securityTraces, baseDarkLayout({
          barmode: 'group',
          yaxis: { title: 'Median Tarif (Rp/Bln)', tickprefix: 'Rp ', tickformat: ',.0f', gridcolor: '#e2e8f0' }
        }), PLOTLY_CONFIG);
      }

      const electricityParkGroups = [
        {
          label: 'Listrik: Termasuk Sewa',
          prices: validRows.filter(item => Number(item.row.listrik_termasuk) === 1 || normalizeLabel(item.row.skema_biaya_listrik) === 'termasuk sewa').map(item => item.price),
          color: '#10b981'
        },
        {
          label: 'Listrik: Token Mandiri',
          prices: validRows.filter(item => Number(item.row.listrik_termasuk) === 0 || normalizeLabel(item.row.skema_biaya_listrik) === 'token sendiri').map(item => item.price),
          color: '#64748b'
        },
        {
          label: 'Parkir: Mobil & Motor',
          prices: validRows.filter(item => normalizeLabel(item.row.lahan_parkir) === 'mobil & motor').map(item => item.price),
          color: '#2563eb'
        },
        {
          label: 'Parkir: Motor Saja',
          prices: validRows.filter(item => normalizeLabel(item.row.lahan_parkir) === 'motor').map(item => item.price),
          color: '#0891b2'
        },
        {
          label: 'Parkir: Tidak Ada',
          prices: validRows.filter(item => normalizeLabel(item.row.lahan_parkir) === 'tidak ada').map(item => item.price),
          color: '#94a3b8'
        }
      ].filter(group => group.prices.length > 0);
      if (setPlotEmptyState(
        'plotListrikParkirTarif',
        'plotListrikParkirTarifEmpty',
        electricityParkGroups.length ? '' : 'Tidak ada data harga valid untuk skema listrik dan lahan parkir.'
      )) {
        Plotly.react('plotListrikParkirTarif', [{
          x: electricityParkGroups.map(group => group.label),
          y: electricityParkGroups.map(group => Math.round(median(group.prices))),
          customdata: electricityParkGroups.map(group => group.prices.length),
          text: electricityParkGroups.map(group => `n=${group.prices.length}`),
          textposition: 'outside',
          type: 'bar',
          marker: { color: electricityParkGroups.map(group => group.color) },
          hovertemplate: '<b>%{x}</b><br>Median tarif: Rp %{y:,.0f}/bln<br>Jumlah unit: %{customdata}<extra></extra>'
        }], baseDarkLayout({
          margin: { t: 28, r: 20, b: 85, l: 76 },
          xaxis: { tickangle: -20 },
          yaxis: { title: 'Median Tarif (Rp/Bln)', tickprefix: 'Rp ', tickformat: ',.0f', gridcolor: '#e2e8f0' }
        }), PLOTLY_CONFIG);
      }
    }

    function renderEdaEmptyChart(plotId, message) {
      Plotly.react(plotId, [], baseDarkLayout({
        xaxis: { visible: false },
        yaxis: { visible: false },
        showlegend: false,
        annotations: [{
          text: message,
          x: 0.5,
          y: 0.5,
          xref: 'paper',
          yref: 'paper',
          showarrow: false,
          font: { color: '#64748b' }
        }]
      }), PLOTLY_CONFIG);
    }

    function rankValues(values) {
      const sorted = values
        .map((value, index) => ({ value, index }))
        .sort((left, right) => left.value - right.value);
      const ranks = Array(values.length);
      let start = 0;
      while (start < sorted.length) {
        let end = start + 1;
        while (end < sorted.length && sorted[end].value === sorted[start].value) end++;
        const averageRank = (start + 1 + end) / 2;
        for (let index = start; index < end; index++) {
          ranks[sorted[index].index] = averageRank;
        }
        start = end;
      }
      return ranks;
    }

    function buildLinearTrendTrace(xValues, yValues, options = {}) {
      const pairs = xValues
        .map((x, index) => ({ x: finiteNumber(x), y: finiteNumber(yValues[index]) }))
        .filter(pair => pair.x !== null && pair.y !== null);
      if (pairs.length < 2) return null;
      const xMean = mean(pairs.map(pair => pair.x));
      const yMean = mean(pairs.map(pair => pair.y));
      let covariance = 0;
      let variance = 0;
      pairs.forEach(pair => {
        covariance += (pair.x - xMean) * (pair.y - yMean);
        variance += (pair.x - xMean) ** 2;
      });
      if (variance <= 0) return null;
      const slope = covariance / variance;
      const intercept = yMean - slope * xMean;
      const minX = Math.min(...pairs.map(pair => pair.x));
      const maxX = Math.max(...pairs.map(pair => pair.x));
      const correlation = pearsonCorrValues(
        pairs.map(pair => pair.x),
        pairs.map(pair => pair.y)
      );
      const {
        namePrefix = 'Tren linear',
        color = '#ef4444',
        xLabel = 'X',
        xUnit = ''
      } = options;
      const unitSuffix = xUnit ? ` ${xUnit}` : '';
      return {
        x: [minX, maxX],
        y: [slope * minX + intercept, slope * maxX + intercept],
        type: 'scatter',
        mode: 'lines',
        name: `${namePrefix} (r = ${correlation === null ? 'n/a' : correlation.toFixed(2)})`,
        line: { color, width: 2, dash: 'dash' },
        hovertemplate: `${namePrefix}<br>${xLabel}: %{x:.1f}${unitSuffix}<br>Tarif estimasi: Rp %{y:,.0f}/bulan<extra></extra>`
      };
    }

    function buildFilteredSurveyEda(rows) {
      const validRows = rows
        .map(row => ({ row, price: positiveFiniteNumber(row.harga_bulanan_norm) }))
        .filter(item => item.price !== null);
      const validPrices = validRows.map(item => item.price);
      const finiteNumber = value => {
        if (value === null || value === undefined || (typeof value !== 'number' && typeof value !== 'string')) return null;
        if (typeof value === 'string' && !value.trim()) return null;
        const number = Number(value);
        return Number.isFinite(number) ? number : null;
      };
      const histogram = values => {
        if (!values.length) return { counts: [], edges: [], median: null };
        const bins = 12;
        let min = Math.min(...values);
        let max = Math.max(...values);
        if (min === max) {
          const padding = Math.max(Math.abs(min) * 0.05, 0.5);
          min -= padding;
          max += padding;
        }
        const width = (max - min) / bins;
        const counts = Array(bins).fill(0);
        values.forEach(value => {
          const index = Math.min(bins - 1, Math.floor((value - min) / width));
          counts[index]++;
        });
        return {
          counts,
          edges: Array.from({ length: bins + 1 }, (_, index) => min + width * index),
          median: median(values)
        };
      };
      const medianRows = column => {
        const groups = new Map();
        validRows.forEach(({ row, price }) => {
          const label = String(row[column] ?? '').trim();
          if (!label) return;
          if (!groups.has(label)) groups.set(label, []);
          groups.get(label).push(price);
        });
        return [...groups.entries()]
          .map(([label, prices]) => ({ label, median: median(prices), count: prices.length }))
          .sort((left, right) => left.median - right.median);
      };
      const statsFor = predicate => {
        const prices = validRows
          .filter(({ row }) => predicate(row))
          .map(item => item.price);
        return {
          median: prices.length ? median(prices) : null,
          count: prices.length
        };
      };
      const hasAc = row => Number(row.ac) === 1 || Number(row.is_ac) === 1 || normalizeLabel(row.ac_non_ac) === 'ac';
      const noAc = row => Number(row.ac) === 0 || Number(row.is_ac) === 0 || normalizeLabel(row.ac_non_ac) === 'non-ac';
      const wifiAvailable = row =>
        normalizeLabel(row.wifi_non_wifi) === 'wifi' ||
        Number(row.is_wifi) === 1 ||
        /^(ada|tersedia)/.test(normalizeLabel(row.wifi));
      const wifiUnavailable = row =>
        normalizeLabel(row.wifi_non_wifi) === 'non-wifi' ||
        Number(row.is_wifi) === 0 ||
        (row.wifi !== null && row.wifi !== undefined && String(row.wifi).trim() !== '' && !wifiAvailable(row));
      const bathroomInside = row => normalizeLabel(row.tipe_kamar_mandi).includes('dalam');
      const bathroomOutside = row => {
        const label = normalizeLabel(row.tipe_kamar_mandi);
        return Boolean(label) && !label.includes('dalam');
      };
      const facilityGroups = {
        'AC': {
          'Ada AC': statsFor(hasAc),
          'Tidak ada AC': statsFor(noAc)
        },
        'Wi-Fi': {
          'Ada Wi-Fi': statsFor(wifiAvailable),
          'Tanpa Wi-Fi': statsFor(wifiUnavailable)
        },
        'Kamar mandi': {
          'KM dalam': statsFor(bathroomInside),
          'KM luar/lainnya': statsFor(bathroomOutside)
        }
      };
      const distanceSpecs = [
        { column: 'jarak_kampus_sekolah_tempatkerja_m', fallbackKm: 'jarak_ke_kampus_kantor_sekolah_terdekat_km' },
        { column: 'jarak_pasar_minimarket_m', fallbackKm: 'jarak_ke_pasar_km' },
        { column: 'jarak_fasilitas_kesehatan_m', fallbackKm: 'jarak_krusial_km' },
        { column: 'jarak_tempat_ibadah_m', fallbackM: 'jarak_ibadah_m' },
        { column: 'jarak_laundry_m' },
        { column: 'jarak_pusat_kota_m' },
        { column: 'jarak_jalan_raya_m', fallbackM: 'jarak_ke_jalan_raya_m' }
      ];
      const distanceCorr = distanceSpecs.map(spec => {
        const pairs = rows
          .map(row => {
            let distance = finiteNumber(row[spec.column]);
            if (distance === null && spec.fallbackM) distance = finiteNumber(row[spec.fallbackM]);
            if (distance === null && spec.fallbackKm) {
              const km = finiteNumber(row[spec.fallbackKm]);
              distance = km === null ? null : km * 1000;
            }
            return {
              distance,
              price: finiteNumber(row.harga_bulanan_norm)
            };
          })
          .filter(pair => pair.distance !== null && pair.price !== null);
        const correlation = pairs.length < 2
          ? null
          : pearsonCorrValues(
            rankValues(pairs.map(pair => pair.distance)),
            rankValues(pairs.map(pair => pair.price))
          );
        const label = spec.column
          .replace(/^jarak_/, '')
          .replace(/_m$/, '')
          .replace(/_/g, ' ')
          .replace(/\b[a-z]/g, character => character.toUpperCase());
        return { label, correlation };
      }).sort((left, right) => {
        if (left.correlation === null) return right.correlation === null ? 0 : 1;
        if (right.correlation === null) return -1;
        return left.correlation - right.correlation;
      });
      return {
        price_histogram: histogram(validPrices),
        kategori_penghuni: medianRows('kategori_penghuni'),
        area_scatter: rows
          .map(row => ({
            area: positiveFiniteNumber(row.luas_kamar_m2),
            price: positiveFiniteNumber(row.harga_bulanan_norm)
          }))
          .filter(item => item.area !== null && item.price !== null),
        facility_groups: facilityGroups,
        distance_corr: distanceCorr
      };
    }

    function renderTab3() {
      const isPublic = publicDashboard();
      if (isPublic) renderPublicEdaDetails();
      else renderLegacyEdaCharts();
      const rows = FILTERED_RECORDS;
      const surveyPayload = APP_PAYLOAD.survey_eda || {};

      const quality = surveyPayload.quality;
      const qualityMetrics = quality ? [
        { label: 'Raw Survei', value: quality.raw_rows, color: '#64748b' },
        { label: 'Staging', value: quality.staging_rows, color: '#94a3b8' },
        { label: 'Accepted', value: Number(quality.accepted_rows), color: '#10b981' },
        { label: 'Model Ready', value: Number(quality.model_ready), color: '#2563eb' },
        { label: 'Outlier IQR', value: Number(quality.outliers), color: '#f59e0b' },
        { label: 'Duplikat Logis', value: Number(quality.logical_duplicates), color: '#ef4444' }
      ].filter(item => Number.isFinite(item.value)) : [];
      if (setPlotEmptyState(
        'plotQualityOverview',
        'plotQualityOverviewEmpty',
        qualityMetrics.length ? '' : 'Ringkasan audit kualitas ETL tersedia setelah terhubung ke API backend.'
      )) {
        Plotly.react('plotQualityOverview', [{
          x: qualityMetrics.map(item => item.label),
          y: qualityMetrics.map(item => item.value),
          text: qualityMetrics.map(item => String(item.value)),
          textposition: 'outside',
          type: 'bar',
          marker: { color: qualityMetrics.map(item => item.color) },
          hovertemplate: '<b>%{x}</b><br>Jumlah baris: %{y:,}<extra></extra>'
        }], baseDarkLayout({
          margin: { t: 28, r: 20, b: 60, l: 60 },
          yaxis: { title: 'Jumlah Baris', rangemode: 'tozero' }
        }), PLOTLY_CONFIG);
      }

      const usePublicAggregateEda = isPublic;

      if (!rows.length && !usePublicAggregateEda) {
        const message = 'Tidak ada data yang memenuhi filter global saat ini.';
        ['plotPriceDistribution', 'plotCategoryPrice', 'plotFurnitur'].forEach(id => {
          renderEdaEmptyChart(id, message);
        });
        ['plotFacilityPriceComparison', 'plotPriceOutlierBox', 'plotFasilitasTarif'].forEach(id => {
          setPlotEmptyState(id, `${id}Empty`, message);
        });
        return;
      }
      const survey = rows.length ? buildFilteredSurveyEda(rows) : {
        price_histogram: surveyPayload.price_histogram || { counts: [], edges: [], median: 0 },
        kategori_penghuni: surveyPayload.kategori_penghuni || [],
        area_scatter: (surveyPayload.area_price_bins || []).map(b => ({
          area: Number(b.area_mean_m2),
          price: Number(b.price_mean_rp),
          label: b.bin_label,
          n: b.n
        })),
        facility_groups: surveyPayload.facility_groups || {
          AC: { 'Ada AC': { median: null, count: 0 }, 'Tidak ada AC': { median: null, count: 0 } },
          'Wi-Fi': { 'Ada Wi-Fi': { median: null, count: 0 }, 'Tanpa Wi-Fi': { median: null, count: 0 } },
          'Kamar mandi': { 'KM dalam': { median: null, count: 0 }, 'KM luar/lainnya': { median: null, count: 0 } }
        }
      };

      const priceHist = survey.price_histogram;
      if (priceHist.counts.length) {
        const priceLabels = priceHist.edges.slice(0, -1).map((edge, i) =>
          `Rp${Math.round(edge / 1000)}-${Math.round(priceHist.edges[i + 1] / 1000)} rb`
        );
        const priceCenters = priceHist.edges.slice(0, -1).map((edge, i) =>
          (edge + priceHist.edges[i + 1]) / 2
        );
        Plotly.react('plotPriceDistribution', [{
          x: priceCenters,
          y: priceHist.counts,
          customdata: priceLabels,
          width: priceHist.edges.slice(0, -1).map((edge, i) => priceHist.edges[i + 1] - edge),
          type: 'bar',
          marker: { color: '#3b82f6' },
          hovertemplate: '<b>%{customdata}</b><br>Jumlah unit: %{y}<extra></extra>'
        }], baseDarkLayout({
          margin: { t: 24, r: 20, b: 62, l: 55 },
          xaxis: {
            title: 'Tarif setara bulanan (Rp)',
            tickprefix: 'Rp ',
            tickformat: '~s',
            automargin: true
          },
          yaxis: { title: 'Jumlah unit kos' },
          shapes: [{
            type: 'line', x0: priceHist.median, x1: priceHist.median, y0: 0, y1: 1,
            yref: 'paper', line: { color: '#f59e0b', dash: 'dash', width: 2 }
          }],
          annotations: [{
            x: priceHist.median, y: 1, yref: 'paper', text: `Median Rp${Math.round(priceHist.median / 1000)} rb`,
            showarrow: false, yshift: 10, font: { color: '#f59e0b' }
          }]
        }), PLOTLY_CONFIG);
      } else {
        renderEdaEmptyChart('plotPriceDistribution', isPublic ? PUBLIC_GROUP_NOTICE : 'Tidak ada tarif valid pada filter saat ini.');
      }

      const validPricesForBox = rows
        .map(r => positiveFiniteNumber(r.harga_bulanan_norm))
        .filter(price => price !== null);
      const aggOutlier = usePublicAggregateEda && surveyPayload.outlier &&
        Number.isFinite(Number(surveyPayload.outlier.median_rp))
        ? surveyPayload.outlier
        : null;
      if (setPlotEmptyState(
        'plotPriceOutlierBox',
        'plotPriceOutlierBoxEmpty',
        (validPricesForBox.length || aggOutlier) ? '' : isPublic ? PUBLIC_GROUP_NOTICE : 'Tidak ada tarif valid untuk menampilkan boxplot outlier.'
      )) {
        const boxTrace = aggOutlier ? {
          q1: [Number(aggOutlier.q1_rp)],
          median: [Number(aggOutlier.median_rp)],
          q3: [Number(aggOutlier.q3_rp)],
          lowerfence: [Number(aggOutlier.lower_fence_rp)],
          upperfence: [Number(aggOutlier.upper_fence_rp)],
          x: ['Agregat Survei'],
          type: 'box',
          name: `Ringkasan IQR Survei (n=${aggOutlier.n_total})`,
          marker: { color: '#f59e0b' },
          line: { color: '#2563eb' }
        } : {
          y: validPricesForBox,
          type: 'box',
          name: `Tarif Bulanan (n=${validPricesForBox.length})`,
          boxpoints: 'outliers',
          marker: { color: '#f59e0b', outliercolor: '#ef4444', size: 6 },
          line: { color: '#2563eb' },
          hovertemplate: 'Tarif: Rp %{y:,.0f}/bln<extra></extra>'
        };
        Plotly.react('plotPriceOutlierBox', [boxTrace], baseDarkLayout({
          margin: { t: 20, r: 20, b: 50, l: 80 },
          yaxis: { title: 'Tarif Bulanan (Rp)', tickprefix: 'Rp ', tickformat: ',.0f' }
        }), PLOTLY_CONFIG);
      }

      const categoryTraces = survey.kategori_penghuni.map((item, index) => ({
        x: [item.label],
        y: [Math.round(item.median)],
        type: 'bar',
        name: item.label,
        text: [`n=${item.count}`],
        textposition: 'outside',
        marker: { color: ['#2563eb', '#14b8a6', '#f59e0b'][index % 3] },
        customdata: [item.count],
        hovertemplate: '<b>%{x}</b><br>Median tarif: Rp %{y:,.0f}<br>Jumlah unit: %{customdata}<extra></extra>'
      }));
      if (categoryTraces.length) {
        Plotly.react('plotCategoryPrice', categoryTraces, baseDarkLayout({
          margin: { t: 28, r: 20, b: 65, l: 60 },
          xaxis: { title: 'Kategori penghuni' },
          yaxis: { title: 'Median tarif (Rp)', tickprefix: 'Rp ', tickformat: ',.0f' },
          showlegend: false
        }), PLOTLY_CONFIG);
      } else {
        renderEdaEmptyChart('plotCategoryPrice', isPublic ? PUBLIC_GROUP_NOTICE : 'Tidak ada kategori penghuni dengan tarif valid pada filter ini.');
      }

      const areaScatter = survey.area_scatter;
      const areaPriceTraces = [];
      const areaTrendTrace = buildLinearTrendTrace(
        areaScatter.map(item => item.area),
        areaScatter.map(item => item.price),
        { namePrefix: 'Tren linear', color: '#ef4444', xLabel: 'Luas', xUnit: 'm²' }
      );
      if (areaTrendTrace) areaPriceTraces.push(areaTrendTrace);
      areaPriceTraces.push({
        x: areaScatter.map(item => item.area),
        y: areaScatter.map(item => item.price),
        text: usePublicAggregateEda ? areaScatter.map(item => item.label || '') : undefined,
        type: 'scatter',
        mode: 'markers',
        name: usePublicAggregateEda
          ? `Kelompok luas (${areaScatter.length} kelompok agregat)`
          : `Unit kos (n = ${areaScatter.length})`,
        marker: { color: '#f59e0b', size: usePublicAggregateEda ? 9 : 7, opacity: 0.75 },
        hovertemplate: usePublicAggregateEda
          ? '<b>%{text}</b><br>Rata-rata luas: %{x:.1f} m²<br>Rata-rata tarif: Rp %{y:,.0f}/bulan<extra></extra>'
          : 'Luas: %{x:.1f} m²<br>Tarif: Rp %{y:,.0f}/bulan<extra></extra>'
      });
      if (isPublic && !areaScatter.length) renderEdaEmptyChart('plotFurnitur', PUBLIC_GROUP_NOTICE);
      else Plotly.react('plotFurnitur', areaPriceTraces, baseDarkLayout({
        xaxis: { title: 'Luas kamar (m²)' },
        yaxis: { title: 'Tarif bulanan (Rp)', tickprefix: 'Rp ', tickformat: ',.0f' },
        hovermode: 'closest'
      }), PLOTLY_CONFIG);

      const facilityPairs = [
        { category: 'AC', yesKey: 'Ada AC', noKey: 'Tidak ada AC', group: survey.facility_groups['AC'] },
        { category: 'Wi-Fi', yesKey: 'Ada Wi-Fi', noKey: 'Tanpa Wi-Fi', group: survey.facility_groups['Wi-Fi'] },
        { category: 'Kamar mandi', yesKey: 'KM dalam', noKey: 'KM luar/lainnya', group: survey.facility_groups['Kamar mandi'] }
      ];
      const yesStats = facilityPairs.map(pair => pair.group[pair.yesKey]);
      const noStats = facilityPairs.map(pair => pair.group[pair.noKey]);
      const hasFacilityComparison = yesStats.some(s => s.median !== null) || noStats.some(s => s.median !== null);
      if (setPlotEmptyState(
        'plotFacilityPriceComparison',
        'plotFacilityPriceComparisonEmpty',
        hasFacilityComparison ? '' : isPublic ? PUBLIC_GROUP_NOTICE : 'Tidak ada perbandingan tarif fasilitas yang valid pada filter ini.'
      )) {
        Plotly.react('plotFacilityPriceComparison', [
          {
            x: facilityPairs.map(pair => pair.category),
            y: yesStats.map(s => s.median !== null ? Math.round(s.median) : null),
            customdata: yesStats.map(s => s.count),
            text: yesStats.map(s => s.count ? `n=${s.count}` : ''),
            textposition: 'outside',
            name: 'Tersedia / Dalam',
            type: 'bar',
            marker: { color: '#10b981' },
            hovertemplate: '<b>%{x} (Tersedia / Dalam)</b><br>Median tarif: Rp %{y:,.0f}/bulan<br>Jumlah unit: %{customdata}<extra></extra>'
          },
          {
            x: facilityPairs.map(pair => pair.category),
            y: noStats.map(s => s.median !== null ? Math.round(s.median) : null),
            customdata: noStats.map(s => s.count),
            text: noStats.map(s => s.count ? `n=${s.count}` : ''),
            textposition: 'outside',
            name: 'Tidak ada / Luar',
            type: 'bar',
            marker: { color: '#64748b' },
            hovertemplate: '<b>%{x} (Tidak ada / Luar)</b><br>Median tarif: Rp %{y:,.0f}/bulan<br>Jumlah unit: %{customdata}<extra></extra>'
          }
        ], baseDarkLayout({
          barmode: 'group',
          margin: { t: 28, r: 20, b: 60, l: 76 },
          yaxis: { title: 'Median tarif (Rp/bulan)', tickprefix: 'Rp ', tickformat: ',.0f' }
        }), PLOTLY_CONFIG);
      }

      if (isPublic) return;
      const scoreRows = rows
        .map(r => ({
          score: finiteNumber(r.skor_kelengkapan_fasilitas),
          price: positiveFiniteNumber(r.harga_bulanan_norm)
        }))
        .filter(item => item.score !== null && item.price !== null);
      if (setPlotEmptyState(
        'plotFasilitasTarif',
        'plotFasilitasTarifEmpty',
        scoreRows.length ? '' : 'Tidak ada data skor kelengkapan fasilitas dan tarif valid untuk filter ini.'
      )) {
        const scoreTraces = [];
        const scoreTrend = buildLinearTrendTrace(
          scoreRows.map(item => item.score),
          scoreRows.map(item => item.price),
          { namePrefix: 'Tren linear', color: '#ef4444', xLabel: 'Skor' }
        );
        if (scoreTrend) scoreTraces.push(scoreTrend);
        scoreTraces.push({
          x: scoreRows.map(item => item.score),
          y: scoreRows.map(item => item.price),
          type: 'scatter',
          mode: 'markers',
          name: `Unit kos (n = ${scoreRows.length})`,
          marker: { color: '#10b981', size: 8, opacity: 0.7 },
          hovertemplate: 'Skor fasilitas: %{x:.1f}<br>Tarif: Rp %{y:,.0f}/bulan<extra></extra>'
        });
        Plotly.react('plotFasilitasTarif', scoreTraces, baseDarkLayout({
          xaxis: { title: 'Skor kelengkapan fasilitas' },
          yaxis: { title: 'Tarif bulanan (Rp)', tickprefix: 'Rp ', tickformat: ',.0f' },
          hovermode: 'closest'
        }), PLOTLY_CONFIG);
      }

    }

    /* ================= CHOROPLETH KECAMATAN (TAB 4) ================= */
    const MAP_BOUNDARIES_URL = '/frontend/data/toba-kecamatan.geojson';
    const MAP_COLORS = ['#dbeafe', '#93c5fd', '#3b82f6', '#1e3a8a'];
    const MAP_NO_DATA_COLOR = '#cbd5e1';
    const MAP_METRICS = {
      harga: {
        label: 'Median tarif bulanan',
        field: 'harga_bulanan_norm',
        values: positiveFiniteNumber,
        aggregate: chartMedian,
        format: fmtRp
      },
      skor: {
        label: 'Rata-rata skor fasilitas',
        field: 'skor_kelengkapan_fasilitas',
        values: finiteNumber,
        aggregate: chartMean,
        format: value => value.toFixed(1)
      },
      aks: {
        label: 'Rata-rata indeks aksesibilitas',
        field: 'indeks_aksesibilitas_lokasi',
        values: finiteNumber,
        aggregate: chartMean,
        format: value => value.toFixed(1)
      },
      jarak: {
        label: 'Rata-rata jarak ke kampus/kantor',
        field: 'jarak_ke_kampus_kantor_sekolah_terdekat_km',
        values: finiteNumber,
        aggregate: chartMean,
        format: value => value.toFixed(2) + ' km'
      }
    };

    let mapBoundariesRequest = null;
    let mapDistrictLayer = null;
    let mapFittedDistrict = null;
    let mapRenderId = 0;

    function loadMapBoundaries() {
      if (!mapBoundariesRequest) {
        mapBoundariesRequest = fetch(MAP_BOUNDARIES_URL).then(response => {
          if (!response.ok) throw new Error('Batas kecamatan tidak dapat dimuat.');
          return response.json();
        }).then(boundaries => {
          if (boundaries.type !== 'FeatureCollection' || !boundaries.features?.length) {
            throw new Error('Geometri batas kecamatan tidak valid.');
          }
          return boundaries;
        }).catch(error => {
          mapBoundariesRequest = null;
          throw error;
        });
      }
      return mapBoundariesRequest;
    }

    function summarizeMapDistricts(rows, metric) {
      const grouped = new Map();
      for (const row of rows) {
        const key = normalizeLabel(row.kecamatan);
        if (!grouped.has(key)) grouped.set(key, []);
        grouped.get(key).push(row);
      }
      return new Map([...grouped].map(([key, districtRows]) => {
        const values = districtRows.map(row => metric.values(row[metric.field]))
          .filter(value => value !== null);
        return [key, { count: districtRows.length, value: metric.aggregate(values) }];
      }));
    }

    function mapQuantileCuts(summaries) {
      const values = [...summaries.values()].map(summary => summary.value)
        .filter(value => value !== null).sort((a, b) => a - b);
      if (values.length < 2 || values[0] === values[values.length - 1]) return [];
      const cuts = [0.25, 0.5, 0.75].map(fraction => {
        const index = (values.length - 1) * fraction;
        const lower = Math.floor(index);
        const upper = Math.ceil(index);
        return values[lower] + (values[upper] - values[lower]) * (index - lower);
      });
      return [...new Set(cuts)].filter(cut => cut > values[0]);
    }

    function renderMapLegend(metric, cuts, hasValues) {
      const legend = document.getElementById('mapLegend');
      legend.replaceChildren();
      if (hasValues) {
        const title = document.createElement('span');
        title.className = 'map-legend-title';
        title.textContent = metric.label;
        legend.append(title);
        const labels = cuts.length
          ? [
            '< ' + metric.format(cuts[0]),
            ...cuts.slice(1).map((cut, index) => metric.format(cuts[index]) + ' – < ' + metric.format(cut)),
            '≥ ' + metric.format(cuts[cuts.length - 1])
          ]
          : ['Nilai teramati'];
        labels.forEach((label, index) => appendMapLegendItem(legend, MAP_COLORS[index], label));
      }
      appendMapLegendItem(legend, MAP_NO_DATA_COLOR, publicDashboard() ? 'Agregat tidak dipublikasikan' : 'Tidak ada data');
    }

    function appendMapLegendItem(legend, color, label) {
      const item = document.createElement('span');
      item.className = 'map-legend-item';
      const swatch = document.createElement('i');
      swatch.style.backgroundColor = color;
      item.append(swatch, label);
      legend.append(item);
    }

    async function initOrUpdateMap() {
      const container = document.getElementById('mapSpasial');
      const status = document.getElementById('mapStatus');
      const tab = document.getElementById('tab4');
      if (!container || !status || tab?.classList.contains('hidden')) return;
      const renderId = ++mapRenderId;
      if (typeof L === 'undefined') {
        status.textContent = 'Peta tidak dapat dimuat. Ringkasan kecamatan tersedia di tab Ringkasan.';
        return;
      }

      try {
        const boundaries = await loadMapBoundaries();
        if (renderId !== mapRenderId || tab?.classList.contains('hidden')) return;
        const isPublic = publicDashboard();
        const metricControl = document.getElementById('mapMetric');
        if (isPublic) metricControl.value = 'harga';
        metricControl.disabled = isPublic;
        const metric = MAP_METRICS[metricControl.value] || MAP_METRICS.harga;
        const allRows = CURRENT_DATA_SOURCE === 'api' ? ALL_RECORDS : [];
        const filteredRows = CURRENT_DATA_SOURCE === 'api' ? FILTERED_RECORDS : [];
        const summaries = isPublic
          ? new Map(publishedDistricts().map(row => [normalizeLabel(row.label), { count: row.count, value: row.median }]))
          : summarizeMapDistricts(filteredRows, metric);
        const cuts = mapQuantileCuts(isPublic ? summaries : summarizeMapDistricts(allRows, metric));
        const selectedDistrict = normalizeLabel(document.getElementById('filterKecamatan').value);
        let selectedBounds = null;

        container.classList.remove('hidden');
        if (!LEAFLET_MAP) {
          LEAFLET_MAP = L.map(container);
          L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '&copy; OpenStreetMap contributors'
          }).addTo(LEAFLET_MAP);
        }
        LEAFLET_MAP.invalidateSize();
        if (mapDistrictLayer) mapDistrictLayer.remove();

        mapDistrictLayer = L.geoJSON(boundaries, {
          style(feature) {
            const key = normalizeLabel(feature.properties.WADMKC);
            const value = summaries.get(key)?.value ?? null;
            const colorIndex = cuts.filter(cut => value >= cut).length;
            return {
              color: key === selectedDistrict ? '#0f172a' : '#475569',
              weight: key === selectedDistrict ? 2 : 1,
              fillColor: value === null ? MAP_NO_DATA_COLOR : MAP_COLORS[colorIndex],
              fillOpacity: value === null ? 0.35 : 0.78
            };
          },
          onEachFeature(feature, layer) {
            const name = feature.properties.WADMKC;
            const key = normalizeLabel(name);
            const summary = summaries.get(key) || { count: 0, value: null };
            if (key === selectedDistrict) selectedBounds = layer.getBounds();

            const caption = document.createElement('span');
            caption.textContent = name;
            layer.bindTooltip(caption);
            const detail = document.createElement('div');
            const title = document.createElement('strong');
            title.textContent = name;
            const valueText = summary.value === null
              ? (isPublic ? 'Agregat tidak dipublikasikan' : 'Agregat tidak tersedia')
              : metric.format(summary.value);
            detail.append(title, document.createElement('br'), metric.label + ': ' + valueText);
            if (!isPublic || summary.value !== null) {
              detail.append(document.createElement('br'), summary.count + ' observasi survei');
            }
            if (isPublic && summary.value !== null) {
              const focusButton = document.createElement('button');
              focusButton.type = 'button';
              focusButton.textContent = 'Sorot ' + name;
              focusButton.className = 'text-blue-700 underline';
              focusButton.addEventListener('click', () => {
                const filter = document.getElementById('filterKecamatan');
                const option = Array.from(filter.options).find(item => normalizeLabel(item.value) === key);
                if (!option) return;
                filter.value = option.value;
                applyGlobalFilter('filterKecamatan');
              });
              detail.append(document.createElement('br'), focusButton);
            }
            layer.bindPopup(detail);
          }
        }).addTo(LEAFLET_MAP);

        if (mapFittedDistrict !== selectedDistrict) {
          LEAFLET_MAP.fitBounds(selectedBounds || mapDistrictLayer.getBounds(), { padding: [20, 20] });
          mapFittedDistrict = selectedDistrict;
        }

        renderMapLegend(metric, cuts, [...summaries.values()].some(summary => summary.value !== null));
        status.textContent = isPublic
          ? summaries.size + ' kecamatan memiliki median terpublikasi. Warna abu-abu menandai agregat yang tidak tersedia.'
          : CURRENT_DATA_SOURCE === 'api'
          ? filteredRows.length + ' observasi setelah filter.'
          : 'Data survei belum tersedia. Peta hanya menampilkan batas kecamatan.';
      } catch (error) {
        if (renderId !== mapRenderId) return;
        status.textContent = 'Peta tidak dapat dimuat. Ringkasan kecamatan tersedia di tab Ringkasan.';
        console.warn('Gagal menampilkan batas kecamatan BIG.', error);
      }
    }

    function pearsonCorrValues(x, y) {
      const pairs = x
        .map((value, index) => ({ x: finiteNumber(value), y: finiteNumber(y[index]) }))
        .filter(pair => pair.x !== null && pair.y !== null);
      if (pairs.length < 2) return null;

      const xScale = Math.max(...pairs.map(pair => Math.abs(pair.x)));
      const yScale = Math.max(...pairs.map(pair => Math.abs(pair.y)));
      if (!xScale || !yScale) return null;
      const xValues = pairs.map(pair => pair.x / xScale);
      const yValues = pairs.map(pair => pair.y / yScale);
      const mx = mean(xValues), my = mean(yValues);
      let numerator = 0, dx = 0, dy = 0;
      for (let i = 0; i < pairs.length; i++) {
        const xDiff = xValues[i] - mx;
        const yDiff = yValues[i] - my;
        numerator += xDiff * yDiff;
        dx += xDiff * xDiff;
        dy += yDiff * yDiff;
      }
      if (!dx || !dy) return null;
      const correlation = numerator / Math.sqrt(dx * dy);
      return Number.isFinite(correlation) ? +correlation.toFixed(2) : null;
    }

    function pearsonCorr(rows, xKey, yKey) {
      return pearsonCorrValues(
        rows.map(row => row[xKey]),
        rows.map(row => row[yKey])
      );
    }

    const ISSUE30_DISTANCE_SPECS = [
      { key: 'klasifikasi_jarak_jalan_raya', label: 'Jalan raya utama', color: '#2563eb' },
      { key: 'klasifikasi_jarak_tempat_ibadah', label: 'Tempat ibadah', color: '#0f766e' },
      { key: 'klasifikasi_jarak_kampus_sekolah_tempatkerja', label: 'Kampus / sekolah / tempat kerja', color: '#f59e0b' },
      { key: 'klasifikasi_jarak_laundry', label: 'Laundry', color: '#8b5cf6' },
      { key: 'klasifikasi_jarak_pusat_kota', label: 'Pusat kota', color: '#ef4444' },
      { key: 'klasifikasi_jarak_pasar_minimarket', label: 'Pasar / minimarket', color: '#0891b2' },
      { key: 'klasifikasi_jarak_fasilitas_kesehatan', label: 'Fasilitas kesehatan', color: '#64748b' }
    ];
    const ISSUE30_DISTANCE_TIERS = [
      { key: 'Sangat Dekat (<= 500 m)', label: 'Sangat dekat' },
      { key: 'Dekat (501 - 1000 m)', label: 'Dekat' },
      { key: 'Sedang (1001 - 3000 m)', label: 'Sedang' },
      { key: 'Jauh (> 3000 m)', label: 'Jauh' }
    ];

    function renderIssue30DistanceCharts(report) {
      if (!report || !Array.isArray(report.spearman_correlations) || !report.tier_statistics) {
        throw new Error('Struktur ringkasan analisis jarak tidak valid.');
      }

      const correlations = report.spearman_correlations.filter(row =>
        row && row.spearman_rho !== null && row.spearman_rho !== undefined &&
        Number.isFinite(Number(row.spearman_rho))
      );
      if (setPlotEmptyState(
        'plotIssue30Spearman',
        'plotIssue30SpearmanEmpty',
        correlations.length ? '' : 'Tidak tersedia data valid untuk korelasi Spearman.'
      )) {
        const rho = correlations.map(row => Number(row.spearman_rho));
        Plotly.react('plotIssue30Spearman', [{
          x: rho,
          y: correlations.map(row => row.label),
          type: 'bar',
          orientation: 'h',
          marker: { color: rho.map(value => value < 0 ? '#ef4444' : '#2563eb') },
          text: rho.map(value => `${value > 0 ? '+' : ''}${value.toFixed(4)}`),
          textposition: 'outside',
          customdata: correlations.map(row => [
            row.n,
            row.p_value,
            row.distance_median_m
          ]),
          hovertemplate: '<b>%{y}</b><br>Spearman ρ: %{x:.4f}<br>Jumlah unit: %{customdata[0]}<br>p-value: %{customdata[1]:.4g}<br>Median jarak: %{customdata[2]:,.0f} m<extra></extra>'
        }], baseDarkLayout({
          margin: { t: 20, r: 35, b: 55, l: 190 },
          xaxis: {
            title: 'Korelasi Spearman terhadap tarif bulanan',
            zeroline: true,
            zerolinecolor: '#64748b'
          },
          yaxis: { automargin: true }
        }), PLOTLY_CONFIG);
      }

      const tierTraces = ISSUE30_DISTANCE_SPECS.map(spec => {
        const rows = Array.isArray(report.tier_statistics[spec.key])
          ? report.tier_statistics[spec.key]
          : [];
        const populated = ISSUE30_DISTANCE_TIERS.map(tier =>
          rows.find(row => row.classification === tier.key)
        ).filter(row =>
          row && Number(row.n) >= (publicDashboard() ? 10 : 1) &&
          row.median !== null && row.median !== undefined &&
          row.q1 !== null && row.q1 !== undefined &&
          row.q3 !== null && row.q3 !== undefined &&
          Number.isFinite(Number(row.median)) &&
          Number.isFinite(Number(row.q1)) &&
          Number.isFinite(Number(row.q3))
        );
        if (!populated.length) return null;
        const medians = populated.map(row => Number(row.median) / 1000);
        return {
          name: spec.label,
          type: 'bar',
          x: populated.map(row =>
            ISSUE30_DISTANCE_TIERS.find(tier => tier.key === row.classification).label
          ),
          y: medians,
          marker: { color: spec.color },
          error_y: {
            type: 'data',
            symmetric: false,
            array: populated.map((row, index) => Math.max(0, Number(row.q3) / 1000 - medians[index])),
            arrayminus: populated.map((row, index) => Math.max(0, medians[index] - Number(row.q1) / 1000)),
            visible: true
          },
          customdata: populated.map(row => [
            Number(row.median),
            Number(row.q1),
            Number(row.q3),
            Number(row.n)
          ]),
          hovertemplate: '<b>%{fullData.name}</b><br>%{x}<br>Median: Rp %{customdata[0]:,.0f}/bulan<br>Rentang kuartil: Rp %{customdata[1]:,.0f}–%{customdata[2]:,.0f}<br>Jumlah unit: %{customdata[3]}<extra></extra>'
        };
      }).filter(Boolean);

      if (publicDashboard()) renderPublicDistanceCoverage(report);
      const explanation = document.getElementById('distanceTierExplanation');
      if (explanation) {
        explanation.textContent = publicDashboard()
          ? 'Tiap panel memakai skala yang sama dalam ribu rupiah. Garis menunjukkan rentang kuartil tarif.'
          : 'Batang menunjukkan median tarif dan garis menunjukkan rentang kuartil. Klik nama fasilitas pada legenda untuk menyaring grafik.';
      }
      if (setPlotEmptyState(
        'plotIssue30DistanceTiers',
        'plotIssue30DistanceTiersEmpty',
        tierTraces.length ? '' : 'Tidak tersedia data median tarif berdasarkan klasifikasi jarak.'
      )) {
        const config = publicDashboard() ? publicDistancePanels(tierTraces) : { traces: tierTraces, layout: {
          barmode: 'group',
          margin: { t: 20, r: 20, b: 105, l: 80 },
          legend: { orientation: 'h', y: -0.32, x: 0 },
          xaxis: { title: 'Klasifikasi jarak', categoryorder: 'array', categoryarray: ISSUE30_DISTANCE_TIERS.map(tier => tier.label) },
          yaxis: { title: 'Median tarif bulanan (ribu Rp)', rangemode: 'tozero' },
          hovermode: 'closest'
        } };
        document.getElementById('plotIssue30DistanceTiers').style.height = config.layout.height
          ? config.layout.height + 'px' : '';
        Plotly.react('plotIssue30DistanceTiers', config.traces, baseDarkLayout(config.layout), PLOTLY_CONFIG);
      }
    }

    function renderPublicDistanceCoverage(report) {
      const counts = ISSUE30_DISTANCE_SPECS.map(spec => {
        const rows = report.tier_statistics[spec.key] || [];
        return ISSUE30_DISTANCE_TIERS.map(tier => {
          const count = rows.find(row => row.classification === tier.key)?.n;
          return Number.isSafeInteger(count) && count >= 10 ? count : null;
        });
      });
      if (!setPlotEmptyState('plotHeatmapKorelasi', 'plotHeatmapKorelasiEmpty',
        counts.some(row => row.some(count => count !== null)) ? '' : 'Cakupan kelas jarak belum tersedia.')) return;
      const xLabels = ISSUE30_DISTANCE_TIERS.map(tier => tier.label);
      const yLabels = ISSUE30_DISTANCE_SPECS.map(spec => spec.label);
      const textMatrix = counts.map(row => row.map(count => (count === null ? '' : `n=${count}`)));
      const annotations = [];
      counts.forEach((row, ri) => {
        row.forEach((count, ci) => {
          if (count === null) {
            annotations.push({
              x: xLabels[ci],
              y: yLabels[ri],
              text: 'jarang (<10)',
              showarrow: false,
              font: { size: 10, color: '#64748b' }
            });
          }
        });
      });
      renderDistanceHeatmap({
        type: 'heatmap',
        x: xLabels,
        y: yLabels,
        z: counts,
        text: textMatrix,
        texttemplate: '%{text}',
        textfont: { size: 11 },
        colorscale: 'Blues',
        hoverongaps: false,
        colorbar: { title: 'n' },
        hovertemplate: '<b>%{y}</b><br>Kelas: %{x}<br>Observasi: %{z}<extra></extra>'
      }, {
        plot_bgcolor: '#f1f5f9',
        annotations,
        margin: { t: 15, l: 135, r: 18, b: 82 },
        xaxis: { tickangle: -25, automargin: true },
        yaxis: { automargin: true }
      });
    }

    function renderDistanceHeatmap(trace, layout) {
      Plotly.react('plotHeatmapKorelasi', [trace], baseDarkLayout(layout), PLOTLY_CONFIG);
    }

    function publicDistancePanels(tierTraces) {
      const columns = typeof matchMedia === 'function' && matchMedia('(max-width: 720px)').matches ? 1 : 2;
      const rows = Math.ceil(tierTraces.length / columns);
      const layout = {
        grid: { rows, columns, pattern: 'independent', ygap: 0.32 },
        height: rows * 178 + 40,
        margin: { t: 40, l: 45, r: 6, b: 70 },
        showlegend: false,
        annotations: [],
      };
      const labels = ISSUE30_DISTANCE_TIERS.map(tier => tier.label);
      const traces = tierTraces.map((trace, i) => {
        const suffix = i === 0 ? '' : String(i + 1);
        layout['xaxis' + suffix] = { categoryorder: 'array', categoryarray: labels, tickangle: -22, tickfont: { size: 9 } };
        layout['yaxis' + suffix] = i === 0 ? { rangemode: 'tozero' } : { matches: 'y' };
        layout.annotations.push({ x: 0, y: 1, xref: 'x' + suffix + ' domain', yref: 'y' + suffix + ' domain',
          text: trace.name, xanchor: 'left', yshift: 12, showarrow: false, font: { size: 10 } });
        return { ...trace, xaxis: 'x' + suffix, yaxis: 'y' + suffix };
      });
      return { traces, layout };
    }

    function loadIssue30DistanceReport() {
      if (ISSUE30_DISTANCE_REPORT_PROMISE) {
        if (!publicDashboard()) return ISSUE30_DISTANCE_REPORT_PROMISE;
        return ISSUE30_DISTANCE_REPORT_PROMISE.then(report => {
          if (report) renderIssue30DistanceCharts(report);
          return report;
        });
      }
      if (typeof fetch !== 'function') {
        ['Spearman', 'DistanceTiers'].forEach(name => {
          setPlotEmptyState(
            `plotIssue30${name}`,
            `plotIssue30${name}Empty`,
            'Ringkasan analisis jarak tidak dapat dimuat pada lingkungan ini.'
          );
        });
        return null;
      }

      ['Spearman', 'DistanceTiers'].forEach(name => {
        setPlotEmptyState(
          `plotIssue30${name}`,
          `plotIssue30${name}Empty`,
          'Memuat visualisasi analisis jarak...'
        );
      });
      ISSUE30_DISTANCE_REPORT_PROMISE = fetch('/reports/figures/issue-30/ringkasan_jarak_meter.json')
        .then(response => {
          if (!response.ok) throw new Error(`Ringkasan analisis jarak merespons HTTP ${response.status}.`);
          return response.json();
        })
        .then(report => {
          renderIssue30DistanceCharts(report);
          return report;
        })
        .catch(error => {
          console.error('Visualisasi analisis jarak gagal dimuat.', error);
          if (publicDashboard()) {
            setPlotEmptyState('plotHeatmapKorelasi', 'plotHeatmapKorelasiEmpty',
              'Ringkasan cakupan jarak tidak dapat dimuat.');
          }
          ['Spearman', 'DistanceTiers'].forEach(name => {
            setPlotEmptyState(
              `plotIssue30${name}`,
              `plotIssue30${name}Empty`,
              'Visualisasi analisis jarak gagal dimuat. Muat ulang halaman atau periksa koneksi ke server.'
            );
          });
        });
      return ISSUE30_DISTANCE_REPORT_PROMISE;
    }

    function renderTab4() {
      if (publicDashboard()) {
        document.getElementById('mapHeatmapTitle').textContent = 'Heatmap cakupan observasi menurut kelas jarak';
        renderPublicDistributionChart('plotScatterJarak', publicPriceGroups('campus'), {
          xaxisTitle: 'Kelas Jarak ke Kampus / Kantor Terdekat',
          boxColor: '#4f46e5'
        });
        const id = 'plotJarakTarif';
        const correlations = APP_PAYLOAD.public_distance_correlations || [];
        if (setPlotEmptyState(id, `${id}Empty`, correlations.length ? '' : PUBLIC_GROUP_NOTICE)) {
          const hasSpearman = correlations.some(row => Number.isFinite(row.spearman_rho));
          const traces = hasSpearman
            ? [
                {
                  type: 'bar',
                  orientation: 'h',
                  name: 'Spearman (ρ)',
                  y: correlations.map(row => row.label),
                  x: correlations.map(row => row.spearman_rho),
                  customdata: correlations.map(row => [row.count, row.median_distance_m ?? 0]),
                  marker: { color: correlations.map(row => row.spearman_rho < 0 ? '#2563eb' : '#d97706') },
                  hovertemplate: '<b>%{y}</b><br>Spearman ρ: %{x:+.3f}<br>Jarak median: ~%{customdata[1]:,.0f} m<br>n = %{customdata[0]}<extra></extra>'
                },
                {
                  type: 'bar',
                  orientation: 'h',
                  name: 'Pearson (r)',
                  y: correlations.map(row => row.label),
                  x: correlations.map(row => row.correlation),
                  customdata: correlations.map(row => [row.count, row.median_distance_m ?? 0]),
                  marker: { color: '#94a3b8' },
                  hovertemplate: '<b>%{y}</b><br>Pearson r: %{x:+.3f}<br>Jarak median: ~%{customdata[1]:,.0f} m<br>n = %{customdata[0]}<extra></extra>'
                }
              ]
            : [
                {
                  type: 'bar', orientation: 'h', marker: { color: '#6366f1' },
                  y: correlations.map(row => row.label),
                  x: correlations.map(row => row.correlation),
                  customdata: correlations.map(row => row.count),
                  hovertemplate: '%{y}<br>Pearson: %{x:.2f}<br>n = %{customdata}<extra></extra>'
                }
              ];
          Plotly.react(id, traces, baseDarkLayout({
            barmode: 'group',
            showlegend: hasSpearman,
            margin: { t: hasSpearman ? 42 : 20, r: 24, b: 50, l: 148 },
            xaxis: { title: 'Koefisien Korelasi terhadap Tarif', range: [-0.5, 0.5], zeroline: true },
            yaxis: { automargin: true },
            legend: { orientation: 'h', y: 1.14, x: 0.5, xanchor: 'center' }
          }), PLOTLY_CONFIG);
        }
        loadIssue30DistanceReport();
        return;
      }
      const rows = FILTERED_RECORDS;
      const heatmapTitle = document.getElementById('mapHeatmapTitle');
      if (heatmapTitle) heatmapTitle.textContent = 'Heatmap Matriks Korelasi Pearson (r) Antar Variabel Numerik';
      const vars = [
        { key: 'harga_bulanan_norm', label: 'Harga Bulanan' },
        { key: 'skor_kelengkapan_fasilitas', label: 'Skor Fasilitas' },
        { key: 'luas_kamar_m2', label: 'Luas Kamar' },
        { key: 'indeks_aksesibilitas_lokasi', label: 'Aksesibilitas' },
        { key: 'jarak_ke_kampus_kantor_sekolah_terdekat_km', label: 'Jarak Kampus' },
        { key: 'jarak_ke_pasar_km', label: 'Jarak Pasar' },
        { key: 'jarak_krusial_km', label: 'Jarak RS' },
        { key: 'jarak_ke_jalan_raya_m', label: 'Jarak Jln Raya' }
      ];
      const zMatrix = vars.map(v1 =>
        vars.map(v2 => pearsonCorr(rows, v1.key, v2.key))
      );
      const hasCorrelations = zMatrix.some(row => row.some(value => value !== null));

      if (setPlotEmptyState(
        'plotHeatmapKorelasi',
        'plotHeatmapKorelasiEmpty',
        hasCorrelations ? '' : 'Tidak tersedia cukup pasangan data numerik valid untuk menghitung korelasi.'
      )) {
        renderDistanceHeatmap({
          z: zMatrix,
          x: vars.map(v => v.label),
          y: vars.map(v => v.label),
          type: 'heatmap',
          colorscale: 'RdBu',
          reversescale: true,
          zmin: -1,
          zmax: 1,
          text: zMatrix.map(row => row.map(value => value === null ? '' : value.toFixed(2))),
          texttemplate: '%{text}',
          hovertemplate: '%{y} vs %{x}: <b>r = %{z:.2f}</b><extra></extra>'
        }, { margin: { t: 20, r: 20, b: 80, l: 100 } });
      }

      const scatterRows = rows
        .map(row => ({
          row,
          distance: finiteNumber(row.jarak_ke_kampus_kantor_sekolah_terdekat_km),
          price: positiveFiniteNumber(row.harga_bulanan_norm),
          area: positiveFiniteNumber(row.luas_kamar_m2)
        }))
        .filter(item => item.distance !== null && item.distance >= 0 && item.price !== null);
      const makeScatterTrace = (items, name, color, minimumSize, opacity) => ({
        x: items.map(item => item.distance),
        y: items.map(item => item.price),
        text: items.map(item => `${item.row.nama_kost || 'Kos'}${item.area === null ? '' : ` (${item.area} m²)`}`),
        mode: 'markers',
        name,
        marker: {
          color,
          size: items.map(item => item.area === null ? minimumSize : Math.min(40, Math.max(minimumSize, item.area * 0.65))),
          opacity
        }
      });
      const nonAc = scatterRows.filter(item => item.row.ac_non_ac === 'non-ac');
      const withAc = scatterRows.filter(item => item.row.ac_non_ac === 'ac');
      const nonAcTrend = buildLinearTrendTrace(
        nonAc.map(item => item.distance),
        nonAc.map(item => item.price),
        { namePrefix: 'Tren Non-AC', color: '#2563eb', xLabel: 'Jarak', xUnit: 'km' }
      );
      const withAcTrend = buildLinearTrendTrace(
        withAc.map(item => item.distance),
        withAc.map(item => item.price),
        { namePrefix: 'Tren Ber-AC', color: '#d97706', xLabel: 'Jarak', xUnit: 'km' }
      );
      const scatterTraces = [
        nonAc.length ? makeScatterTrace(nonAc, 'Non-AC', '#3b82f6', 7, 0.78) : null,
        withAc.length ? makeScatterTrace(withAc, 'Ber-AC', '#f59e0b', 8, 0.85) : null,
        nonAcTrend,
        withAcTrend
      ].filter(Boolean);

      if (setPlotEmptyState(
        'plotScatterJarak',
        'plotScatterJarakEmpty',
        scatterTraces.length ? '' : 'Tidak ada pasangan jarak dan tarif valid untuk ditampilkan.'
      )) {
        Plotly.react('plotScatterJarak', scatterTraces, baseDarkLayout({
          xaxis: { title: 'Jarak ke Kampus / Kantor Terdekat (km)', gridcolor: '#e2e8f0' },
          yaxis: { title: 'Tarif Bulanan Ekuivalen (Rp)', tickprefix: 'Rp ', tickformat: ',.0f', gridcolor: '#e2e8f0' }
        }), PLOTLY_CONFIG);
      }

      const distanceCorrelations = buildFilteredSurveyEda(rows).distance_corr;
      const validDistanceCorrelations = distanceCorrelations.filter(item => item.correlation !== null);
      if (setPlotEmptyState(
        'plotJarakTarif',
        'plotJarakTarifEmpty',
        validDistanceCorrelations.length ? '' : 'Tidak tersedia cukup data jarak dan tarif yang valid untuk menghitung korelasi.'
      )) {
        Plotly.react('plotJarakTarif', [{
          y: validDistanceCorrelations.map(item => item.label),
          x: validDistanceCorrelations.map(item => item.correlation),
          type: 'bar',
          orientation: 'h',
          marker: { color: '#6366f1' },
          hovertemplate: '<b>%{y}</b><br>Korelasi Spearman: %{x:.2f}<extra></extra>'
        }], baseDarkLayout({
          margin: { t: 20, r: 20, b: 45, l: 150 },
          xaxis: { title: 'Korelasi Spearman', zeroline: true, zerolinecolor: '#334155' }
        }), PLOTLY_CONFIG);
      }
      loadIssue30DistanceReport();
    }

    let publicCatalog = null;
    let publicCatalogRequest = null;
    const comparedListings = new Set();
    const listingFacilities = { ac: 'AC', wifi: 'Wi-Fi', km_dalam: 'KM dalam' };

    function openCalculatorWithFinderPrefs() {
      const kmEl = document.getElementById('predKm');
      const wifiEl = document.getElementById('predWifi');
      const acEl = document.getElementById('predAc');
      if (kmEl && document.getElementById('chkKmDalam')?.checked) kmEl.value = '1';
      if (wifiEl && document.getElementById('chkWifi')?.checked) wifiEl.value = '1';
      if (acEl && document.getElementById('chkAc')?.checked) acEl.value = '1';
      const tab7Btn = document.querySelector('#navMenu button[onclick*="tab7"]');
      switchTab('tab7', tab7Btn || null);
      if (typeof runPredictionCalculator === 'function') runPredictionCalculator();
    }

    let areaFinderSliderSynced = false;

    function renderPublicAreaFinder(budget) {
      const section = document.getElementById('publicAreaFinderSection');
      const listingsWrap = document.getElementById('publicListingsWrap');
      const table = document.getElementById('tablePublicAreaFinder');
      if (!section || !table) return;
      const areas = Array.isArray(APP_PAYLOAD.public_area_finder) ? APP_PAYLOAD.public_area_finder : [];
      if (listingsWrap) listingsWrap.classList.add('hidden');
      section.classList.toggle('hidden', !areas.length);
      if (!areas.length) return;

      if (!areaFinderSliderSynced) {
        const slider = document.getElementById('sliderBudget');
        const maxQ3 = areas.reduce((max, item) => Math.max(max, Number(item.q3_rp || item.median_rp || 700000)), 900000);
        const minQ1 = areas.reduce((min, item) => Math.min(min, Number(item.q1_rp || 300000)), 300000);
        const ceilMax = Math.ceil(maxQ3 / 25000) * 25000;
        const floorMin = Math.max(200000, Math.floor(minQ1 / 25000) * 25000);
        slider.min = String(floorMin);
        slider.max = String(Math.max(1000000, ceilMax));
        slider.value = String(Math.min(Number(slider.max), Math.max(850000, budget)));
        areaFinderSliderSynced = true;
        budget = Number(slider.value);
        document.getElementById('labelBudgetVal').textContent = fmtRp(budget);
      }

      populateFilterSelect('finderKecamatan', areas.map(item => item.kecamatan).sort((a, b) => a.localeCompare(b, 'id')), 'Semua Kecamatan');
      const query = normalizeLabel(document.getElementById('finderListingSearch')?.value || '');
      const minArea = Number(document.getElementById('finderMinArea')?.value) || 0;
      const selectedDistrict = document.getElementById('finderKecamatan')?.value || 'ALL';
      const wKm = Boolean(document.getElementById('chkKmDalam')?.checked);
      const wWifi = Boolean(document.getElementById('chkWifi')?.checked);
      const wAc = Boolean(document.getElementById('chkAc')?.checked);

      const matches = areas.filter(item => {
        if (query && !normalizeLabel(item.kecamatan).includes(query)) return false;
        if (selectedDistrict !== 'ALL' && item.kecamatan !== selectedDistrict) return false;
        if (minArea > 0 && (item.median_area_m2 === null || item.median_area_m2 < minArea)) return false;
        if (item.q1_rp > budget) return false;
        if (wKm && item.facilities?.km_dalam?.pct === 0) return false;
        if (wWifi && item.facilities?.wifi?.pct === 0) return false;
        if (wAc && item.facilities?.ac?.pct === 0) return false;
        return true;
      }).sort((a, b) => a.median_rp - b.median_rp || b.count - a.count);

      const tbody = table.querySelector('tbody');
      tbody.replaceChildren();
      const status = document.getElementById('finderResultCount');
      const summary = document.getElementById('kostTypeSummary');
      status.textContent = matches.length
        ? `${matches.length} wilayah kecamatan cocok dengan anggaran (agregat n ≥ 10)`
        : 'Tidak ada wilayah kecamatan dengan rentang Q1 di bawah anggaran saat ini. Naikkan batas anggaran atau longgarkan filter.';
      summary.textContent = 'Belum ada listing individual yang disetujui untuk ditayangkan. Menampilkan pencarian wilayah agregat (n ≥ 10, tarif dibulatkan Rp5.000).';

      matches.forEach(item => {
        const row = document.createElement('tr');
        const fitLabel = item.median_rp <= budget
          ? 'Sesuai Median'
          : 'Opsi Hemat (Q1)';
        const facText = `KM Dalam: ${item.facilities?.km_dalam?.label || '—'} · Wi-Fi: ${item.facilities?.wifi?.label || '—'} · AC: ${item.facilities?.ac?.label || '—'}`;
        const nameTd = document.createElement('td');
        const nameEl = document.createElement('div');
        nameEl.className = 'font-semibold';
        nameEl.textContent = item.kecamatan;
        const countEl = document.createElement('div');
        countEl.className = 'text-xs text-slate-400';
        countEl.textContent = `n = ${item.count} obs.`;
        nameTd.append(nameEl, countEl);
        row.append(nameTd);

        const cells = [
          `${fmtRp(item.q1_rp)} – ${fmtRp(item.q3_rp)}`,
          fmtRp(item.median_rp),
          item.median_area_m2 ? `${item.median_area_m2} m²` : '—',
          facText,
          fitLabel
        ];
        cells.forEach((text, idx) => {
          const td = document.createElement('td');
          td.textContent = text;
          if (idx === 1) td.className = 'font-semibold whitespace-nowrap';
          if (idx === 0 || idx === 2) td.className = 'whitespace-nowrap';
          if (idx === 4) td.className = item.median_rp <= budget ? 'text-emerald-600 font-semibold whitespace-nowrap' : 'text-amber-600 font-semibold whitespace-nowrap';
          row.append(td);
        });
        const actionTd = document.createElement('td');
        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'px-2.5 py-1 rounded bg-blue-600 hover:bg-blue-500 text-xs font-semibold text-white whitespace-nowrap';
        btn.textContent = 'Estimasi ML';
        btn.addEventListener('click', openCalculatorWithFinderPrefs);
        actionTd.append(btn);
        row.append(actionTd);
        tbody.append(row);
      });
    }

    function showPublicListings(budget) {
      document.getElementById('publicFinderFilters').classList.remove('hidden');
      document.getElementById('researchFinderTable').classList.add('hidden');
      document.getElementById('publicFinderResults').classList.remove('hidden');
      document.getElementById('kostTypeFilter').classList.add('hidden');
      const status = document.getElementById('finderResultCount');
      const summary = document.getElementById('kostTypeSummary');
      const table = document.getElementById('tablePublicFinder');
      const tbody = table.querySelector('tbody');
      const comparison = document.getElementById('listingComparison');
      const areaSection = document.getElementById('publicAreaFinderSection');
      const listingsWrap = document.getElementById('publicListingsWrap');
      tbody.replaceChildren();
      comparison.replaceChildren();
      summary.textContent = 'Daftar publik berasal dari listing yang disetujui untuk tayang.';
      if (!publicCatalog) {
        status.textContent = 'Memuat listing publik.';
        publicCatalogRequest ??= TobaKostApi.listings()
          .then(response => {
            if (!response.ok) throw new Error('Listing API unavailable');
            return response.json();
          })
          .then(payload => {
            publicCatalog = { status: payload.status, listings: Array.isArray(payload.listings) ? payload.listings : [] };
            if (publicCatalog.listings.length) {
              const slider = document.getElementById('sliderBudget');
              const maxPrice = publicCatalog.listings.reduce((max, item) => Math.max(max, item.monthly_rp), 700000);
              slider.min = '0';
              slider.max = String(Math.ceil(maxPrice / 25000) * 25000);
              slider.value = slider.max;
            }
          })
          .catch(() => { publicCatalog = { status: 'unavailable', listings: [] }; })
          .finally(() => {
            if (!publicDashboard()) return;
            updateCatalogueFilterVisibility();
            if (document.getElementById('filterKecamatan').value !== 'ALL') applyGlobalFilter();
            else runKostFinder();
          });
        return;
      }
      const listings = publicCatalog.listings;
      if (!listings.length) {
        const areas = Array.isArray(APP_PAYLOAD.public_area_finder) ? APP_PAYLOAD.public_area_finder : [];
        if (areas.length && publicCatalog.status !== 'unavailable') {
          renderPublicAreaFinder(budget);
          return;
        }
        if (areaSection) areaSection.classList.add('hidden');
        if (listingsWrap) listingsWrap.classList.remove('hidden');
        populateFilterSelect('finderKecamatan', [], 'Semua Kecamatan');
        status.textContent = publicCatalog.status === 'unavailable'
          ? 'Katalog listing publik sedang tidak dapat dimuat.'
          : 'Belum ada listing yang disetujui untuk ditayangkan.';
        summary.textContent += ' Gunakan ringkasan wilayah dan kalkulator untuk membandingkan tarif.';
        return;
      }
      if (areaSection) areaSection.classList.add('hidden');
      if (listingsWrap) listingsWrap.classList.remove('hidden');
      populateFilterSelect('finderKecamatan', [...new Set(listings.map(item => item.kecamatan))].sort(), 'Semua Kecamatan');

      const query = normalizeLabel(document.getElementById('finderListingSearch').value);
      const minArea = Number(document.getElementById('finderMinArea').value) || 0;
      const district = document.getElementById('finderKecamatan').value;
      const required = [['chkKmDalam', 'km_dalam'], ['chkWifi', 'wifi'], ['chkAc', 'ac']]
        .filter(([id]) => document.getElementById(id).checked).map(([, facility]) => facility);
      const matches = listings.filter(item =>
        (!query || normalizeLabel(`${item.title} ${item.kecamatan}`).includes(query))
        && (district === 'ALL' || item.kecamatan === district)
        && item.monthly_rp <= budget && item.area_m2 >= minArea
        && required.every(facility => item.facilities.includes(facility))
      ).sort((a, b) => a.monthly_rp - b.monthly_rp || a.title.localeCompare(b.title, 'id'));
      status.textContent = matches.length ? `${matches.length} listing cocok` : 'Tidak ada listing yang cocok dengan filter aktif.';

      const appendCell = (row, value) => {
        const cell = document.createElement('td');
        cell.textContent = value;
        row.append(cell);
        return cell;
      };
      const facts = item => [item.title, item.kecamatan, fmtRp(item.monthly_rp),
        `${item.area_m2} m²`, item.facilities.map(facility => listingFacilities[facility]).filter(Boolean).join(', ') || '—'];
      matches.forEach(item => {
        const row = document.createElement('tr');
        facts(item).forEach(value => appendCell(row, value));
        const toggle = document.createElement('input');
        toggle.type = 'checkbox';
        toggle.checked = comparedListings.has(item.id);
        toggle.disabled = !toggle.checked && comparedListings.size >= 3;
        toggle.setAttribute('aria-label', `Bandingkan ${item.title}`);
        toggle.addEventListener('change', () => {
          if (toggle.checked) comparedListings.add(item.id);
          else comparedListings.delete(item.id);
          runKostFinder();
        });
        appendCell(row, '').append(toggle);
        tbody.append(row);
      });
      for (const item of listings.filter(row => comparedListings.has(row.id))) {
        const card = document.createElement('div');
        card.className = 'kpi-card';
        const heading = document.createElement('strong');
        heading.textContent = item.title;
        const details = document.createElement('p');
        details.textContent = facts(item).slice(1).join(' · ');
        const remove = document.createElement('button');
        remove.type = 'button';
        remove.className = 'text-blue-700 underline';
        remove.textContent = 'Hapus dari perbandingan';
        remove.addEventListener('click', () => {
          comparedListings.delete(item.id);
          runKostFinder();
        });
        card.append(heading, details, remove);
        comparison.append(card);
      }
    }

    function runKostFinder() {
      const budget = Number(document.getElementById('sliderBudget').value);
      document.getElementById('labelBudgetVal').textContent = fmtRp(budget);
      if (publicDashboard()) {
        showPublicListings(budget);
        return;
      }
      document.getElementById('publicFinderFilters').classList.toggle('hidden', true);
      document.getElementById('researchFinderTable').classList.toggle('hidden', false);
      document.getElementById('publicFinderResults').classList.toggle('hidden', true);
      document.getElementById('kostTypeFilter').classList.toggle('hidden', false);
      const finderDistricts = [...new Set(ALL_RECORDS
        .map(row => String(row.kecamatan || '').trim())
        .filter(Boolean))]
        .sort((a, b) => a.localeCompare(b, 'id'));
      populateFilterSelect('finderKecamatan', finderDistricts, 'Semua Kecamatan');
      const finderKecamatan = document.getElementById('finderKecamatan').value;
      const wKm = document.getElementById('chkKmDalam').checked;
      const wWifi = document.getElementById('chkWifi').checked;
      const wAc = document.getElementById('chkAc').checked;
      const typeCutoff = median(FILTERED_RECORDS.map(r => Number(r.harga_bulanan_norm || 0)));
      const classifyType = r => {
        const hasExecutiveFacilities = r.ac_non_ac === 'ac'
          && r.wifi_non_wifi === 'wifi'
          && r.tipe_kamar_mandi === 'dalam';
        return hasExecutiveFacilities && Number(r.harga_bulanan_norm || 0) > typeCutoff
          ? 'eksekutif'
          : 'ekonomi';
      };

      const matched = FILTERED_RECORDS.filter(r => {
        if (KOST_TYPE_FILTER !== 'ALL' && classifyType(r) !== KOST_TYPE_FILTER) return false;
        if (finderKecamatan !== 'ALL' && r.kecamatan !== finderKecamatan) return false;
        if (r.harga_bulanan_norm > budget) return false;
        if (wKm && r.tipe_kamar_mandi !== 'dalam') return false;
        if (wWifi && r.wifi_non_wifi !== 'wifi') return false;
        if (wAc && r.ac_non_ac !== 'ac') return false;
        return true;
      }).sort((a, b) =>
        Number(a.selisih_persen) - Number(b.selisih_persen)
      );

      document.querySelectorAll('[data-kost-type]').forEach(button => {
        button.classList.toggle('active', button.dataset.kostType === KOST_TYPE_FILTER);
      });
      const summary = document.getElementById('kostTypeSummary');
      if (matched.length) {
        const prices = matched.map(r => Number(r.harga_bulanan_norm || 0));
        const selectedLabel = KOST_TYPE_FILTER === 'ALL' ? 'semua tipe' : KOST_TYPE_FILTER;
        summary.innerHTML = `<span><strong>${matched.length}</strong> unit ${selectedLabel}</span>
          <span>Perkiraan tarif: <strong>${fmtRp(Math.min(...prices))} - ${fmtRp(Math.max(...prices))}</strong> / bulan</span>
          <span>Rata-rata: <strong>${fmtRp(mean(prices))}</strong> / bulan</span>
          <span class="kost-type-note">Syarat eksekutif: AC + Wi-Fi + kamar mandi dalam dan tarif &gt; ${fmtRp(typeCutoff)} / bulan</span>`;
      } else {
        summary.innerHTML = `<span>Tidak ada kos yang cocok dengan kombinasi filter saat ini.</span>
          <span class="kost-type-note">Syarat eksekutif: AC + Wi-Fi + kamar mandi dalam dan tarif &gt; ${fmtRp(typeCutoff)} / bulan</span>`;
      }

      document.getElementById('finderResultCount').textContent = `Ditemukan ${matched.length} unit kos sesuai kriteria`;
      const tbody = document.querySelector('#tableFinder tbody');
      tbody.innerHTML = matched.map(r => {
        const status = String(r.status_kewajaran || '');
        const badgeColor = status.includes('Underpriced') || status.includes('Kemurahan')
          ? 'text-emerald-400 font-semibold'
          : status.includes('Overpriced') || status.includes('Kemahalan')
            ? 'text-rose-400 font-semibold'
            : 'text-blue-300';
        const difference = Number(r.selisih_persen);
        return `<tr>
          <td>${r.id_kost}</td>
          <td class="font-medium text-white">${r.nama_kost}</td>
          <td>${r.kecamatan} - ${r.desa_kelurahan}</td>
          <td><span class="kost-type-badge ${classifyType(r)}">${classifyType(r)}</span></td>
          <td>${r.kategori_penghuni}</td>
          <td>${String(r.jenis_kos || '-').replace(/^./, c => c.toUpperCase())}</td>
          <td>${r.luas_kamar_m2} m&sup2;</td>
          <td>${r.tipe_kamar_mandi}</td>
          <td>${r.ac_non_ac.toUpperCase()} / ${r.wifi_non_wifi}</td>
          <td class="font-semibold text-white">${fmtRp(r.harga_bulanan_norm)}</td>
          <td>${fmtRp(r.pred_rf)}</td>
          <td class="${badgeColor}">${difference > 0 ? '+' : ''}${difference}%</td>
          <td class="${badgeColor}">${status || '-'}</td>
        </tr>`;
      }).join('');
    }

    function setKostTypeFilter(type) {
      KOST_TYPE_FILTER = ['ALL', 'ekonomi', 'eksekutif'].includes(type) ? type : 'ALL';
      runKostFinder();
    }

    function renderStorytellingTab6() {
      const story = APP_PAYLOAD && APP_PAYLOAD.storytelling;
      const headlineEl = document.getElementById('storytellingHeadline');
      const findingsEl = document.getElementById('storytellingFindingsList');
      const penyewaEl = document.getElementById('storytellingPenyewaList');
      const pemilikEl = document.getElementById('storytellingPemilikList');
      const limitsEl = document.getElementById('storytellingLimitations');
      if (!story || !findingsEl) return;

      if (headlineEl && story.headline) headlineEl.textContent = story.headline;
      if (limitsEl && story.limitations) limitsEl.textContent = story.limitations;

      const findings = Array.isArray(story.key_findings) ? story.key_findings : [];
      if (findings.length) {
        findingsEl.replaceChildren(...findings.map(item => {
          const card = document.createElement('div');
          card.className = 'p-3 rounded bg-slate-900 border border-slate-800 space-y-1';
          const title = document.createElement('div');
          title.className = 'font-semibold text-white text-xs';
          title.textContent = item.title || '';
          const body = document.createElement('p');
          body.className = 'text-xs text-slate-300';
          body.textContent = item.evidence || '';
          card.append(title, body);
          return card;
        }));
      }

      const recs = story.recommendations || {};
      const renderList = (el, items) => {
        if (!el || !Array.isArray(items) || !items.length) return;
        el.replaceChildren(...items.map(text => {
          const li = document.createElement('li');
          li.textContent = text;
          return li;
        }));
      };
      renderList(penyewaEl, recs.untuk_penyewa);
      renderList(pemilikEl, recs.untuk_pemilik_kos);
    }

    function renderTab6() {
      renderStorytellingTab6();
      const rows = FILTERED_RECORDS;
      const cols = [
        { label: 'Tarif Bulanan Ekuivalen (Rp)', key: 'harga_bulanan_norm', isRp: true },
        { label: 'Luas Kamar (m)', key: 'luas_kamar_m2' },
        { label: 'Skor Kelengkapan Fasilitas (0-10)', key: 'skor_kelengkapan_fasilitas' },
        { label: 'Indeks Aksesibilitas Lokasi (0-100)', key: 'indeks_aksesibilitas_lokasi' },
        { label: 'Jarak ke Kampus / Kantor (km)', key: 'jarak_ke_kampus_kantor_sekolah_terdekat_km' },
        { label: 'Jarak ke Pasar / Minimarket (km)', key: 'jarak_ke_pasar_km' },
        { label: 'Jarak Masuk Jalan Raya Utama (m)', key: 'jarak_ke_jalan_raya_m' }
      ];
      const tbody = document.querySelector('#tableStatDeskriptif tbody');
      if (publicDashboard()) {
        const publicStats = Array.isArray(APP_PAYLOAD.public_descriptive_stats)
          ? APP_PAYLOAD.public_descriptive_stats
          : [];
        if (publicStats.length) {
          const formatVal = (item, val) => {
            if (val === null || val === undefined || !Number.isFinite(Number(val))) return '—';
            if (item.unit === 'rp') return fmtRp(val);
            if (item.unit === 'meter') return `${Number(val).toLocaleString('id-ID')} m`;
            return Number(val).toFixed(item.label.includes('Skor') || item.label.includes('(km)') ? 2 : 1);
          };
          tbody.innerHTML = publicStats.map(item => `<tr>
            <th scope="row" class="font-medium">${item.label} <span class="text-xs text-slate-400">(n=${item.count})</span></th>
            <td>${formatVal(item, item.mean)}</td>
            <td>${formatVal(item, item.std)}</td>
            <td>${formatVal(item, item.q1)}</td>
            <td class="font-semibold">${formatVal(item, item.median)}</td>
            <td>${formatVal(item, item.q3)}</td>
          </tr>`).join('');
          refreshTableControls();
          return;
        }
        const { mean_monthly_rp: average, median_monthly_rp: middle } = APP_PAYLOAD.storytelling?.overview_statistics || {};
        const price = value => positiveFiniteNumber(value) === null ? '—' : fmtRp(value);
        tbody.innerHTML = `<tr><th scope="row">Tarif Bulanan (agregat publik)</th><td>${price(average)}</td><td>—</td><td>—</td><td>${price(middle)}</td><td>—</td></tr><tr><td colspan="6">${ADMIN_DETAIL_NOTICE}</td></tr>`;
        return;
      }
      if (!rows.length) {
        tbody.innerHTML = '<tr><td colspan="6">Tidak ada observasi yang cocok dengan filter aktif.</td></tr>';
        return;
      }
      tbody.innerHTML = cols.map(c => {
        const vals = rows.map(r => Number(r[c.key] || 0));
        const f = (v) => c.isRp ? fmtRp(v) : v.toFixed(2);
        return `<tr>
          <td class="font-medium text-white">${c.label}</td>
          <td>${f(mean(vals))}</td>
          <td>${f(stdDev(vals))}</td>
          <td>${f(Math.min(...vals))}</td>
          <td>${f(median(vals))}</td>
          <td>${f(Math.max(...vals))}</td>
        </tr>`;
      }).join('');
    }

    let predictionRequestId = 0;

    async function runPredictionCalculator() {
      const requestId = ++predictionRequestId;
      const payload = {
        algorithm: document.getElementById('predAlgo').value,
        luas_kamar_m2: Number(document.getElementById('predLuas').value || 12),
        jumlah_lantai: Number(document.getElementById('predLantai').value || 1),
        km_dalam: Number(document.getElementById('predKm').value || 1),
        is_ac: Number(document.getElementById('predAc').value || 0),
        is_wifi: Number(document.getElementById('predWifi').value || 1),
        ada_meja_belajar: Number(document.getElementById('predMeja').value || 1),
        ada_tv: Number(document.getElementById('predTv').value || 0),
        parkir_mobil: Number(document.getElementById('predParkir').value || 0),
        listrik_termasuk: Number(document.getElementById('predListrik').value || 0),
        jarak_ke_kampus_kantor_sekolah_terdekat_km: Number(document.getElementById('predJarakKampus').value || 0.8),
        jarak_ke_jalan_raya_m: Number(document.getElementById('predJarakJalan').value || 100)
      };

      const errorEl = document.getElementById('predictionError');
      const loadingEl = document.getElementById('predictionLoading');
      errorEl.classList.add('hidden');
      loadingEl.classList.remove('hidden');
      try {
        const res = await TobaKostApi.predict(payload);
        const data = await res.json();
        if (!res.ok) throw new Error(data.message || `API prediksi merespons HTTP ${res.status}`);
        if (data.status === 'error') throw new Error(data.message || 'Model tidak dapat membuat prediksi.');
        if (requestId !== predictionRequestId) return;
        updatePredictionUi(data);
        if (data.status === 'partial') {
          const selected = data.all_predictions?.[data.selected_algorithm];
          errorEl.textContent = selected && typeof selected === 'object'
            ? `Model ${modelDisplayName(data.selected_algorithm)} gagal: ${selected.message}`
            : 'Sebagian model gagal. Lihat status masing-masing model di bawah.';
          errorEl.classList.remove('hidden');
        }
      } catch (e) {
        if (requestId !== predictionRequestId) return;
        document.getElementById('outPredBulanan').textContent = 'Prediksi tidak tersedia';
        document.getElementById('outPredRange').textContent = '';
        document.getElementById('outPredTahunan').textContent = '';
        document.getElementById('outAllAlgoList').replaceChildren();
        document.getElementById('outSkorFas').textContent = '—';
        document.getElementById('outIndeksAks').textContent = '—';
        errorEl.textContent = `Tidak dapat menghubungi model. Pastikan server berjalan, lalu coba lagi. Detail: ${e.message}`;
        errorEl.classList.remove('hidden');
        console.warn('Permintaan prediksi gagal.', e);
      } finally {
        if (requestId === predictionRequestId) loadingEl.classList.add('hidden');
      }
    }

    function updatePredictionUi(data) {
      const selectedLabel = modelDisplayName(data.selected_algorithm);
      const selectedLabelEl = document.getElementById('outSelectedAlgoLabel');
      if (selectedLabelEl) {
        selectedLabelEl.textContent = data.selected_algorithm
          ? `Hasil Prediksi Algoritma Pilihan (${selectedLabel})`
          : 'Hasil Prediksi Algoritma Pilihan';
      }
      document.getElementById('outPredBulanan').textContent = Number.isFinite(data.predicted_monthly_rp)
        ? `${fmtRp(data.predicted_monthly_rp)} / bln`
        : `Prediksi ${selectedLabel} tidak tersedia`;
      document.getElementById('outPredRange').textContent = Number.isFinite(data.range_min_rp) && Number.isFinite(data.range_max_rp)
        ? `Rentang estimasi (±MAE): ${fmtRp(data.range_min_rp)} - ${fmtRp(data.range_max_rp)}`
        : '';
      document.getElementById('outPredTahunan').textContent = Number.isFinite(data.predicted_yearly_rp)
        ? `Estimasi kontrak tahunan: ${fmtRp(data.predicted_yearly_rp)} / tahun`
        : '';
      const refEl = document.getElementById('outStandardReference');
      if (refEl) {
        const refAlgo = data.reference_algorithm || data.best_algorithm || 'Model Manifest';
        const refRp = Number.isFinite(data.reference_monthly_rp)
          ? data.reference_monthly_rp
          : (data.all_predictions && Number.isFinite(data.all_predictions[refAlgo]) ? data.all_predictions[refAlgo] : null);
        refEl.textContent = Number.isFinite(refRp)
          ? `Referensi kewajaran standar (${modelDisplayName(refAlgo)}): ${fmtRp(refRp)} / bln`
          : `Referensi kewajaran standar (${modelDisplayName(refAlgo)}): tidak tersedia`;
      }
      document.getElementById('outSkorFas').textContent = `${data.skor_kelengkapan_fasilitas} / 10`;
      document.getElementById('outIndeksAks').textContent = `${data.indeks_aksesibilitas_lokasi} / 100`;

      const listEl = document.getElementById('outAllAlgoList');
      listEl.replaceChildren(...Object.entries(data.all_predictions || {}).map(([name, result]) => {
        const row = document.createElement('div');
        row.className = 'flex justify-between gap-3 py-1 border-b border-slate-800';
        const label = document.createElement('span');
        label.className = 'text-slate-400';
        label.textContent = modelDisplayName(name);
        const value = document.createElement('span');
        value.className = 'font-semibold text-white text-right';
        if (typeof result === 'number' && Number.isFinite(result)) {
          value.textContent = fmtRp(result);
        } else {
          value.className = 'font-semibold text-rose-600 text-right';
          value.textContent = `Gagal: ${result?.message || 'error model'}`;
        }
        row.append(label, value);
        return row;
      }));
    }

    const PUBLIC_EVAL_PRESETS = [
      {
        id_kost: 'PRESET_EKONOMI_DASAR',
        label: 'Profil Ekonomi Dasar — KM Luar, Non-Wi-Fi, Non-AC, Non-Meja (9 m², 0,8 km kampus)',
        harga_bulanan_norm: 475000,
        luas_kamar_m2: 9,
        jumlah_lantai: 1,
        km_dalam: 0,
        is_ac: 0,
        is_wifi: 0,
        ada_tv: 0,
        ada_meja_belajar: 0,
        parkir_mobil: 0,
        dapur_pribadi: 0,
        dapur_bersama: 1,
        keamanan_penjaga: 0,
        keamanan_cctv: 0,
        bebas_24jam: 1,
        listrik_termasuk: 0,
        is_tahunan: 0,
        jarak_ke_kampus_kantor_sekolah_terdekat_km: 0.8,
        jarak_ke_pasar_km: 0.9,
        jarak_krusial_km: 1.2,
        jarak_ke_jalan_raya_m: 120
      },
      {
        id_kost: 'PRESET_MAHASISWA_STANDAR',
        label: 'Profil Mahasiswa Standar — KM Luar, Non-Wi-Fi, Ada Meja (10 m², 0,5 km kampus)',
        harga_bulanan_norm: 550000,
        luas_kamar_m2: 10,
        jumlah_lantai: 1,
        km_dalam: 0,
        is_ac: 0,
        is_wifi: 0,
        ada_tv: 0,
        ada_meja_belajar: 1,
        parkir_mobil: 0,
        dapur_pribadi: 0,
        dapur_bersama: 1,
        keamanan_penjaga: 0,
        keamanan_cctv: 1,
        bebas_24jam: 1,
        listrik_termasuk: 0,
        is_tahunan: 0,
        jarak_ke_kampus_kantor_sekolah_terdekat_km: 0.5,
        jarak_ke_pasar_km: 0.7,
        jarak_krusial_km: 1.0,
        jarak_ke_jalan_raya_m: 80
      },
      {
        id_kost: 'PRESET_KM_DALAM',
        label: 'Profil Menengah KM Dalam — KM Dalam, Non-Wi-Fi, Non-AC (12 m², 0,5 km kampus)',
        harga_bulanan_norm: 650000,
        luas_kamar_m2: 12,
        jumlah_lantai: 1,
        km_dalam: 1,
        is_ac: 0,
        is_wifi: 0,
        ada_tv: 0,
        ada_meja_belajar: 1,
        parkir_mobil: 0,
        dapur_pribadi: 0,
        dapur_bersama: 1,
        keamanan_penjaga: 0,
        keamanan_cctv: 1,
        bebas_24jam: 1,
        listrik_termasuk: 0,
        is_tahunan: 0,
        jarak_ke_kampus_kantor_sekolah_terdekat_km: 0.5,
        jarak_ke_pasar_km: 0.6,
        jarak_krusial_km: 0.9,
        jarak_ke_jalan_raya_m: 60
      },
      {
        id_kost: 'PRESET_MENENGAH_WIFI',
        label: 'Profil Menengah Wi-Fi — KM Dalam, Wi-Fi, Non-AC (12 m², 0,5 km kampus)',
        harga_bulanan_norm: 700000,
        luas_kamar_m2: 12,
        jumlah_lantai: 1,
        km_dalam: 1,
        is_ac: 0,
        is_wifi: 1,
        ada_tv: 0,
        ada_meja_belajar: 1,
        parkir_mobil: 0,
        dapur_pribadi: 0,
        dapur_bersama: 1,
        keamanan_penjaga: 0,
        keamanan_cctv: 1,
        bebas_24jam: 1,
        listrik_termasuk: 0,
        is_tahunan: 0,
        jarak_ke_kampus_kantor_sekolah_terdekat_km: 0.5,
        jarak_ke_pasar_km: 0.6,
        jarak_krusial_km: 0.9,
        jarak_ke_jalan_raya_m: 50
      },
      {
        id_kost: 'PRESET_EKSEKUTIF',
        label: 'Profil Eksekutif — KM Dalam, Wi-Fi, AC, TV, Parkir Mobil (15 m², 0,4 km kampus)',
        harga_bulanan_norm: 950000,
        luas_kamar_m2: 15,
        jumlah_lantai: 2,
        km_dalam: 1,
        is_ac: 1,
        is_wifi: 1,
        ada_tv: 1,
        ada_meja_belajar: 1,
        parkir_mobil: 1,
        dapur_pribadi: 1,
        dapur_bersama: 0,
        keamanan_penjaga: 1,
        keamanan_cctv: 1,
        bebas_24jam: 1,
        listrik_termasuk: 0,
        is_tahunan: 0,
        jarak_ke_kampus_kantor_sekolah_terdekat_km: 0.4,
        jarak_ke_pasar_km: 0.5,
        jarak_krusial_km: 0.8,
        jarak_ke_jalan_raya_m: 40
      }
    ];

    function getSelectedEvalProfile(id) {
      if (ALL_RECORDS.length) {
        return ALL_RECORDS.find(r => r.id_kost === id) || ALL_RECORDS[0];
      }
      return PUBLIC_EVAL_PRESETS.find(p => p.id_kost === id) || PUBLIC_EVAL_PRESETS[0];
    }

    function populateEvalDropdown() {
      const sel = document.getElementById('evalSelectKos');
      if (!sel) return;
      if (ALL_RECORDS.length) {
        sel.innerHTML = FILTERED_RECORDS.slice(0, 150).map(r =>
          `<option value="${r.id_kost}">${r.id_kost} - ${r.nama_kost} (${r.kecamatan})</option>`
        ).join('');
      } else {
        sel.innerHTML = PUBLIC_EVAL_PRESETS.map(p =>
          `<option value="${p.id_kost}">${p.label}</option>`
        ).join('');
      }
      updateEvalKosSelection();
    }

    function updateEvalKosSelection() {
      const sel = document.getElementById('evalSelectKos');
      const id = sel ? sel.value : '';
      const item = getSelectedEvalProfile(id);
      const hargaInput = document.getElementById('evalHargaPemilik');
      if (item && hargaInput) {
        hargaInput.value = item.harga_bulanan_norm;
      } else if (hargaInput && !hargaInput.value) {
        hargaInput.value = 475000;
      }
      recalcFairnessAndSim();
    }


async function recalcFairnessAndSim() {
  const errorEl = document.getElementById('simApiError');

  try {
    errorEl.classList.add('hidden');
    errorEl.textContent = '';

    // 1. Ambil data kos yang dipilih atau gunakan profil referensi publik
    const selElKos = document.getElementById('evalSelectKos');
    const id = selElKos ? selElKos.value : '';
    const item = getSelectedEvalProfile(id);

    const offered = Number(
      document.getElementById('evalHargaPemilik').value ||
      item.harga_bulanan_norm
    );

    // 2. Ambil pilihan upgrade dari checkbox
    const upgrades = [];

    if (document.getElementById('simKmDalam').checked) {
      upgrades.push('km_dalam');
    }

    if (document.getElementById('simWifi').checked) {
      upgrades.push('is_wifi');
    }

    if (document.getElementById('simAc').checked) {
      upgrades.push('is_ac');
    }

    if (document.getElementById('simMeja').checked) {
      upgrades.push('ada_meja_belajar');
    }

    // 3. Siapkan data untuk API backend (menggunakan model produksi aktif dari manifest)
    const payload = {
      algorithm: APP_PAYLOAD.best_algorithm,

      luas_kamar_m2: Number(item.luas_kamar_m2 ?? 12),
      jumlah_lantai: Number(item.jumlah_lantai ?? 1),

      km_dalam: Number(item.km_dalam ?? 0),
      is_ac: Number(item.is_ac ?? 0),
      is_wifi: Number(item.is_wifi ?? 0),
      ada_tv: Number(item.ada_tv ?? 0),
      ada_meja_belajar: Number(item.ada_meja_belajar ?? 0),

      parkir_mobil: Number(item.parkir_mobil ?? 0),
      dapur_pribadi: Number(item.dapur_pribadi ?? 0),
      dapur_bersama: Number(item.dapur_bersama ?? 0),
      keamanan_penjaga: Number(item.keamanan_penjaga ?? 0),
      keamanan_cctv: Number(item.keamanan_cctv ?? 0),
      bebas_24jam: Number(item.bebas_24jam ?? 0),
      listrik_termasuk: Number(item.listrik_termasuk ?? 0),
      is_tahunan: Number(item.is_tahunan ?? 0),

      jarak_ke_kampus_kantor_sekolah_terdekat_km:
        Number(item.jarak_ke_kampus_kantor_sekolah_terdekat_km ?? 0.5),

      jarak_ke_pasar_km: Number(item.jarak_ke_pasar_km ?? 0.6),
      jarak_krusial_km: Number(item.jarak_krusial_km ?? 0.9),
      jarak_ke_jalan_raya_m: Number(item.jarak_ke_jalan_raya_m ?? 50),

      actual_monthly_rp: offered,
      upgrades: upgrades
    };

    // 4. Kirim permintaan ke API backend
    const response = await TobaKostApi.simulate(payload);
    const result = await response.json();

    if (!response.ok || result.status !== 'ok') {
      throw new Error(result.message || result.error || 'Simulasi API gagal.');
    }

    // 5. Ambil hasil simulasi dari backend
    const pred = Number(result.baseline_monthly_rp);
    const newTarif = Number(result.combined_upgrade_monthly_rp);
    const totalDelta = Number(result.combined_delta_rp);

    if (![pred, newTarif, totalDelta].every(Number.isFinite)) {
      throw new Error('Respons API tidak memiliki nilai simulasi yang valid.');
    }

    // 6. Tampilkan evaluasi kewajaran harga langsung dari kontrak API (#22/#28/#39)
    const fairHelper = typeof TobaKostFairPrice !== 'undefined' && TobaKostFairPrice.fairPriceView
      ? TobaKostFairPrice.fairPriceView
      : null;
    const fairView = fairHelper ? fairHelper(result) : null;
    const refModel = (fairView && fairView.referenceModel) || result.reference_algorithm || APP_PAYLOAD.best_algorithm || 'Model Manifest';
    const refPrice = (fairView && Number.isFinite(fairView.referencePrice))
      ? fairView.referencePrice
      : (Number.isFinite(Number(result.reference_monthly_rp)) ? Number(result.reference_monthly_rp) : pred);

    const refLabelEl = document.getElementById('evalRefModelLabel');
    if (refLabelEl) {
      refLabelEl.textContent = `Harga Referensi Wajar Standar (${modelDisplayName(refModel)})`;
    }
    document.getElementById('evalPredHarga').textContent = fmtRp(refPrice);

    const selEl = document.getElementById('evalSelisihText');
    const box = document.getElementById('evalStatusBox');

    if (fairView) {
      const sign = fairView.delta >= 0 ? '+' : '';
      const pctSign = fairView.percent >= 0 ? '+' : '';
      selEl.textContent =
        `Selisih: ${sign}${fmtRp(fairView.delta)} (${pctSign}${fairView.percent.toFixed(2)}%) — toleransi ±${fairView.threshold.toFixed(2)}% inklusif`;
      selEl.className = fairView.textClass;

      box.className = fairView.boxClass;
      box.textContent = `Status: ${fairView.status} — ${fairView.reason}`;
    } else {
      selEl.textContent = result.fair_price_error || 'Evaluasi kewajaran harga belum tersedia dari API.';
      selEl.className = 'text-xs mt-1 text-slate-400';
      box.className = 'p-3.5 rounded-lg border border-slate-700 bg-slate-900/60 text-slate-300 text-sm';
      box.textContent = result.fair_price_error || 'Masukkan tarif bulanan positif untuk mengevaluasi kewajaran harga.';
    }

    // 7. Tampilkan hasil upgrade dari backend (estimator yang sama untuk baseline & upgrade)
    const simAlgoEl = document.getElementById('simAlgoLabel');
    if (simAlgoEl) {
      const simModel = result.simulation_algorithm || result.selected_algorithm || APP_PAYLOAD.best_algorithm || 'Model Aktif';
      simAlgoEl.textContent = `Estimasi Tarif Baru Setelah Upgrade (${modelDisplayName(simModel)})`;
    }
    document.getElementById('simNewPrice').textContent = fmtRp(newTarif);

    document.getElementById('simDeltaText').textContent =
      `${totalDelta >= 0 ? '+' : ''}${fmtRp(totalDelta)} / bulan ` +
      `(${totalDelta >= 0 ? '+' : ''}${fmtRp(totalDelta * 12)} / tahun)`;

    // 9. Buat grafik waterfall berdasarkan hasil API
    Plotly.react('plotSimWaterfall', [{
      type: 'waterfall',
      orientation: 'v',
      measure: ['absolute', 'relative', 'total'],
      x: ['Tarif Dasar', 'Dampak Upgrade', 'Tarif Setelah Upgrade'],
      y: [pred, totalDelta, 0],
      increasing: { marker: { color: '#10b981' } },
      decreasing: { marker: { color: '#ef4444' } },
      totals: { marker: { color: '#3b82f6' } }
    }], baseDarkLayout({
      margin: { t: 15, r: 15, b: 45, l: 70 },
      yaxis: {
        title: 'Harga Sewa (Rp)',
        tickprefix: 'Rp ',
        tickformat: ',.0f'
      }
    }), PLOTLY_CONFIG);

  } catch (error) {
    console.error('Simulasi gagal:', error);

    errorEl.textContent =
      `Gagal menjalankan simulasi: ${error.message}`;

    errorEl.classList.remove('hidden');
  }
}

    function renderTab9() {
      const m = APP_PAYLOAD.metrics || {};
      const protocol = APP_PAYLOAD.evaluation_protocol || {};
      const bestAlgorithm = APP_PAYLOAD.best_algorithm || null;
      const bestMetrics = bestAlgorithm ? m[bestAlgorithm] : null;
      const fmtDecimal = (value, digits) => Number.isFinite(Number(value))
        ? Number(value).toFixed(digits)
        : '—';
      const esc = value => String(value ?? '').replace(
        /[&<>"']/g,
        ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch])
      );

      const bestMetricsEl = document.getElementById('modelCardBestMetrics');
      if (bestMetricsEl) {
        bestMetricsEl.textContent = bestMetrics
          ? `Model terpilih berdasarkan CV MAE 5-fold: ${modelDisplayName(bestAlgorithm)} (CV MAE ${fmtRp(bestMetrics.CV_MAE_5Fold)}, Holdout R² ${fmtDecimal(bestMetrics.R2, 4)}, MAE ${fmtRp(bestMetrics.MAE)}, RMSE ${fmtRp(bestMetrics.RMSE)}, MAPE ${fmtDecimal(bestMetrics.MAPE, 2)}%).`
          : 'Model terpilih berdasarkan CV MAE 5-fold: metrik belum tersedia.';
      }

      const versionEl = document.getElementById('modelCardVersion');
      if (versionEl) {
        versionEl.textContent = APP_PAYLOAD.model_version
          ? `Runtime model: scikit-learn ${APP_PAYLOAD.model_version}.`
          : 'Runtime model: versi belum tersedia dari API.';
      }

      const protocolEl = document.getElementById('modelCardProtocol');
      if (protocolEl && protocol.n_rows) {
        protocolEl.textContent = `Sumber & Protokol Data: ${protocol.n_rows} data siap model (${protocol.n_train} latih ${protocol.cv_folds || 5}-fold CV / ${protocol.n_test} holdout uji, unit split ${protocol.split_unit || 'property_group'}, seleksi ${protocol.selection || 'minimum_mean_training_cv_mae'}).`;
      }

      const limitationsEl = document.getElementById('modelCardLimitations');
      if (limitationsEl && protocol.limitations) {
        limitationsEl.textContent = `Batasan Penggunaan: ${protocol.limitations}`;
      }

      const tbody = document.querySelector('#tableMetricsML tbody');
      if (tbody) {
        tbody.innerHTML = Object.entries(m).map(([name, val]) => `
          <tr>
            <td class="font-semibold text-white">${esc(modelDisplayName(name))}${name === bestAlgorithm ? ' · Terbaik berdasarkan CV MAE' : ''}</td>
            <td class="text-sky-300 font-semibold">${Number.isFinite(Number(val.CV_MAE_5Fold)) ? fmtRp(val.CV_MAE_5Fold) : '—'}</td>
            <td class="text-emerald-400 font-bold">${fmtDecimal(val.R2, 4)}</td>
            <td>${fmtRp(val.MAE)}</td>
            <td>${fmtRp(val.RMSE)}</td>
            <td>${fmtDecimal(val.MAPE, 2)}%</td>
          </tr>
        `).join('');
      }

      const fi = [...(APP_PAYLOAD.feature_importance || [])].reverse();
      Plotly.react('plotFeatureImportance', [{
        y: fi.map(f => f.feature),
        x: fi.map(f => f.importance_pct),
        type: 'bar',
        orientation: 'h',
        marker: { color: '#3b82f6' }
      }], baseDarkLayout({ margin: { t: 20, r: 20, b: 40, l: 190 }, xaxis: { title: 'Kontribusi Kepentingan (%)', gridcolor: '#e2e8f0' } }), PLOTLY_CONFIG);

      const helper = typeof TobaKostEvaluation !== 'undefined' ? TobaKostEvaluation : null;
      const view = helper && typeof helper.evaluationView === 'function'
        ? helper.evaluationView(APP_PAYLOAD)
        : null;
      const emptyEl = document.getElementById('tab9EvaluationEmpty');
      const titleEl = document.getElementById('tab9ActualVsPredTitle');
      const residualTitleEl = document.getElementById('tab9ResidualTitle');
      const errorTbody = document.querySelector('#tableErrorAnalysis tbody');

      const modelName = view ? modelDisplayName(view.name) : null;
      const scatterTraces = view ? [
        {
          ...view.traces[0],
          name: view.traces[0].name.replace(view.name, modelName),
          marker: { color: '#10b981', size: 10, opacity: 0.88 }
        },
        {
          ...view.traces[1],
          line: { color: '#f59e0b', dash: 'dash', width: 2 }
        }
      ] : [];

      const residualTraces = view && Array.isArray(view.residualTraces) ? [
        {
          ...view.residualTraces[0],
          name: view.residualTraces[0].name.replace(view.name, modelName),
          marker: { color: '#38bdf8', size: 10, opacity: 0.88 }
        },
        {
          ...view.residualTraces[1],
          line: { color: '#f59e0b', dash: 'dash', width: 2 }
        }
      ] : [];

      if (!view) {
        if (emptyEl) {
          emptyEl.textContent = APP_PAYLOAD.evaluation_error
            ? `Evaluasi holdout belum tersedia (${APP_PAYLOAD.evaluation_error}). Grafik dan error analysis tidak menggunakan data terfilter.`
            : 'Artefak evaluasi holdout resmi belum tersedia atau gagal verifikasi integritas. Grafik dan error analysis tidak menggunakan data terfilter.';
          emptyEl.classList.remove('hidden');
        }
        if (titleEl) {
          titleEl.textContent = 'Harga Aktual vs Prediksi Holdout (Belum Tersedia)';
        }
        if (residualTitleEl) {
          residualTitleEl.textContent = 'Residual Plot Holdout (Belum Tersedia)';
        }
      } else {
        if (emptyEl) {
          emptyEl.classList.add('hidden');
        }
        const scopeLabel = view.mode === 'aggregate_public'
          ? `${view.binCount} kelompok agregat, n = ${view.n}`
          : `n = ${view.n}`;
        if (titleEl) {
          titleEl.textContent = `Harga Aktual vs Prediksi Holdout — ${modelName} (${scopeLabel})`;
        }
        if (residualTitleEl) {
          residualTitleEl.textContent = `Residual Plot Holdout — ${modelName} (${scopeLabel})`;
        }
      }

      Plotly.react('plotActualVsPred', scatterTraces, baseDarkLayout({
        xaxis: { title: 'Harga Aktual Holdout (Rp/Bln)', tickprefix: 'Rp ', tickformat: ',.0f', gridcolor: '#e2e8f0' },
        yaxis: { title: view ? `Prediksi ${modelName} (Rp/Bln)` : 'Harga Prediksi Holdout (Rp/Bln)', tickprefix: 'Rp ', tickformat: ',.0f', gridcolor: '#e2e8f0' }
      }), PLOTLY_CONFIG);

      Plotly.react('plotResidualHoldout', residualTraces, baseDarkLayout({
        xaxis: { title: view ? `Prediksi ${modelName} (Rp/Bln)` : 'Harga Prediksi Holdout (Rp/Bln)', tickprefix: 'Rp ', tickformat: ',.0f', gridcolor: '#e2e8f0' },
        yaxis: { title: 'Residual (Aktual - Prediksi, Rp/Bln)', tickprefix: 'Rp ', tickformat: ',.0f', gridcolor: '#e2e8f0' }
      }), PLOTLY_CONFIG);

      if (errorTbody) {
        if (!view) {
          errorTbody.innerHTML = '';
        } else if (view.mode === 'aggregate_public') {
          errorTbody.innerHTML = view.bins.map(b => `
            <tr>
              <td class="font-medium text-white">${esc(b.bin_label)}</td>
              <td>${b.n}</td>
              <td>${fmtRp(b.actual_mean_rp)}</td>
              <td>${fmtRp(b.predicted_mean_rp)}</td>
              <td class="${b.residual_mean_rp >= 0 ? 'text-amber-300' : 'text-rose-400'} font-semibold">${b.residual_mean_rp >= 0 ? '+' : ''}${fmtRp(b.residual_mean_rp)}</td>
              <td>${fmtRp(b.abs_error_mean_rp)}</td>
            </tr>
          `).join('');
        } else {
          errorTbody.innerHTML = view.worst.map(r => `
            <tr>
              <td class="font-mono text-white">${esc(r.case)}</td>
              <td>1</td>
              <td>${fmtRp(r.actual_rp)}</td>
              <td>${fmtRp(r.predicted_rp)}</td>
              <td class="${r.residual_rp >= 0 ? 'text-amber-300' : 'text-rose-400'} font-semibold">${r.residual_rp >= 0 ? '+' : ''}${fmtRp(r.residual_rp)}</td>
              <td>${fmtRp(Math.abs(r.residual_rp))}</td>
            </tr>
          `).join('');
        }
      }
    }

    function renderTab10() {
      const schema = APP_PAYLOAD.star_schema || {};
      const cardsEl = document.getElementById('starSchemaCards');
      cardsEl.innerHTML = Object.entries(schema).map(([tbl, info]) => `
        <div class="kpi-card">
          <div class="text-xs text-blue-400 font-mono">${tbl}</div>
          <div class="text-xl font-bold text-white mt-1">${info.count} Baris</div>
          <div class="text-[11px] text-slate-400 mt-1">${info.columns.length} Kolom Atribut</div>
        </div>
      `).join('');
      const quality = APP_PAYLOAD.survey_eda?.quality;
      const flow = document.getElementById('warehouseEtlCounts');
      flow.replaceChildren();
      for (const [label, value] of [
        ['Survei mentah', quality?.raw_rows], ['Staging', quality?.staging_rows],
        ['Accepted / warehouse', quality?.accepted_rows], ['Model-ready', quality?.model_ready]
      ]) {
        const row = document.createElement('li');
        row.textContent = `${label} · ${Number.isSafeInteger(value) ? formatKpiCount(value) : '—'} observasi`;
        flow.append(row);
      }
      document.getElementById('warehouseExport').classList.toggle('hidden', publicDashboard());
      loadDwTablePreview();
    }

    async function loadDwTablePreview() {
      const tbl = document.getElementById('selectDwTable').value;
      let cols = [], rows = [];

      try {
        const res = await TobaKostApi.warehouse(tbl);
        if (res.ok) {
          const data = await res.json();
          cols = data.columns;
          rows = data.rows;
        }
      } catch (e) {}

      if (!cols.length && APP_PAYLOAD.star_schema && APP_PAYLOAD.star_schema[tbl]) {
        cols = APP_PAYLOAD.star_schema[tbl].columns;
        rows = APP_PAYLOAD.star_schema[tbl].rows;
      }

      if (publicDashboard() && cols.length) {
        const describeColumn = (colName) => {
          if (colName.startsWith('id_') || colName === 'kode_unit_kos') return { role: 'Kunci / Identitas', desc: 'Kunci primer/asing penghubung tabel fakta & dimensi', access: 'Metadata skema (nilai unit privat)' };
          if (colName.includes('nama') || colName.includes('alamat') || colName.includes('desa')) return { role: 'Identitas Lokasi/Unit', desc: 'Atribut identitas responden survei', access: 'Privat (tidak ditayangkan per unit)' };
          if (colName.includes('harga') || colName.includes('tarif')) return { role: 'Ukuran Tarif (Fact)', desc: 'Tarif sewa bulanan ternormalisasi (target ML)', access: 'Agregat publik (bulat Rp5.000, n ≥ 10)' };
          if (colName.includes('jarak') || colName.includes('aksesibilitas')) return { role: 'Aksesibilitas', desc: 'Jarak ke fasilitas umum atau indeks aksesibilitas', access: 'Agregat korelasi & kelas jarak publik' };
          if (colName.includes('accepted') || colName.includes('model_ready') || colName.includes('anomaly')) return { role: 'Quality Gate ETL', desc: 'Penanda validasi kualitas data & seleksi 523 model-ready', access: 'Ringkasan audit kualitas publik' };
          return { role: 'Atribut Dimensi / Fitur', desc: 'Variabel spesifikasi kamar, fasilitas, kontrak, atau aturan kos', access: 'Agregat & input model ML publik' };
        };
        document.querySelector('#tableDwPreview thead').innerHTML =
          '<tr><th>Nama Kolom SQLite</th><th>Peran Star Schema</th><th>Deskripsi</th><th>Kebijakan Akses Publik</th></tr>';
        const previewBody = document.querySelector('#tableDwPreview tbody');
        previewBody.innerHTML = cols.map(c => {
          const meta = describeColumn(c);
          return `<tr>
            <td class="font-mono text-xs font-semibold">${c}</td>
            <td class="text-xs">${meta.role}</td>
            <td class="text-xs">${meta.desc}</td>
            <td class="text-xs text-emerald-700">${meta.access}</td>
          </tr>`;
        }).join('');
        refreshTableControls();
        return;
      }

      document.querySelector('#tableDwPreview thead').innerHTML = `<tr>${cols.map(c => `<th>${c}</th>`).join('')}</tr>`;
      const previewBody = document.querySelector('#tableDwPreview tbody');
      previewBody.innerHTML = rows.map(r =>
        `<tr>${cols.map(c => `<td>${r[c] !== null && r[c] !== undefined ? r[c] : ''}</td>`).join('')}</tr>`
      ).join('');
      refreshTableControls();
    }

    async function submitNewKosToDatabase() {
      const body = {
        nama_kost: document.getElementById('newNamaKos').value || 'Kost Baru Toba',
        kecamatan: document.getElementById('newKecamatan').value,
        desa_kelurahan: document.getElementById('newDesa').value || 'Sitoluama',
        harga_bulanan_norm: Number(document.getElementById('newHarga').value || 750000),
        jarak_ke_kampus_kantor_sekolah_terdekat_km: Number(document.getElementById('newJarakKampus').value || 0.7),
        km_dalam: document.getElementById('newKmDalam').checked ? 1 : 0,
        is_wifi: document.getElementById('newWifi').checked ? 1 : 0,
        is_ac: document.getElementById('newAc').checked ? 1 : 0
      };

      const msgEl = document.getElementById('insertMsg');
      try {
        const res = await TobaKostApi.createKos(body);
        if (res.ok) {
          const out = await res.json();
          msgEl.textContent = out.message;
          await syncWithBackendApi();
          return;
        }
      } catch (e) {}
      msgEl.textContent = 'Pastikan server.py sedang berjalan (python server.py) untuk menyimpan ke SQLite.';
    }

    function exportFilteredCsv() {
      if (!FILTERED_RECORDS.length) return;
      const cols = Object.keys(FILTERED_RECORDS[0]);
      const csvRows = [
        cols.join(','),
        ...FILTERED_RECORDS.map(r => cols.map(c => `"${String(r[c] ?? '').replace(/"/g, '""')}"`).join(','))
      ];
      const blob = new Blob([csvRows.join('\n')], { type: 'text/csv;charset=utf-8;' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'tobakost_analytics_export.csv';
      a.click();
    }

    function setupTableControls() {
      document.querySelectorAll('table').forEach(table => {
        if (table.id === 'tablePublicFinder' || table.id === 'tablePublicAreaFinder' || TABLE_STATES.has(table) || !table.tBodies.length) return;
        const state = { query: '', page: 1, pageSize: 10, sortColumn: -1, sortDirection: 1 };
        TABLE_STATES.set(table, state);

        const toolbar = document.createElement('div');
        toolbar.className = 'table-toolbar';
        const search = document.createElement('input');
        search.type = 'search';
        search.placeholder = 'Cari di tabel...';
        search.setAttribute('aria-label', 'Cari pada tabel');
        search.addEventListener('input', () => {
          state.query = search.value.trim().toLocaleLowerCase('id');
          state.page = 1;
          renderTablePage(table);
        });

        const pageSize = document.createElement('select');
        pageSize.setAttribute('aria-label', 'Jumlah baris per halaman');
        [10, 25, 50].forEach(size => {
          const option = document.createElement('option');
          option.value = String(size);
          option.textContent = `${size} baris`;
          pageSize.append(option);
        });
        pageSize.addEventListener('change', () => {
          state.pageSize = Number(pageSize.value);
          state.page = 1;
          renderTablePage(table);
        });
        const hint = document.createElement('span');
        hint.textContent = 'Klik judul kolom untuk mengurutkan';
        toolbar.append(search, pageSize, hint);

        const pager = document.createElement('div');
        pager.className = 'table-pager';
        const summary = document.createElement('span');
        const actions = document.createElement('div');
        actions.className = 'flex items-center gap-2';
        const previous = document.createElement('button');
        previous.type = 'button';
        previous.textContent = 'Sebelumnya';
        previous.addEventListener('click', () => {
          state.page -= 1;
          renderTablePage(table);
        });
        const next = document.createElement('button');
        next.type = 'button';
        next.textContent = 'Berikutnya';
        next.addEventListener('click', () => {
          state.page += 1;
          renderTablePage(table);
        });
        actions.append(previous, next);
        pager.append(summary, actions);

        const scrollContainer = table.parentElement;
        const card = scrollContainer && scrollContainer.parentElement;
        if (!card) return;
        card.insertBefore(toolbar, scrollContainer);
        card.insertBefore(pager, scrollContainer.nextSibling);
        state.summary = summary;
        state.previous = previous;
        state.next = next;
        table.addEventListener('click', event => {
          const header = event.target.closest('th');
          if (!header || !table.tHead || !table.tHead.contains(header)) return;
          const column = Array.from(header.parentElement.cells).indexOf(header);
          if (state.sortColumn === column) state.sortDirection *= -1;
          else {
            state.sortColumn = column;
            state.sortDirection = 1;
          }
          state.page = 1;
          renderTablePage(table);
        });
        renderTablePage(table);
      });
    }

    function renderTablePage(table) {
      const state = TABLE_STATES.get(table);
      if (!state || !table.tBodies.length) return;
      const tbody = table.tBodies[0];
      const rows = Array.from(tbody.rows);
      if (state.sortColumn >= 0) {
        rows.sort((a, b) => {
          const left = a.cells[state.sortColumn]?.textContent.trim() || '';
          const right = b.cells[state.sortColumn]?.textContent.trim() || '';
          return left.localeCompare(right, 'id', { numeric: true, sensitivity: 'base' }) * state.sortDirection;
        });
        rows.forEach(row => tbody.append(row));
      }
      const matching = rows.filter(row => row.textContent.toLocaleLowerCase('id').includes(state.query));
      const pages = Math.max(1, Math.ceil(matching.length / state.pageSize));
      state.page = Math.min(Math.max(1, state.page), pages);
      const start = (state.page - 1) * state.pageSize;
      const visible = new Set(matching.slice(start, start + state.pageSize));
      rows.forEach(row => { row.hidden = !visible.has(row); });
      if (state.summary) state.summary.textContent = matching.length
        ? `Menampilkan ${start + 1}–${Math.min(start + state.pageSize, matching.length)} dari ${matching.length} baris`
        : 'Tidak ada baris yang cocok';
      if (state.previous) state.previous.disabled = state.page <= 1;
      if (state.next) state.next.disabled = state.page >= pages;
    }

    function refreshTableControls() {
      setupTableControls();
      document.querySelectorAll('table').forEach(table => {
        const state = TABLE_STATES.get(table);
        if (state) {
          state.page = 1;
          renderTablePage(table);
        }
      });
    }

    const TABLE_STATES = new WeakMap();

    window.addEventListener('DOMContentLoaded', () => {
      setIssue44DataAvailability(false, 'Analisis Issue #44 menunggu verifikasi dataset accepted aktif dari API.');
      setDataSourceStatus('API warehouse · memuat', 'Menunggu API warehouse aktif · snapshot legacy tidak digunakan', 'Memeriksa API warehouse aktif. Snapshot HTML lama tidak digunakan sebagai data analisis.', 'offline');
      try {
        if (localStorage.getItem('tobakost-sidebar-collapsed') === '1') document.body.classList.add('sidebar-collapsed');
      } catch (e) {
        console.warn('Preferensi sidebar tidak dapat dibaca.', e);
      }
      setupTableControls();
      populateGlobalFilterOptions();
      applyGlobalFilter();
      runPredictionCalculator();
      syncWithBackendApi();
      loadCapabilities();
    });
