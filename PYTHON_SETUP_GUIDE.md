# Python 3.11/3.12 設置指南

本指南將幫助您設置 Python 3.11 或 3.12 環境，以便使用 PaddleOCR（DBNet + SVTR）。

## 為什麼需要 Python 3.11/3.12？

PaddlePaddle 目前不支援 Python 3.14，建議使用 Python 3.11 或 3.12。

## 方法 1：自動設置（推薦）

### Windows 用戶

1. **下載並安裝 Python 3.12**（推薦）：
   - 訪問：https://www.python.org/downloads/release/python-3120/
   - 下載 "Windows installer (64-bit)"
   - **重要**：安裝時請勾選 "Add Python to PATH"
   - 完成安裝

2. **運行設置腳本**：
   ```bash
   setup_python311.bat
   ```
   
   腳本會自動：
   - 檢測 Python 3.11/3.12
   - 創建虛擬環境
   - 安裝所有依賴套件

3. **啟動應用程式**：
   ```bash
   run_app.bat
   ```

### Linux/Mac 用戶

```bash
# 1. 安裝 Python 3.12（如果尚未安裝）
# Ubuntu/Debian:
sudo apt update
sudo apt install python3.12 python3.12-venv

# macOS (使用 Homebrew):
brew install python@3.12

# 2. 創建虛擬環境
python3.12 -m venv venv

# 3. 啟動虛擬環境
source venv/bin/activate  # Linux/Mac

# 4. 升級 pip
pip install --upgrade pip

# 5. 安裝依賴
pip install paddlepaddle -i https://pypi.tuna.tsinghua.edu.cn/simple
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 6. 運行應用
python app.py
```

## 方法 2：手動設置

### 步驟 1：安裝 Python 3.11 或 3.12

1. **下載 Python**：
   - Python 3.12：https://www.python.org/downloads/release/python-3120/
   - Python 3.11：https://www.python.org/downloads/release/python-3110/

2. **安裝時注意事項**：
   - ✅ 勾選 "Add Python to PATH"
   - ✅ 選擇 "Install for all users"（可選）

### 步驟 2：驗證安裝

打開命令提示字元（CMD）或 PowerShell，運行：

```bash
# 檢查 Python 3.12
python3.12 --version
# 或
py -3.12 --version

# 檢查 Python 3.11
python3.11 --version
# 或
py -3.11 --version
```

### 步驟 3：創建虛擬環境

```bash
# 使用 Python 3.12
python3.12 -m venv venv
# 或
py -3.12 -m venv venv

# 使用 Python 3.11
python3.11 -m venv venv
# 或
py -3.11 -m venv venv
```

### 步驟 4：啟動虛擬環境

**Windows**：
```bash
venv\Scripts\activate
```

**Linux/Mac**：
```bash
source venv/bin/activate
```

啟動成功後，命令提示字元前面會顯示 `(venv)`。

### 步驟 5：安裝依賴

```bash
# 升級 pip
python -m pip install --upgrade pip

# 安裝 PaddlePaddle（使用國內鏡像源）
pip install paddlepaddle -i https://pypi.tuna.tsinghua.edu.cn/simple

# 安裝其他依賴
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 步驟 6：運行應用

```bash
python app.py
```

## 使用虛擬環境

### 每次使用前

**Windows**：
```bash
venv\Scripts\activate
```

**Linux/Mac**：
```bash
source venv/bin/activate
```

### 退出虛擬環境

```bash
deactivate
```

## 常見問題

### Q1: 如何檢查當前使用的 Python 版本？

```bash
python --version
```

在虛擬環境中，這會顯示虛擬環境的 Python 版本。

### Q2: 如何確認 PaddlePaddle 安裝成功？

```bash
python -c "import paddle; print(paddle.__version__)"
```

### Q3: 如何確認 PaddleOCR 安裝成功？

```bash
python -c "from paddleocr import PaddleOCR; print('PaddleOCR 安裝成功')"
```

### Q4: 安裝失敗怎麼辦？

1. **檢查 Python 版本**：
   ```bash
   python --version
   ```
   必須是 3.11.x 或 3.12.x

2. **使用國內鏡像源**：
   ```bash
   pip install paddlepaddle -i https://pypi.tuna.tsinghua.edu.cn/simple
   ```

3. **清理 pip 快取**：
   ```bash
   pip cache purge
   ```

4. **重新創建虛擬環境**：
   ```bash
   # 刪除舊環境
   rmdir /s /q venv  # Windows
   # 或
   rm -rf venv  # Linux/Mac
   
   # 重新創建
   python3.12 -m venv venv
   ```

### Q5: 可以同時安裝多個 Python 版本嗎？

可以！Windows 上可以使用 `py launcher`：
- `py -3.14` - 使用 Python 3.14
- `py -3.12` - 使用 Python 3.12
- `py -3.11` - 使用 Python 3.11

### Q6: 虛擬環境佔用多少空間？

約 500MB - 1GB（包含所有依賴和模型）。

## 快速參考

| 操作 | Windows | Linux/Mac |
|------|---------|-----------|
| 創建虛擬環境 | `python3.12 -m venv venv` | `python3.12 -m venv venv` |
| 啟動虛擬環境 | `venv\Scripts\activate` | `source venv/bin/activate` |
| 退出虛擬環境 | `deactivate` | `deactivate` |
| 安裝依賴 | `pip install -r requirements.txt` | `pip install -r requirements.txt` |
| 運行應用 | `python app.py` | `python app.py` |

## 需要幫助？

如果遇到問題，請提供：
1. Python 版本：`python --version`
2. 作業系統版本
3. 完整的錯誤訊息

