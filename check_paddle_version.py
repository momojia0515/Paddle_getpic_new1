"""
檢查 PaddlePaddle 版本腳本
用於驗證是否已安裝 GPU 版本的 PaddlePaddle
"""

import sys
import os

# 設置 UTF-8 編碼（Windows 兼容）
if sys.platform == 'win32':
    try:
        os.system('chcp 65001 >nul 2>&1')
    except:
        pass

def check_paddle_version():
    """檢查 PaddlePaddle 版本"""
    try:
        import paddle
        print("=" * 50)
        print("PaddlePaddle 版本檢查")
        print("=" * 50)
        
        # 檢查版本信息
        version = paddle.__version__
        print(f"[OK] PaddlePaddle 版本: {version}")
        
        # 檢查版本是否為 3.0+（PaddleOCR 3.3.2 需要）
        version_parts = version.split('.')
        major_version = int(version_parts[0]) if version_parts[0].isdigit() else 0
        minor_version = int(version_parts[1]) if len(version_parts) > 1 and version_parts[1].isdigit() else 0
        
        if major_version < 3:
            print(f"[WARN] 版本警告：PaddlePaddle {version} 可能與 PaddleOCR 3.3.2 不兼容")
            print(f"  建議升級到 PaddlePaddle 3.0+（如果可用）")
            print(f"  如果 3.0.0 不可用，可以使用 2.6.2（最新 2.x 版本）")
            print(f"  當前版本可能導致 'set_optimization_level' 錯誤")
        
        # 檢查是否編譯了 CUDA 支持
        is_cuda_compiled = paddle.is_compiled_with_cuda()
        print(f"[OK] CUDA 編譯支持: {'是' if is_cuda_compiled else '否'}")
        
        if is_cuda_compiled:
            # 檢查 GPU 可用性
            try:
                gpu_count = paddle.device.cuda.device_count()
                print(f"[OK] 可用 GPU 數量: {gpu_count}")
                if gpu_count > 0:
                    for i in range(gpu_count):
                        gpu_name = paddle.device.cuda.get_device_name(i)
                        print(f"  - GPU {i}: {gpu_name}")
            except Exception as e:
                print(f"[WARN] GPU 檢測失敗: {e}")
            
            print("\n" + "=" * 50)
            if major_version >= 3:
                print("[OK] 已安裝 GPU 版本的 PaddlePaddle（版本 3.0+）")
                print("  可以進行打包，可攜包將支持 GPU 和 CPU 自動切換")
                print("=" * 50)
                return True
            elif major_version == 2 and minor_version >= 6:
                print("[WARN] 已安裝 GPU 版本 2.6.x（最新 2.x 版本）")
                print("  警告：PaddleOCR 3.3.2 需要 PaddlePaddle 3.0+")
                print("  當前版本可能導致 'set_optimization_level' 錯誤")
                print("  建議升級到 PaddlePaddle 3.0.0（如果可用）")
                print("=" * 50)
                return False  # 強制升級到 3.0.0
            else:
                print("[WARN] 已安裝 GPU 版本，但版本過舊（建議 2.6.2+ 或 3.0+）")
                print("  建議升級到 PaddlePaddle 2.6.2 或 3.0+ 以避免兼容性問題")
                print("=" * 50)
                return False
        else:
            print("\n" + "=" * 50)
            print("[WARN] 警告：當前安裝的是 CPU 版本的 PaddlePaddle")
            print("  建議安裝 GPU 版本以支持自動 GPU/CPU 切換")
            print("=" * 50)
            print("\n安裝 GPU 版本命令（PaddleOCR 3.3.2 需要 3.0+）：")
            print("  pip uninstall paddlepaddle paddlepaddle-gpu -y")
            print("  pip install paddlepaddle-gpu==3.0.0 -i https://pypi.tuna.tsinghua.edu.cn/simple")
            print("=" * 50)
            return False
            
    except ImportError:
        print("=" * 50)
        print("[ERROR] 錯誤：未安裝 PaddlePaddle")
        print("=" * 50)
        print("\n請先安裝 PaddlePaddle：")
        print("  GPU 版本（推薦，PaddleOCR 3.3.2 需要 3.0+）：")
        print("    pip install paddlepaddle-gpu==3.0.0 -i https://pypi.tuna.tsinghua.edu.cn/simple")
        print("  CPU 版本：")
        print("    pip install paddlepaddle -i https://pypi.tuna.tsinghua.edu.cn/simple")
        print("=" * 50)
        return False
    except Exception as e:
        print(f"[ERROR] 檢查時發生錯誤: {e}")
        return False

if __name__ == "__main__":
    success = check_paddle_version()
    sys.exit(0 if success else 1)
