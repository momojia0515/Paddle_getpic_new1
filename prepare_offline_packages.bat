@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul

echo ========================================
echo 準備離線安裝包（GPU 版，CUDA 11.8）
echo ========================================
echo.

REM 可依需要修改 Python 執行路徑
set "PYTHON=python"
set "PKG_DIR=packages"

REM 建立儲存目錄
if not exist "%PKG_DIR%" (
    mkdir "%PKG_DIR%"
)

echo [1/3] 升級 pip...
%PYTHON% -m pip install -U pip
if errorlevel 1 (
    echo 升級 pip 失敗，請檢查 Python/網路設定。
    exit /b 1
)

echo.
echo [2/3] 下載 PaddlePaddle GPU (CUDA 11.8)...
%PYTHON% -m pip download paddlepaddle-gpu==2.6.0.post118 ^
    -f https://www.paddlepaddle.org.cn/whl/windows/mkl/avx/stable.html ^
    -d "%PKG_DIR%"
if errorlevel 1 (
    echo 下載 PaddlePaddle GPU 失敗，請檢查網路或版本。
    exit /b 1
)

echo.
echo [3/3] 下載其餘套件（含 torch/cu118）...
%PYTHON% -m pip download -r requirements_gpu_offline.txt ^
    --extra-index-url https://download.pytorch.org/whl/cu118 ^
    -d "%PKG_DIR%"
if errorlevel 1 (
    echo 下載套件失敗，請檢查網路或 requirements_gpu_offline.txt。
    exit /b 1
)

echo.
echo 完成！所有 whl 檔已放在 "%PKG_DIR%" 內。
echo 請將專案與 "%PKG_DIR%" 一併複製到目標機，並執行 install_offline_from_packages.bat。
echo.
pause

