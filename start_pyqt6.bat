@echo off
REM 启动 Errbot PyQt6 后端
set ERRBOT_DATA_DIR=errbot-data
python -m errbot --config %ERRBOT_DATA_DIR%\config_pyqt6.py
pause