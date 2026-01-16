#!/bin/bash
# Python 3.11/3.12 環境設置腳本 (Linux/Mac)
# 用於安裝 PaddleOCR (DBNet + SVTR)

echo "========================================"
echo "Python 3.11/3.12 環境設置腳本"
echo "用於安裝 PaddleOCR (DBNet + SVTR)"
echo "========================================"
echo ""

# 檢查是否已安裝 Python 3.12
if command -v python3.12 &> /dev/null; then
    PYTHON_CMD=python3.12
    echo "找到 Python 3.12"
elif command -v python3.11 &> /dev/null; then
    PYTHON_CMD=python3.11
    echo "找到 Python 3.11"
else
    echo ""
    echo "========================================"
    echo "錯誤：未找到 Python 3.11 或 3.12"
    echo "========================================"
    echo ""
    echo "請先安裝 Python 3.11 或 3.12："
    echo ""
    echo "Ubuntu/Debian:"
    echo "  sudo apt update"
    echo "  sudo apt install python3.12 python3.12-venv"
    echo ""
    echo "macOS (使用 Homebrew):"
    echo "  brew install python@3.12"
    echo ""
    echo "或從官網下載："
    echo "  https://www.python.org/downloads/"
    echo ""
    exit 1
fi

echo ""
echo "使用 Python 版本："
$PYTHON_CMD --version
echo ""

# 創建虛擬環境
echo "步驟 2: 創建虛擬環境"
echo ""
if [ -d "venv" ]; then
    echo "虛擬環境已存在，是否要重新創建？(y/n)"
    read -r RECREATE
    if [ "$RECREATE" = "y" ] || [ "$RECREATE" = "Y" ]; then
        echo "刪除舊的虛擬環境..."
        rm -rf venv
    else
        echo "使用現有的虛擬環境"
    fi
fi

if [ ! -d "venv" ]; then
    echo "正在創建虛擬環境..."
    $PYTHON_CMD -m venv venv
    if [ $? -ne 0 ]; then
        echo "創建虛擬環境失敗！"
        exit 1
    fi
    echo "虛擬環境創建成功！"
fi
echo ""

# 啟動虛擬環境
echo "步驟 3: 啟動虛擬環境"
source venv/bin/activate
if [ $? -ne 0 ]; then
    echo "啟動虛擬環境失敗！"
    exit 1
fi
echo "虛擬環境已啟動"
echo ""

# 升級 pip
echo "步驟 4: 升級 pip"
python -m pip install --upgrade pip
echo ""

# 安裝依賴
echo "步驟 5: 安裝依賴套件"
echo "使用清華大學鏡像源以提高下載速度..."
echo ""

echo "正在安裝 PaddlePaddle..."
python -m pip install paddlepaddle -i https://pypi.tuna.tsinghua.edu.cn/simple
if [ $? -ne 0 ]; then
    echo ""
    echo "PaddlePaddle 安裝失敗，嘗試使用官方源..."
    python -m pip install paddlepaddle
    if [ $? -ne 0 ]; then
        echo ""
        echo "========================================"
        echo "PaddlePaddle 安裝失敗！"
        echo "========================================"
        echo "請檢查："
        echo "1. 網路連線是否正常"
        echo "2. Python 版本是否為 3.11 或 3.12"
        echo "3. 查看上方錯誤訊息"
        echo ""
        exit 1
    fi
fi

echo ""
echo "正在安裝其他依賴套件..."
python -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
if [ $? -ne 0 ]; then
    echo "部分套件安裝失敗，請檢查錯誤訊息"
    exit 1
fi

echo ""
echo "========================================"
echo "安裝完成！"
echo "========================================"
echo ""
echo "使用說明："
echo "1. 每次使用前，請先啟動虛擬環境："
echo "   source venv/bin/activate"
echo ""
echo "2. 然後運行應用程式："
echo "   python app.py"
echo ""
echo "3. 或使用快速啟動腳本："
echo "   ./run_app.sh"
echo ""

