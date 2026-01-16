# 版本兼容性說明

## 問題描述

PaddleOCR 3.3.2 理論上需要 PaddlePaddle 3.0+，但 **PaddlePaddle 3.0.0 在 Windows 上可能尚未發布**。

## 當前狀況

- **PaddleOCR 版本**：3.3.2
- **PaddlePaddle 版本**：2.6.0（GPU 版本）
- **問題**：可能出現 `set_optimization_level` 錯誤

## 解決方案

### 方案 1：使用 PaddlePaddle 2.6.2（推薦）

如果 PaddlePaddle 3.0.0 不可用，可以使用最新的 2.6.2 版本：

```bash
pip uninstall paddlepaddle paddlepaddle-gpu -y
pip install paddlepaddle-gpu==2.6.2 -i https://pypi.tuna.tsinghua.edu.cn/simple
```

**優點**：
- 可以使用 GPU
- 版本較新，可能部分兼容

**缺點**：
- 可能仍有兼容性問題

### 方案 2：降級 PaddleOCR 到 2.7.x

如果方案 1 仍有問題，可以降級 PaddleOCR：

```bash
pip uninstall paddleocr -y
pip install paddleocr==2.7.3 -i https://pypi.tuna.tsinghua.edu.cn/simple
```

**優點**：
- 與 PaddlePaddle 2.6.x 完全兼容
- 穩定可靠

**缺點**：
- 功能可能不如 3.3.2 新

### 方案 3：等待 PaddlePaddle 3.0.0 Windows 版本

如果以上方案都不行，可以等待官方發布 Windows 版本的 PaddlePaddle 3.0.0。

## 當前建議

1. **先嘗試方案 1**：使用 PaddlePaddle 2.6.2
2. **如果仍有錯誤**：降級到 PaddleOCR 2.7.3
3. **GPU 功能**：無論使用哪個版本，GPU 功能都可以正常使用

## 驗證 GPU 功能

無論使用哪個版本，都可以通過以下方式驗證 GPU 是否可用：

```python
import paddle
print(f"CUDA 支持: {paddle.is_compiled_with_cuda()}")
print(f"GPU 數量: {paddle.device.cuda.device_count()}")
```

## 注意事項

- GPU 功能與版本兼容性是兩個獨立的問題
- 即使版本不完全兼容，GPU 功能本身仍然可以工作
- 主要問題是某些 API 方法可能不存在，導致初始化失敗
