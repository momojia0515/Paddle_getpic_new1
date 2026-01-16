@echo off
chcp 65001 >nul
echo ========================================
echo Python 3.11/3.12 環境設置腳本
echo 用於安裝 PaddleOCR (DBNet + SVTR)
echo ========================================
echo.

echo 步驟 1: 檢查是否已安裝 Python 3.11 或 3.12
echo.

REM 檢查 Python 3.12
where python3.12 >nul 2>&1
if %errorlevel% equ 0 (
    echo 找到 Python 3.12
    set PYTHON_CMD=python3.12
    goto :found_python
)

REM 檢查 Python 3.11
where python3.11 >nul 2>&1
if %errorlevel% equ 0 (
    echo 找到 Python 3.11
    set PYTHON_CMD=python3.11
    goto :found_python
)

REM 檢查 py -3.12
py -3.12 --version >nul 2>&1
if %errorlevel% equ 0 (
    echo 找到 Python 3.12 (透過 py launcher)
    set PYTHON_CMD=py -3.12
    goto :found_python
)

REM 檢查 py -3.11
py -3.11 --version >nul 2>&1
if %errorlevel% equ 0 (
    echo 找到 Python 3.11 (透過 py launcher)
    set PYTHON_CMD=py -3.11
    goto :found_python
)

echo.
echo ========================================
echo 錯誤：未找到 Python 3.11 或 3.12
echo ========================================
echo.
echo 請先安裝 Python 3.11 或 3.12：
echo.
echo 1. 下載 Python 3.12（推薦）：
echo    https://www.python.org/downloads/release/python-3120/
echo.
echo 2. 或下載 Python 3.11：
echo    https://www.python.org/downloads/release/python-3110/
echo.
echo 3. 安裝時請勾選 "Add Python to PATH"
echo.
echo 4. 安裝完成後重新運行此腳本
echo.
pause
exit /b 1

:found_python
echo.
echo 使用 Python 版本：
%PYTHON_CMD% --version
echo.

echo 步驟 2: 創建虛擬環境
echo.
if exist venv (
    echo 虛擬環境已存在，是否要重新創建？(Y/N)
    set /p RECREATE=
    if /i "%RECREATE%"=="Y" (
        echo 刪除舊的虛擬環境...
        rmdir /s /q venv
    ) else (
        echo 使用現有的虛擬環境
        goto :activate_venv
    )
)

echo 正在創建虛擬環境...
%PYTHON_CMD% -m venv venv
if %errorlevel% neq 0 (
    echo 創建虛擬環境失敗！
    pause
    exit /b 1
)
echo 虛擬環境創建成功！
echo.

:activate_venv
echo 步驟 3: 啟動虛擬環境
call venv\Scripts\activate.bat
if %errorlevel% neq 0 (
    echo 啟動虛擬環境失敗！
    pause
    exit /b 1
)
echo 虛擬環境已啟動
echo.

echo 步驟 4: 升級 pip
python -m pip install --upgrade pip
echo.

echo 步驟 5: 安裝依賴套件
echo 使用清華大學鏡像源以提高下載速度...
echo.

echo 正在安裝 PaddlePaddle...
python -m pip install paddlepaddle -i https://pypi.tuna.tsinghua.edu.cn/simple
if %errorlevel% neq 0 (
    echo.
    echo PaddlePaddle 安裝失敗，嘗試使用官方源...
    python -m pip install paddlepaddle
    if %errorlevel% neq 0 (
        echo.
        echo ========================================
        echo PaddlePaddle 安裝失敗！
        echo ========================================
        echo 請檢查：
        echo 1. 網路連線是否正常
        echo 2. Python 版本是否為 3.11 或 3.12
        echo 3. 查看上方錯誤訊息
        echo.
        pause
        exit /b 1
    )
)

echo.
echo 正在安裝其他依賴套件...
python -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
if %errorlevel% neq 0 (
    echo 部分套件安裝失敗，請檢查錯誤訊息
    pause
    exit /b 1
)

echo.
echo ========================================
echo 安裝完成！
echo ========================================
echo.
echo 使用說明：
echo 1. 每次使用前，請先啟動虛擬環境：
echo    venv\Scripts\activate
echo.
echo 2. 然後運行應用程式：
echo    python app.py
echo.
echo 3. 或使用快速啟動腳本：
echo    run_app.bat
echo.
pause

