@echo off
REM Start Invictus Gate p3.0 (laptop + phone). Double-click this file.
REM Python runs here, on the laptop. The browser opens the gate workbench.

cd /d "%~dp0"

python -c "import cryptography" 2>nul
if errorlevel 1 (
  echo Installing the one dependency: cryptography
  python -m pip install -r requirements.txt
  if errorlevel 1 goto :failed
)

if not exist "keys\keyring.json" (
  echo First run: making the signing keys in keys\keyring.json
  python -m app.keyring init --dir keys
  if errorlevel 1 goto :failed
)

for /f "delims=" %%i in ('python -c "import socket;s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM);s.connect(('8.8.8.8',80));print(s.getsockname()[0])" 2^>nul') do set LAN=%%i
if "%LAN%"=="" set LAN=127.0.0.1

echo.
echo   Invictus Gate p3.0 - Ready to Use:
echo     http://%LAN%:8088/app/gate.html       complete v8.1 adjudication workbench
echo     http://%LAN%:8088/app                 mobile sampler page
echo     http://%LAN%:8088/app/pipeline.html   9-stage developer console
echo.
echo Keep this window open. Press Ctrl+C to stop.

python -m app --port 8088 --host %LAN% --keyring "keys\keyring.json"
goto :end

:failed
echo Setup failed. Check that Python 3 is installed, then run:
echo   python -m pip install -r requirements.txt

:end
pause
