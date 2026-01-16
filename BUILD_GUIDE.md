# 打包指南 - GPU 版本自動適配

## 概述

本專案支持創建一個可攜包，自動適配 GPU 和 CPU：
- **有 GPU 的電腦**：自動使用 GPU 加速（速度提升 5-10 倍）
- **沒有 GPU 的電腦**：自動回退到 CPU 運行（完全兼容）
- **一個可攜包適用所有電腦**，無需分別打包

## 快速打包

### 方法 1：使用自動化腳本（推薦）

直接執行 `build_with_gpu.bat`，腳本會自動：
1. 檢查並安裝 GPU 版本的 PaddlePaddle
2. 使用 PyInstaller 打包
3. 驗證打包結果

```bash
build_with_gpu.bat
```

### 方法 2：手動步驟

#### 步驟 1：準備 GPU 環境

執行準備腳本：
```bash
prepare_gpu_build.bat
```

或手動安裝：
```bash
# 激活虛擬環境
venv\Scripts\activate

# 卸載現有版本
pip uninstall paddlepaddle paddlepaddle-gpu -y

# 安裝 GPU 版本（CUDA 11.8）
pip install paddlepaddle-gpu==2.5.2.post118 -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### 步驟 2：驗證安裝

檢查是否正確安裝 GPU 版本：
```bash
venv\Scripts\python.exe check_paddle_version.py
```

應該看到：
```
✓ 已安裝 GPU 版本的 PaddlePaddle
  可以進行打包，可攜包將支持 GPU 和 CPU 自動切換
```

#### 步驟 3：打包

```bash
venv\Scripts\python.exe -m PyInstaller app_gui.spec --clean
```

打包完成後，`dist\OCR_GUI.exe` 就是支持自動 GPU/CPU 切換的可執行文件。

## 為什麼使用 GPU 版本打包？

### GPU 版本的自動適配機制

```
┌─────────────────────────────────┐
│   GPU 版本的 PaddlePaddle        │
├─────────────────────────────────┤
│  if GPU 可用:                    │
│    → 使用 GPU 加速               │
│  else:                           │
│    → 自動回退到 CPU 運行         │
└─────────────────────────────────┘
```

### 優點

1. **一個可攜包適用所有電腦**
   - 不需要分別打包 CPU 和 GPU 版本
   - 用戶無需選擇，程式自動適配

2. **最佳性能**
   - 有 GPU 的電腦自動獲得加速
   - 沒有 GPU 的電腦也能正常運行

3. **零配置**
   - 用戶無需手動安裝或配置
   - 程式自動檢測並選擇最佳設備

### 唯一代價

- **可攜包體積較大**（包含 CUDA 庫，約 500MB+）
- 但換來的是通用性和自動適配

## 驗證打包結果

打包完成後，可以驗證：

1. **檢查文件大小**：
   ```bash
   dir dist\OCR_GUI.exe
   ```
   GPU 版本通常較大（400-500MB）

2. **測試運行**：
   - 在有 GPU 的電腦上：應該顯示「GPU 模式」
   - 在沒有 GPU 的電腦上：應該顯示「CPU 模式」

3. **查看模型信息**：
   運行程式後，在「模型信息」區域會顯示：
   - `PP-OCRv5 (DBNet) - GPU` 或 `PP-OCRv5 (DBNet) - CPU`
   - `PP-OCRv5 (SVTR) - GPU` 或 `PP-OCRv5 (SVTR) - CPU`

## 常見問題

### Q1：打包時沒有 GPU 環境可以嗎？

**可以！** GPU 版本的 PaddlePaddle 可以在沒有 GPU 的環境中安裝和打包。打包後的可執行文件會自動適配目標電腦的環境。

### Q2：打包後的可攜包可以在沒有 GPU 的電腦上運行嗎？

**可以！** GPU 版本會自動回退到 CPU 運行，完全兼容。

### Q3：如何確認打包的是 GPU 版本？

執行 `check_paddle_version.py`，應該看到：
- `CUDA 編譯支持: 是`
- `✓ 已安裝 GPU 版本的 PaddlePaddle`

### Q4：打包失敗怎麼辦？

1. 檢查虛擬環境是否正確激活
2. 確認網路連接（下載 GPU 版本需要網路）
3. 嘗試使用國內鏡像源：
   ```bash
   pip install paddlepaddle-gpu==2.5.2.post118 -i https://pypi.tuna.tsinghua.edu.cn/simple
   ```

### Q5：可以同時安裝 CPU 和 GPU 版本嗎？

**不可以**。PaddlePaddle 的 CPU 和 GPU 版本是互斥的，不能同時安裝。但 GPU 版本可以在沒有 GPU 的環境中運行（會自動使用 CPU）。

## 技術細節

### GPU 版本的自動回退機制

當 GPU 版本的 PaddlePaddle 在沒有 GPU 的環境中運行時：

1. 檢測 GPU 可用性
2. 如果沒有 GPU，自動切換到 CPU 模式
3. 所有計算在 CPU 上執行
4. 功能完全正常，只是速度較慢

### CUDA 版本兼容性

- **CUDA 11.8**：推薦版本，兼容性最好
- **CUDA 11.2**：也可以使用
- **CUDA 12.0**：較新版本，可能需要更新 PaddlePaddle 版本

## 下一步

打包完成後，可以：
1. 測試可執行文件：`dist\OCR_GUI.exe`
2. 創建可攜包：執行 `make_portable_bundle.bat`
3. 分發給用戶：一個可攜包適用所有電腦

更多信息請參考：
- [INSTALL_GPU.md](INSTALL_GPU.md) - GPU 安裝詳細指南
- [README.md](README.md) - 專案總體說明
