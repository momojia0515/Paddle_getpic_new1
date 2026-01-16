# GPU 加速安裝指南

## 概述

本程式支持自動 GPU/CPU 切換，優先使用 GPU 以獲得最佳性能。如果檢測到 GPU，程式會自動使用 GPU；如果沒有 GPU 或 GPU 不可用，會自動回退到 CPU。

## 系統要求

### GPU 版本要求
- **NVIDIA GPU**：支持 CUDA 的 NVIDIA 顯卡（推薦 RTX 系列）
- **NVIDIA 驅動程序**：版本 11.2 或更高（推薦最新版本）
- **CUDA Toolkit**：11.2、11.8 或 12.0（推薦 11.8）
- **cuDNN**：與 CUDA 版本對應的 cuDNN 版本

### CPU 版本要求
- 任何支持 Python 的電腦都可以運行 CPU 版本

## 安裝步驟

### 步驟 1：檢查 CUDA 環境

在命令提示字元中執行：
```bash
nvcc --version
```

如果顯示 CUDA 版本信息，說明 CUDA 已安裝。記下您的 CUDA 版本（例如：11.8）。

### 步驟 2：安裝 GPU 版本的 PaddlePaddle

根據您的 CUDA 版本選擇對應的安裝命令：

#### CUDA 11.8（推薦）
```bash
# 先卸載現有的 PaddlePaddle（如果有）
pip uninstall paddlepaddle paddlepaddle-gpu -y

# 安裝 GPU 版本（CUDA 11.8）
pip install paddlepaddle-gpu==2.5.2.post118 -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### CUDA 11.2
```bash
pip uninstall paddlepaddle paddlepaddle-gpu -y
pip install paddlepaddle-gpu==2.5.2.post112 -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### CUDA 12.0
```bash
pip uninstall paddlepaddle paddlepaddle-gpu -y
pip install paddlepaddle-gpu==2.5.2.post120 -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 步驟 3：驗證安裝

在 Python 中執行以下代碼驗證 GPU 是否可用：

```python
import paddle

# 檢查是否編譯了 CUDA 支持
print(f"CUDA 編譯支持: {paddle.is_compiled_with_cuda()}")

# 檢查 GPU 數量
if paddle.is_compiled_with_cuda():
    gpu_count = paddle.device.cuda.device_count()
    print(f"可用 GPU 數量: {gpu_count}")
    if gpu_count > 0:
        print(f"GPU 0 名稱: {paddle.device.cuda.get_device_name(0)}")
else:
    print("PaddlePaddle 未編譯 CUDA 支持，將使用 CPU")
```

### 步驟 4：運行程式

啟動程式後，程式會自動檢測 GPU 可用性：
- 如果檢測到 GPU，會在狀態欄顯示「正在初始化 PaddleOCR 識別模型（GPU 模式）...」
- 如果沒有 GPU，會顯示「正在初始化 PaddleOCR 識別模型（CPU 模式）...」
- 在「模型信息」區域會顯示實際使用的設備（GPU 或 CPU）

## 性能對比

| 設備 | 單張圖片處理時間（1920x1080） | 相對速度 |
|------|---------------------------|---------|
| CPU（Intel i7） | ~3-5 秒 | 1x |
| GPU（RTX 3060） | ~0.5-1 秒 | 5-10x |

## 常見問題

### Q1：安裝 GPU 版本後仍然使用 CPU？

**可能原因：**
1. CUDA 版本不匹配
2. cuDNN 未正確安裝
3. NVIDIA 驅動程序版本過舊

**解決方法：**
1. 檢查 CUDA 版本：`nvcc --version`
2. 確認安裝的 `paddlepaddle-gpu` 版本與 CUDA 版本匹配
3. 更新 NVIDIA 驅動程序到最新版本

### Q2：如何切換回 CPU 版本？

```bash
pip uninstall paddlepaddle-gpu -y
pip install paddlepaddle -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### Q3：GPU 初始化失敗怎麼辦？

程式會自動回退到 CPU 模式。如果仍然失敗，請檢查：
1. PaddleOCR 是否正確安裝：`pip show paddleocr`
2. Python 版本是否兼容（推薦 3.11 或 3.12）

### Q4：如何確認程式正在使用 GPU？

1. 查看程式狀態欄的提示信息
2. 查看「模型信息」區域，會顯示「PP-OCRv5 (DBNet) - GPU」
3. 使用 NVIDIA-SMI 監控 GPU 使用率：
   ```bash
   nvidia-smi -l 1
   ```

## 注意事項

1. **模型文件相同**：GPU 和 CPU 使用相同的模型文件，無需分別下載
2. **自動切換**：程式會自動檢測並選擇最佳設備，無需手動配置
3. **兼容性**：如果 GPU 版本安裝失敗，程式會自動使用 CPU 版本
4. **可攜包**：打包成 exe 時，需要確保目標電腦有對應的 CUDA 環境（如果使用 GPU 版本）

## 技術支持

如果遇到問題，請檢查：
1. CUDA 和 cuDNN 版本是否正確安裝
2. NVIDIA 驅動程序是否為最新版本
3. Python 和 PaddlePaddle 版本是否兼容

更多信息請參考：
- [PaddlePaddle 官方文檔](https://www.paddlepaddle.org.cn/)
- [PaddleOCR GitHub](https://github.com/PaddlePaddle/PaddleOCR)
