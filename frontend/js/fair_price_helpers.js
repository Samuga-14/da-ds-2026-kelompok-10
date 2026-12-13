/* #39: consume API fair-price category, color, and recommendation reason directly.
 * Never reclassify locally using Rp40.000 or an unrounded browser threshold.
 */
(function (root) {
  'use strict';

  const COLOR_STYLES = {
    emerald: {
      textClass: 'text-xs mt-1 text-emerald-400 font-semibold',
      boxClass: 'p-3.5 rounded-lg border border-emerald-700 bg-emerald-950/60 text-emerald-200 text-sm'
    },
    blue: {
      textClass: 'text-xs mt-1 text-blue-400 font-semibold',
      boxClass: 'p-3.5 rounded-lg border border-blue-800 bg-blue-950/60 text-blue-200 text-sm'
    },
    rose: {
      textClass: 'text-xs mt-1 text-rose-400 font-semibold',
      boxClass: 'p-3.5 rounded-lg border border-rose-700 bg-rose-950/60 text-rose-200 text-sm'
    }
  };

  const CATEGORY_TO_COLOR = {
    murah: 'emerald',
    wajar: 'blue',
    mahal: 'rose'
  };

  function fairPriceView(response) {
    const f = response && response.fair_price_evaluation;
    if (
      !f ||
      !['murah', 'wajar', 'mahal'].includes(f.kategori_harga) ||
      ![f.selisih_rp, f.selisih_persen, f.threshold_persen].every(Number.isFinite) ||
      typeof f.alasan_rekomendasi !== 'string'
    ) {
      return null;
    }

    const color = COLOR_STYLES[f.warna_indikator]
      ? f.warna_indikator
      : CATEGORY_TO_COLOR[f.kategori_harga];
    const styles = COLOR_STYLES[color] || COLOR_STYLES.blue;
    const referencePrice = Number.isFinite(Number(f.reference_monthly_rp))
      ? Number(f.reference_monthly_rp)
      : Number.isFinite(Number(f.predicted_monthly_rp))
        ? Number(f.predicted_monthly_rp)
        : null;

    return {
      category: f.kategori_harga,
      status: String(f.status_kewajaran || f.kategori_harga),
      reason: f.alasan_rekomendasi,
      delta: f.selisih_rp,
      percent: f.selisih_persen,
      threshold: f.threshold_persen,
      color,
      textClass: styles.textClass,
      boxClass: styles.boxClass,
      referenceModel: f.reference_model || response.reference_algorithm || null,
      referencePrice
    };
  }

  const api = { fairPriceView, COLOR_STYLES };
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
  } else {
    root.TobaKostFairPrice = api;
  }
})(typeof globalThis === 'undefined' ? this : globalThis);
