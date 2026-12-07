@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    echo Falta el entorno .venv. Consulta las instrucciones de instalacion en README.md.
    pause
    exit /b 1
)
".venv\Scripts\python.exe" -c "import streamlit" >nul 2>&1
if errorlevel 1 (
    echo Streamlit no esta disponible en .venv. Instala los requisitos como indica README.md.
    pause
    exit /b 1
)
echo CapMetro Analytics: http://127.0.0.1:8501
echo Presiona Ctrl+C en esta ventana para detener el servidor.
".venv\Scripts\python.exe" -m streamlit run app.py --server.address 127.0.0.1 --server.headless false
if errorlevel 1 (
    echo Streamlit termino con un error. Revisa el mensaje anterior.
    pause
    exit /b 1
)
