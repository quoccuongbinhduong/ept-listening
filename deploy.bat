@echo off
chcp 65001 >nul
echo ===================================================
echo   EPT LISTENING - PUSH TO GITHUB (quoccuongbinhduong)
echo ===================================================
echo.
cd /d D:\EPT\Listening
git add -A
git commit -m "feat: add active recall quiz mode, 500-question mastery tracker, and clean trigger keywords" 2>nul
echo Dang day du lieu len https://github.com/quoccuongbinhduong/ept-listening ...
echo.
git push origin HEAD:main
if %errorlevel% neq 0 (
    echo.
    echo [LOI] Chua push duoc. Vui long kiem tra dang nhap GitHub.
    pause
    exit /b %errorlevel%
)
echo.
echo ===================================================
echo   DA CAP NHAT THANH CONG LEN GITHUB!
echo ===================================================
pause
