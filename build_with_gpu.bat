@echo off
chcp 65001 >nul
setlocal enabledelayedexpansion

REM 獲取腳本所在目錄
set "SCRIPT_DIR=%~dp0"
cd /d "%SCRIPT_DIR%"

echo ========================================
echo 使用 GPU 版本打包 OCR_GUI
echo ========================================
echo.

REM 檢查虛擬環境
if not exist "venv" (
    echo [錯誤] 找不到虛擬環境 venv
    echo 請先創建虛擬環境：python -m venv venv
    pause
    exit /b 1
)

REM 設置虛擬環境路徑
set "VENV_PYTHON=%SCRIPT_DIR%venv\Scripts\python.exe"

REM 步驟 1：準備 GPU 環境
echo [步驟 1/3] 準備 GPU 版本環境...
call prepare_gpu_build.bat --no-pause
if errorlevel 1 (
    echo.
    echo [錯誤] 環境準備失敗
    pause
    exit /b 1
)

echo.
echo [步驟 2/3] 使用 PyInstaller 打包...
"%VENV_PYTHON%" -m PyInstaller app_gui.spec --clean

if errorlevel 1 (
    echo.
    echo [錯誤] 打包失敗
    pause
    exit /b 1
)

echo.
echo [步驟 3/3] 驗證打包結果...
if exist "dist\OCR_GUI.exe" (
    echo ✓ 打包成功：dist\OCR_GUI.exe
    echo.
    echo 文件信息：
    dir dist\OCR_GUI.exe
    echo.
    echo ========================================
    echo ✓ 打包完成！
    echo ========================================
    echo.
    echo 此 exe 文件支持：
    echo - 自動檢測 GPU，有 GPU 時使用 GPU 加速
    echo - 沒有 GPU 時自動回退到 CPU 運行
    echo - 一個可攜包適用所有電腦
    echo.
) else (
    echo [錯誤] 找不到打包結果：dist\OCR_GUI.exe
    pause
    exit /b 1
)

pause
