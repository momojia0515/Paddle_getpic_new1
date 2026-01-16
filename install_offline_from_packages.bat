@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul

echo ========================================
echo 離線安裝（GPU 版，CUDA 11.8）
echo ========================================
echo.

REM 可依需要修改 Python 執行路徑
set "PYTHON=python"
set "PKG_DIR=packages"

if not exist "%PKG_DIR%" (
    echo 錯誤：找不到 "%PKG_DIR%" 資料夾。請先在有網路的機器執行 prepare_offline_packages.bat。
    pause
    exit /b 1
)

echo 建議先確認已安裝：
echo 1) NVIDIA 顯示卡驅動（支援 CUDA 11.8）
echo 2) 可選：CUDA 11.8 Runtime（如已有對應驅動，可略）
echo 3) Visual C++ Redistributable (2015-2022)
echo.
pause

echo [1/2] 安裝 PaddlePaddle GPU...
%PYTHON% -m pip install --no-index --find-links="%PKG_DIR%" paddlepaddle-gpu==2.6.0.post118
if errorlevel 1 (
    echo 安裝 PaddlePaddle GPU 失敗，請檢查 "%PKG_DIR%" 是否完整。
    pause
    exit /b 1
)

echo.
echo [2/2] 安裝其餘套件...
%PYTHON% -m pip install --no-index --find-links="%PKG_DIR%" -r requirements_gpu_offline.txt
if errorlevel 1 (
    echo 安裝套件失敗，請檢查 "%PKG_DIR%" 是否完整。
    pause
    exit /b 1
)

echo.
echo 安裝完成！可啟動虛擬環境後執行 run_app.bat 或 python app.py。
echo.
pause

