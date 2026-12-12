/* #111: pure helpers, integrate in renderTab9 after API supplies evaluation. */
(function (root) {
  'use strict';

  function evaluationView(payload, model) {
    const e = payload && payload.evaluation;
    if (!e || e.scope !== 'holdout_only' || !e.by_model) return null;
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
    const vals = rows.flatMap(r => [r.actual_rp, r.predicted_rp]);
    const lo = Math.min(...vals);
    const hi = Math.max(...vals);
    return {
      name,
      n: rows.length,
      traces: [
        {
          x: rows.map(r => r.actual_rp),
          y: rows.map(r => r.predicted_rp),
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
      residualTrace: {
        x: rows.map(r => r.predicted_rp),
        y: rows.map(r => r.residual_rp),
        mode: 'markers',
        type: 'scatter'
      },
      worst: [...rows]
        .sort((a, b) => Math.abs(b.residual_rp) - Math.abs(a.residual_rp))
        .slice(0, 8)
    };
  }

  const api = { evaluationView };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.TobaKostEvaluation = api;
})(typeof globalThis === 'undefined' ? this : globalThis);
