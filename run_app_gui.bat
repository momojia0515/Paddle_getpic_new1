@echo off
chcp 65001 >nul
echo ========================================
echo 啟動 PaddleOCR GUI 應用程式
echo ========================================
echo.

if not exist venv (
    echo 錯誤：虛擬環境不存在！
    echo.
    echo 請先運行 setup_python311.bat 設置環境
    echo.
    pause
    exit /b 1
)

echo 正在啟動虛擬環境...
call venv\Scripts\activate.bat

echo.
echo 正在啟動 GUI 應用程式...
echo 首次運行時，PaddleOCR 會自動下載模型，請稍候...
echo.
python app_gui.py

pause

