@echo off
cd /d "%~dp0"
echo ===============================================================
echo   Menjalankan TobaKost Analytics & ML (Arsitektur Paket A)
echo   Backend: Python REST API + SQLite Star Schema Data Warehouse
echo   Frontend: HTML + CSS + JavaScript modular + Plotly.js + Leaflet.js
echo ===============================================================
if exist "models\registry\model_manifest.json" if exist "models\best_rf_model.pkl" goto start_server
echo Model ML belum tersedia. Melatih model dari warehouse lokal...
python models\train_models.py
if errorlevel 1 (
  echo.
  echo Pelatihan model gagal. Pastikan dependency terpasang dan warehouse tersedia:
  echo python -m pip install -r requirements.txt
  pause
  exit /b 1
)
:start_server
python server.py
if errorlevel 1 (
  echo.
  echo Server gagal dijalankan. Pastikan dependency terpasang:
  echo python -m pip install -r requirements.txt
)
pause
