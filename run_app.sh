#!/bin/bash
# 啟動 PaddleOCR 應用程式 (Linux/Mac)

echo "========================================"
echo "啟動 PaddleOCR 應用程式"
echo "========================================"
echo ""

if [ ! -d "venv" ]; then
    echo "錯誤：虛擬環境不存在！"
    echo ""
    echo "請先運行 setup_python311.sh 設置環境"
    echo ""
    exit 1
fi

echo "正在啟動虛擬環境..."
source venv/bin/activate

echo ""
echo "正在啟動應用程式..."
echo "首次運行時，PaddleOCR 會自動下載模型，請稍候..."
echo ""
python app.py

