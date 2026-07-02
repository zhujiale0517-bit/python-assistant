@echo off
cd /d "%~dp0flask-api"
call venv\Scripts\activate.bat
echo.
echo ==================================
echo   后端已启动: http://127.0.0.1:8000
echo   健康检查: http://127.0.0.1:8000/api/health
echo ==================================
echo.
python app.py
pause
