/* #111: pure helpers for Tab 9 holdout evaluation.
 * Supports privacy-safe public aggregates (k-anonymous bins, n >= 5)
 * and authorized individual holdout payloads without falling back to warehouse rows.
 */
(function (root) {
  'use strict';

  function buildAggregateView(e, model) {
    const aggMap = e.aggregates_by_model;
    if (!aggMap || typeof aggMap !== 'object') return null;
    const name = model || e.best_algorithm;
    const entry = aggMap[name];
    if (!entry || !Array.isArray(entry.actual_vs_pred_bins) || !entry.actual_vs_pred_bins.length) {
      return null;
    }
    const minBinSize = Number.isInteger(e.min_bin_size) && e.min_bin_size > 0 ? e.min_bin_size : 10;
    const bins = entry.actual_vs_pred_bins;
    const totalN = bins.reduce((sum, b) => sum + (Number.isInteger(b.n) ? b.n : 0), 0);
    if (totalN !== e.n_test) return null;
    if (
      bins.some(
        b =>
          typeof b.bin_label !== 'string' ||
          !Number.isInteger(b.n) ||
          b.n < minBinSize ||
          ![
            b.actual_mean_rp,
            b.predicted_mean_rp,
            b.residual_mean_rp,
            b.abs_error_mean_rp
          ].every(Number.isFinite)
      )
    ) {
      return null;
    }

    const actualMeans = bins.map(b => b.actual_mean_rp);
    const predMeans = bins.map(b => b.predicted_mean_rp);
    const residualMeans = bins.map(b => b.residual_mean_rp);
    const labels = bins.map(b => b.bin_label);
    const vals = [...actualMeans, ...predMeans];
    const lo = Math.min(...vals);
    const hi = Math.max(...vals);
    const predLo = Math.min(...predMeans);
    const predHi = Math.max(...predMeans);

    const residualTrace = {
      x: predMeans,
      y: residualMeans,
      text: labels,
      mode: 'markers',
      type: 'scatter',
      name: `Residual Rata-rata (${name})`
    };

    return {
      mode: 'aggregate_public',
      name,
      n: e.n_test,
      binCount: bins.length,
      minBinSize,
      traces: [
        {
          x: actualMeans,
          y: predMeans,
          text: labels,
          mode: 'markers',
          type: 'scatter',
          name: `${name} (Agregat Kelompok)`
        },
        {
          x: [lo, hi],
          y: [lo, hi],
          mode: 'lines',
          type: 'scatter',
          name: 'Ideal y = ŷ'
        }
      ],
      residualTrace,
      residualTraces: [
        residualTrace,
        {
          x: [predLo, predHi],
          y: [0, 0],
          mode: 'lines',
          type: 'scatter',
          name: 'Garis Nol (Residual = 0)'
        }
      ],
      bins: [...bins].sort((a, b) => b.abs_error_mean_rp - a.abs_error_mean_rp),
      residualSummary: entry.residual_summary || null,
      worst: []
    };
  }

  function buildIndividualView(e, model) {
    if (!e.by_model || typeof e.by_model !== 'object') return null;
    const name = model || e.best_algorithm;
    const rows = e.by_model[name];
    if (!Array.isArray(rows) || rows.length !== e.n_test || !rows.length) return null;
    if (
      new Set(rows.map(r => r.case)).size !== rows.length ||
      rows.some(
        r =>
          typeof r.case !== 'string' ||
          ![r.actual_rp, r.predicted_rp, r.residual_rp].every(Number.isFinite) ||
          Math.abs(r.actual_rp - r.predicted_rp - r.residual_rp) > 0.02
      )
    ) {
      return null;
    }
    const actuals = rows.map(r => r.actual_rp);
    const preds = rows.map(r => r.predicted_rp);
    const residuals = rows.map(r => r.residual_rp);
    const vals = [...actuals, ...preds];
    const lo = Math.min(...vals);
    const hi = Math.max(...vals);
    const predLo = Math.min(...preds);
    const predHi = Math.max(...preds);

    const residualTrace = {
      x: preds,
      y: residuals,
      text: rows.map(r => r.case),
      mode: 'markers',
      type: 'scatter',
      name: `Residual (${name})`
    };

    return {
      mode: 'individual_authorized',
      name,
      n: rows.length,
      traces: [
        {
          x: actuals,
          y: preds,
          text: rows.map(r => r.case),
          mode: 'markers',
          type: 'scatter',
          name
        },
        {
          x: [lo, hi],
          y: [lo, hi],
          mode: 'lines',
          type: 'scatter',
          name: 'Ideal y = ŷ'
        }
      ],
      residualTrace,
      residualTraces: [
        residualTrace,
        {
          x: [predLo, predHi],
          y: [0, 0],
          mode: 'lines',
          type: 'scatter',
          name: 'Garis Nol (Residual = 0)'
        }
      ],
      bins: [],
      residualSummary: null,
      worst: [...rows]
        .sort((a, b) => Math.abs(b.residual_rp) - Math.abs(a.residual_rp))
        .slice(0, 8)
    };
  }

  function evaluationView(payload, model) {
    const e = payload && payload.evaluation;
    if (!e || e.scope !== 'holdout_only') return null;
    if (e.aggregates_by_model && (!e.by_model || e.privacy_mode === 'aggregate_public')) {
      return buildAggregateView(e, model);
    }
    return buildIndividualView(e, model);
  }

  const api = { evaluationView };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.TobaKostEvaluation = api;
})(typeof globalThis === 'undefined' ? this : globalThis);
