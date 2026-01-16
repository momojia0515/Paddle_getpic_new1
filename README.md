# PaddleOCR 文字檢測與辨識工具

這是一個使用 **PaddleOCR（DBNet + SVTR）** 進行圖片文字檢測和辨識的應用程式。

提供兩種使用方式：
- **桌面 GUI 版本**（推薦）：使用 Tkinter 創建的桌面應用程式
- **Web UI 版本**：使用 Gradio 創建的網頁應用程式

## ⚠️ 重要提示

**本專案需要 Python 3.11 或 3.12！**

PaddlePaddle 目前不支援 Python 3.14。如果您使用 Python 3.14，請先設置 Python 3.11/3.12 環境。

**快速設置**：運行 `setup_python311.bat`（Windows）或參考 `PYTHON_SETUP_GUIDE.md`

## 功能特點

- ✅ 使用 **DBNet** 進行高精度文字檢測
- ✅ 使用 **SVTR** 進行文字辨識
- ✅ 支援中文和英文辨識
- ✅ 即時顯示檢測框和辨識結果
- ✅ 顯示置信度分數
- ✅ 簡潔易用的 Web 介面

## 快速開始

### 方法 1：自動設置（推薦）

**Windows 用戶**：

1. **安裝 Python 3.12**（如果尚未安裝）：
   - 下載：https://www.python.org/downloads/release/python-3120/
   - **重要**：安裝時勾選 "Add Python to PATH"

2. **運行設置腳本**：
   ```bash
   setup_python311.bat
   ```
   腳本會自動創建虛擬環境並安裝所有依賴

3. **啟動應用**：
   
   **桌面 GUI 版本**（推薦）：
   - 雙擊 `run_app_gui.bat` 或執行 `run_app_gui.bat`
   - 會開啟桌面應用程式視窗
   
   **Web UI 版本**：
   - 雙擊 `run_app.bat` 或執行 `run_app.bat`
   - 瀏覽器會自動開啟 http://localhost:7860
   
   > 💡 **提示**：批次檔可以直接雙擊執行，不需要用 Visual Studio 開啟！

### 方法 2：手動設置

詳細步驟請參考：**[PYTHON_SETUP_GUIDE.md](PYTHON_SETUP_GUIDE.md)**

**簡要步驟**：

1. **安裝 Python 3.11 或 3.12**

2. **創建虛擬環境**：
   ```bash
   python3.12 -m venv venv
   # 或
   py -3.12 -m venv venv
   ```

3. **啟動虛擬環境**：
   ```bash
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

4. **安裝依賴**：
   ```bash
   pip install --upgrade pip
   pip install paddlepaddle -i https://pypi.tuna.tsinghua.edu.cn/simple
   pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
   ```

5. **運行應用**：
   
   **桌面 GUI 版本**：
   ```bash
   python app_gui.py
   ```
   
   **Web UI 版本**：
   ```bash
   python app.py
   ```
   然後在瀏覽器中訪問：http://localhost:7860

## 使用說明

### 桌面 GUI 版本

1. **選擇圖片**：點擊「選擇圖片」按鈕選擇要辨識的圖片
2. **開始辨識**：點擊「開始辨識」按鈕開始處理
3. **查看結果**：
   - 左側顯示圖片預覽（帶檢測框）
   - 右側顯示辨識結果文字
   - 可以縮放圖片查看細節
   - 可以複製辨識結果文字

### Web UI 版本

1. **上傳圖片**：點擊上傳區域選擇圖片，或拖放圖片到上傳區域
2. **自動辨識**：上傳圖片後會自動開始辨識
3. **手動辨識**：也可以點擊「開始辨識」按鈕手動觸發
4. **查看結果**：
   - 左側顯示原始圖片
   - 右側顯示檢測結果（綠色框標示檢測到的文字區域）
   - 下方顯示辨識的文字內容和置信度

## 技術架構

- **桌面 GUI**：Tkinter
- **Web UI**：Gradio
- **OCR 引擎**：PaddleOCR
- **檢測模型**：DBNet（PP-OCRv5）
- **辨識模型**：SVTR（PP-OCRv5）
- **圖像處理**：OpenCV, PIL
- **預處理功能**：CLAHE、去噪、銳化、對比度增強

## 注意事項

- 首次運行時，PaddleOCR 會自動下載模型文件（約數百 MB），請確保網路連線正常
- 如果沒有 GPU，應用程式會自動使用 CPU 模式（速度較慢）
- 建議使用解析度適中的圖片以獲得最佳辨識效果

## 系統需求

- **Python 3.11 或 3.12**（必須）
- 至少 2GB 可用記憶體
- 建議使用 GPU 以獲得更好的性能（可選）
- Windows 10/11, Linux, 或 macOS

## 疑難排解

### 模型下載失敗
如果模型下載失敗，可以手動下載並放置到對應目錄，或檢查網路連線。

### 記憶體不足
如果遇到記憶體不足的問題，可以：
- 降低圖片解析度
- 關閉其他應用程式
- 使用較小的圖片批次處理

### 辨識準確度問題
- 確保圖片清晰
- 文字方向正確
- 避免過度傾斜或模糊的圖片

## 授權

本專案使用 PaddleOCR，請遵循 PaddleOCR 的授權協議。

