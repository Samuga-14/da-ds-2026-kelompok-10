# Issue #112 — Training Final Grouped Split (418 Train / 105 Holdout)

## Protokol Evaluasi
- **Unit split:** `property_group` (`nama_kost`, `kecamatan`, `desa_kelurahan`), direproduksi identik dari `data/split_ids_ablation.csv`.
- **Imputasi jarak:** median kecamatan pada fold latih lalu fallback median global fold latih (`models/grouped_evaluation.py`).
- **Fitur produksi:** 21 fitur (`models/features.py:FEATURE_COLS`).
- **Seleksi model:** minimum mean 5-fold training CV MAE (`minimum_mean_training_cv_mae`), tanpa menyentuh holdout selama tuning.
- **Lingkungan:** `scikit-learn 1.9.1`, `numpy 2.5.5`, `pandas 3.1.2`.
- **Batasan:** Kohort primer `523` disaring dengan ambang IQR survei historis (audit #132); sensitivitas `544` tanpa filter IQR harga global dilaporkan terpisah. Seluruh observasi berasal dari periode survei yang sama dan identitas properti menggunakan proksi nama + kecamatan + desa.

## Kohort Primer (`cohort-523`: 418 Train / 105 Holdout)
Model terpilih berdasarkan CV MAE: **`Gradient Boosting (Tuned)`**.

| Model | 5-Fold CV MAE (Rp) | Holdout MAE (Rp) | Holdout RMSE (Rp) | Holdout MAPE (%) | Holdout R² |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Linear Regression (Baseline) | 88.253 | 84.659 | 110.174 | 13,08 | 0,5400 |
| Ridge Regression (L2 Tuned) | 88.225 | 84.626 | 110.057 | 13,06 | 0,5409 |
| Random Forest Regressor (Tuned) | 81.915 | 71.504 | 89.193 | 10,63 | 0,6985 |
| **Gradient Boosting (Tuned)** *(CV Winner)* | **80.621** | **74.756** | **92.338** | **11,22** | **0,6769** |

Artefak publikasi primer (digenerasi via `python models/train_models.py` atau `python -m models.grouped_release ... --publish`):
- Penunjuk rilis aktif: `models/registry/model_manifest.json` (diabaikan `.gitignore`; mencatat `release_id`, SHA-256, dan path aktif seluruh artefak)
- Folder artefak berversi (diabaikan `.gitignore`, ditunjuk oleh field pada manifest aktif):
  - `model_artifact` → `models/artifacts/releases/<release_id>/best_rf_model.pkl`
  - `metrics_artifact` → `models/artifacts/releases/<release_id>/metrics_summary.json`
  - `tuning_artifact` → `models/artifacts/releases/<release_id>/tuning_report.json`
  - `holdout_artifact` → `models/artifacts/releases/<release_id>/holdout_predictions.csv`
- Mirror ringkasan tracked: `models/tuning_report.json` (salinan ringkasan tuning dari rilis aktif untuk audit di repository; sumber kebenaran runtime tetap `models/registry/model_manifest.json`).

## Sensitivitas (`cohort-544`: 435 Train / 109 Holdout, `--include-price-outliers`)
Dilaporkan terpisah; tidak dipublikasikan sebagai artefak produksi primer.

| Model | 5-Fold CV MAE (Rp) | Holdout MAE (Rp) | Holdout RMSE (Rp) | Holdout MAPE (%) | Holdout R² |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Linear Regression (Baseline) | 90.403 | 94.788 | 123.841 | 17,70 | 0,5593 |
| Ridge Regression (L2 Tuned) | 90.234 | 94.960 | 123.720 | 17,73 | 0,5602 |
| Random Forest Regressor (Tuned) | 86.491 | 93.039 | 132.418 | 17,98 | 0,4962 |
| **Gradient Boosting (Tuned)** *(CV Winner)* | **83.408** | **93.683** | **134.393** | **17,91** | **0,4810** |
