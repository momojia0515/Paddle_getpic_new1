@echo off
chcp 65001 >nul
echo ========================================
echo PaddleOCR 安裝腳本
echo ========================================
echo.

echo 正在檢查 Python 版本...
python --version
echo.

echo 注意：如果您的 Python 版本是 3.14 或更高，PaddlePaddle 可能尚未支援
echo 建議使用 Python 3.11 或 3.12
echo.

echo 正在升級 pip...
python -m pip install --upgrade pip
echo.

echo 正在嘗試安裝依賴套件...
echo 方法 1: 使用清華大學鏡像源（推薦）
python -m pip install paddlepaddle -i https://pypi.tuna.tsinghua.edu.cn/simple
if %errorlevel% neq 0 (
    echo.
    echo 方法 1 失敗，嘗試方法 2...
    echo 方法 2: 使用官方源，不指定版本
    python -m pip install paddlepaddle
    if %errorlevel% neq 0 (
        echo.
        echo ========================================
        echo 安裝失敗！
        echo ========================================
        echo 可能的原因：
        echo 1. Python 版本太新（3.14），PaddlePaddle 尚未支援
        echo 2. 網路連線問題
        echo.
        echo 解決方案：
        echo 1. 建議使用 Python 3.11 或 3.12
        echo 2. 或使用 conda 環境安裝：
        echo    conda install paddlepaddle -c conda-forge
        echo.
        pause
        exit /b 1
    )
)

echo.
echo 正在安裝其他依賴套件...
python -m pip install paddleocr gradio opencv-python numpy Pillow -i https://pypi.tuna.tsinghua.edu.cn/simple

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo 安裝成功！
    echo ========================================
    echo 現在可以運行: python app.py
    echo.
) else (
    echo.
    echo 部分套件安裝失敗，請檢查錯誤訊息
    echo.
)

pause

