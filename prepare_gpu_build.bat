@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

REM 獲取腳本所在目錄
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

echo ========================================
echo 準備 GPU 版本打包環境
echo ========================================
echo.

REM 檢查虛擬環境
if not exist "venv" (
    echo [錯誤] 找不到虛擬環境 venv
    echo 請先創建虛擬環境：python -m venv venv
    if not "%1"=="--no-pause" pause
    exit /b 1
)

REM 設置虛擬環境路徑
set "VENV_PYTHON=%SCRIPT_DIR%venv\Scripts\python.exe"

REM 驗證路徑
if not exist "%VENV_PYTHON%" (
    echo [錯誤] 找不到 Python 執行檔：%VENV_PYTHON%
    if not "%1"=="--no-pause" pause
    exit /b 1
)

echo [1/3] 檢查當前 PaddlePaddle 版本...
"%VENV_PYTHON%" check_paddle_version.py 2>nul
set CHECK_RESULT=%ERRORLEVEL%

if %CHECK_RESULT%==0 (
    echo.
    echo [2/3] [OK] 已確認安裝 GPU 版本，無需重新安裝
    echo [3/3] 可以開始打包
    echo.
    REM 如果是被其他腳本調用，不暫停直接退出
    if "%1"=="--no-pause" (
        exit /b 0
    )
    echo 執行打包命令：
    echo   "%VENV_PYTHON%" -m PyInstaller app_gui.spec --clean
    echo.
    pause
    exit /b 0
)

echo.
echo [2/3] 正在安裝 GPU 版本的 PaddlePaddle...
echo.

REM 卸載現有版本
echo 卸載現有版本...
"%VENV_PYTHON%" -m pip uninstall paddlepaddle paddlepaddle-gpu -y >nul 2>&1

REM 安裝 GPU 版本（CUDA 11.8）
REM PaddleOCR 3.3.2 需要 PaddlePaddle 3.0+
echo 安裝 GPU 版本（CUDA 11.8）...
echo PaddleOCR 3.3.2 需要 PaddlePaddle 3.0+，嘗試從官方 CUDA 11.8 源安裝...
"%VENV_PYTHON%" -m pip install paddlepaddle-gpu==3.0.0 -i https://www.paddlepaddle.org.cn/packages/stable/cu118/

if errorlevel 1 (
    echo.
    echo [警告] CUDA 11.8 源安裝失敗，嘗試 CUDA 12.6 源...
    "%VENV_PYTHON%" -m pip install paddlepaddle-gpu==3.0.0 -i https://www.paddlepaddle.org.cn/packages/stable/cu126/
)

if errorlevel 1 (
    echo.
    echo [警告] CUDA 12.6 源安裝失敗，嘗試通用穩定源...
    "%VENV_PYTHON%" -m pip install paddlepaddle-gpu==3.0.0 -i https://www.paddlepaddle.org.cn/packages/stable/
)

if errorlevel 1 (
    echo.
    echo [警告] 所有 3.0.0 源安裝失敗，嘗試 2.6.2（最新 2.x 版本）...
    echo 注意：2.6.2 可能與 PaddleOCR 3.3.2 不完全兼容，但可以嘗試使用
    "%VENV_PYTHON%" -m pip install paddlepaddle-gpu==2.6.2 -i https://pypi.tuna.tsinghua.edu.cn/simple
)

if errorlevel 1 (
    echo.
    echo [錯誤] GPU 版本安裝失敗
    echo.
    echo 可能的原因：
    echo 1. 沒有 CUDA 環境（但這不影響打包，GPU 版本可以在沒有 GPU 的電腦上運行）
    echo 2. 網路連接問題
    echo.
    echo 嘗試使用默認源安裝 2.6.2（最新可用版本）...
    "%VENV_PYTHON%" -m pip install paddlepaddle-gpu==2.6.2
    
    if errorlevel 1 (
        echo.
        echo [錯誤] 安裝失敗，請檢查網路連接或手動安裝
        if not "%1"=="--no-pause" pause
        exit /b 1
    )
)

echo.
echo [3/3] 驗證安裝...
"%VENV_PYTHON%" check_paddle_version.py 2>nul

if errorlevel 1 (
    echo.
    echo [警告] GPU 版本可能未正確安裝，但可以繼續打包
    echo 如果打包後無法使用 GPU，請檢查 CUDA 環境
    if not "%1"=="--no-pause" pause
    exit /b 1
)

echo.
echo ========================================
echo [OK] 準備完成！可以開始打包
echo ========================================
echo.
REM 如果是被其他腳本調用，不暫停直接退出
if "%1"=="--no-pause" (
    exit /b 0
)
echo 執行打包命令：
echo   "%VENV_PYTHON%" -m PyInstaller app_gui.spec --clean
echo.
pause
