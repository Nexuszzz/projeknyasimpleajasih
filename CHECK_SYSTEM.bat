@echo off
echo ========================================
echo QUICK SYSTEM CHECK - Fire Detection
echo ========================================
echo.

REM Check 1: Proxy Server
echo [1/5] Checking Proxy Server (port 8080)...
curl.exe -s http://localhost:8080/health >nul 2>&1
if errorlevel 1 (
    echo    ❌ Proxy server NOT running!
    echo    FIX: Run start-proxy.bat
    set "PROXY_OK=0"
) else (
    echo    ✅ Proxy server is running
    set "PROXY_OK=1"
)
echo.

REM Check 2: WhatsApp Server
echo [2/5] Checking WhatsApp Server (port 3001)...
curl.exe -s http://localhost:3001/api/whatsapp/status >nul 2>&1
if errorlevel 1 (
    echo    ❌ WhatsApp server NOT running!
    echo    FIX: Run start-whatsapp-server.bat
    set "WA_OK=0"
) else (
    echo    ✅ WhatsApp server is running
    set "WA_OK=1"
)
echo.

REM Check 3: WhatsApp Connection Status
echo [3/5] Checking WhatsApp Connection...
curl.exe -s http://localhost:3001/api/whatsapp/status > %TEMP%\wa_status.json 2>nul
if errorlevel 1 (
    echo    ❌ Cannot connect to WhatsApp server!
    set "WA_CONNECTED=0"
) else (
    findstr /C:"\"connected\":true" %TEMP%\wa_status.json >nul 2>&1
    if errorlevel 1 (
        echo    ❌ WhatsApp NOT connected!
        echo    FIX: Scan QR code or use pairing code
        set "WA_CONNECTED=0"
    ) else (
        echo    ✅ WhatsApp is connected
        set "WA_CONNECTED=1"
    )
)
del %TEMP%\wa_status.json >nul 2>&1
echo.

REM Check 4: Recipients
echo [4/5] Checking Recipients...
curl.exe -s http://localhost:3001/api/whatsapp/recipients > %TEMP%\recipients.json 2>nul
if errorlevel 1 (
    echo    ❌ Cannot connect to WhatsApp server!
    echo    FIX: Start WhatsApp server first
    set "RECIPIENTS_OK=0"
) else (
    findstr /C:"phoneNumber" %TEMP%\recipients.json >nul 2>&1
    if errorlevel 1 (
        echo    ❌ No recipients configured!
        echo    FIX: Add recipients via API or dashboard
        set "RECIPIENTS_OK=0"
    ) else (
        echo    ✅ Recipients configured
        set "RECIPIENTS_OK=1"
    )
)
del %TEMP%\recipients.json >nul 2>&1
echo.

REM Check 5: Fire Detection Helper
echo [5/5] Checking WhatsApp Helper...
if exist "fire_whatsapp_helper.py" (
    echo    ✅ fire_whatsapp_helper.py found
    set "HELPER_OK=1"
) else (
    echo    ❌ fire_whatsapp_helper.py NOT found!
    echo    FIX: Copy file to zakaiot directory
    set "HELPER_OK=0"
)
echo.

REM Summary
echo ========================================
echo SUMMARY
echo ========================================
if "%PROXY_OK%"=="1" if "%WA_OK%"=="1" if "%WA_CONNECTED%"=="1" if "%RECIPIENTS_OK%"=="1" if "%HELPER_OK%"=="1" (
    echo ✅ ALL CHECKS PASSED!
    echo.
    echo You can now start fire detection:
    echo    python fire_detect_esp32_ultimate.py
    echo.
    echo Or use batch file:
    echo    START_FIRE_DETECTION_WHATSAPP.bat
) else (
    echo ❌ SOME CHECKS FAILED!
    echo.
    echo Please fix the issues above before starting fire detection.
    echo.
    echo Quick fixes:
    if not "%PROXY_OK%"=="1" echo    - Start proxy: cd d:\webdevprojek\IotCobwengdev ^&^& start-proxy.bat
    if not "%WA_OK%"=="1" echo    - Start WhatsApp: cd d:\webdevprojek\IotCobwengdev ^&^& start-whatsapp-server.bat
    if not "%WA_CONNECTED%"=="1" echo    - Connect WhatsApp: Use pairing code or QR scan
    if not "%RECIPIENTS_OK%"=="1" echo    - Add recipient: curl -X POST http://localhost:3001/api/whatsapp/recipients ...
    if not "%HELPER_OK%"=="1" echo    - Copy fire_whatsapp_helper.py to d:\zakaiot\
)
echo.
echo ========================================
echo.
pause
