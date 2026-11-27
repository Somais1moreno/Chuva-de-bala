@echo off
setlocal
cd /d "%~dp0"

if not "%OS%"=="Windows_NT" (
    echo Este script precisa ser executado no Windows.
    exit /b 1
)

if not exist ".venv-build\Scripts\python.exe" (
    py -3 -m venv .venv-build
    if errorlevel 1 exit /b 1
)

.venv-build\Scripts\python.exe -m pip install -r requirements-build.txt
if errorlevel 1 exit /b 1

.venv-build\Scripts\python.exe -m PyInstaller --noconfirm --clean ChuvaDeBalas.spec
if errorlevel 1 exit /b 1

powershell -NoProfile -Command "Compress-Archive -Path 'dist\ChuvaDeBalas' -DestinationPath 'ChuvaDeBalas-Windows.zip' -Force"
if errorlevel 1 exit /b 1

echo Build pronta: ChuvaDeBalas-Windows.zip
