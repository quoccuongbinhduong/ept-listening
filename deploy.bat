@echo off
chcp 65001 >nul
echo ===================================================
echo   EPT LISTENING - PUSH TO GITHUB (quoccuongbinhduong)
echo ===================================================
echo.
cd /d D:\EPT\Listening
git add -A
git commit -m "feat: add 500-question Hear-to-Choose trigger badges, 7+ formula panel, and full-size zoomable Part 1 photos" 2>nul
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
