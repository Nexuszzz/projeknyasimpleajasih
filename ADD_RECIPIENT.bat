@echo off
echo ========================================
echo ADD WHATSAPP RECIPIENT
echo ========================================
echo.

REM Check if WhatsApp server is running
curl.exe -s http://localhost:3001/api/whatsapp/status >nul 2>&1
if errorlevel 1 (
    echo ERROR: WhatsApp server is NOT running!
    echo.
    echo Please start WhatsApp server first:
    echo    cd d:\webdevprojek\IotCobwengdev
    echo    start-whatsapp-server.bat
    echo.
    pause
    exit /b 1
)

echo WhatsApp server is running...
echo.

set /p PHONE_NUMBER="Enter phone number (format: 628xxx): "
set /p NAME="Enter recipient name: "

if "%PHONE_NUMBER%"=="" (
    echo ERROR: Phone number cannot be empty!
    pause
    exit /b 1
)

if "%NAME%"=="" (
    echo ERROR: Name cannot be empty!
    pause
    exit /b 1
)

echo.
echo Adding recipient...
echo Phone: %PHONE_NUMBER%
echo Name: %NAME%
echo.

REM Add recipient using curl
curl.exe -X POST http://localhost:3001/api/whatsapp/recipients ^
  -H "Content-Type: application/json" ^
  -d "{\"phoneNumber\": \"%PHONE_NUMBER%\", \"name\": \"%NAME%\"}"

echo.
echo.
echo ========================================
echo Verifying recipients list...
echo ========================================
echo.

curl.exe -s http://localhost:3001/api/whatsapp/recipients

echo.
echo.
echo Done!
echo.
pause
