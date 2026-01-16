# 安裝指南 - 解決 PaddlePaddle 安裝問題

## 問題說明

如果您在安裝時遇到 `ERROR: Could not find a version that satisfies the requirement paddlepaddle>=2.5.0`，這通常是因為：

1. **Python 版本太新**：PaddlePaddle 可能尚未支援 Python 3.14
2. **網路連線問題**：無法從 PyPI 下載套件
3. **平台兼容性問題**：某些平台可能不支援

## 解決方案

### 方案 1：使用安裝腳本（推薦）

直接運行 `install.bat` 腳本：

```bash
install.bat
```

腳本會自動：
- 升級 pip
- 使用國內鏡像源安裝
- 處理常見錯誤

### 方案 2：手動安裝（使用國內鏡像源）

```bash
# 升級 pip
python -m pip install --upgrade pip

# 使用清華大學鏡像源安裝
python -m pip install paddlepaddle -i https://pypi.tuna.tsinghua.edu.cn/simple
python -m pip install paddleocr gradio opencv-python numpy Pillow -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 方案 3：使用 Conda（如果 Python 3.14 不支援）

如果您的 Python 版本是 3.14，建議使用 Conda 環境：

```bash
# 創建新的 conda 環境（使用 Python 3.11）
conda create -n paddleocr python=3.11
conda activate paddleocr

# 安裝 PaddlePaddle
conda install paddlepaddle -c conda-forge

# 安裝其他依賴
pip install paddleocr gradio opencv-python numpy Pillow
```

### 方案 4：降級 Python 版本（最穩定）

如果上述方法都不行，建議使用 Python 3.11 或 3.12：

1. 下載並安裝 Python 3.11 或 3.12
2. 創建虛擬環境：
   ```bash
   python3.11 -m venv venv
   venv\Scripts\activate  # Windows
   # 或
   source venv/bin/activate  # Linux/Mac
   ```
3. 安裝依賴：
   ```bash
   pip install -r requirements.txt
   ```

## 其他國內鏡像源

如果清華大學鏡像源無法使用，可以嘗試：

- 阿里雲：`https://mirrors.aliyun.com/pypi/simple/`
- 中科大：`https://pypi.mirrors.ustc.edu.cn/simple/`
- 豆瓣：`https://pypi.douban.com/simple/`

使用方式：
```bash
pip install paddlepaddle -i https://mirrors.aliyun.com/pypi/simple/
```

## 驗證安裝

安裝完成後，可以運行以下命令驗證：

```python
python -c "import paddle; print(paddle.__version__)"
python -c "from paddleocr import PaddleOCR; print('PaddleOCR 安裝成功')"
```

## 常見問題

### Q: 為什麼 Python 3.14 無法安裝 PaddlePaddle？
A: PaddlePaddle 需要時間適配新的 Python 版本。目前穩定支援到 Python 3.11-3.12。

### Q: 可以使用 GPU 版本嗎？
A: 可以，但需要先安裝 CUDA 和 cuDNN。CPU 版本對大多數應用已經足夠。

### Q: 安裝後運行出錯怎麼辦？
A: 請檢查：
1. Python 版本是否兼容
2. 所有依賴是否正確安裝
3. 查看具體錯誤訊息

## 需要幫助？

如果以上方法都無法解決問題，請提供：
1. Python 版本：`python --version`
2. 作業系統版本
3. 完整的錯誤訊息

