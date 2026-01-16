"""
測試程序啟動過程
用於診斷 app_gui.py 無法啟動的問題
"""
import sys
import os
from pathlib import Path

print("=" * 60)
print("程序啟動診斷工具")
print("=" * 60)

# 1. 檢查 Python 版本
print(f"\n[1] Python 版本: {sys.version}")
print(f"    Python 執行檔: {sys.executable}")

# 2. 檢查當前工作目錄
print(f"\n[2] 當前工作目錄: {os.getcwd()}")

# 3. 檢查文件是否存在
app_gui_path = Path(__file__).parent / "app_gui.py"
print(f"\n[3] app_gui.py 路徑: {app_gui_path}")
print(f"    文件是否存在: {app_gui_path.exists()}")

# 4. 檢查必要的模組
print(f"\n[4] 檢查必要的模組...")
modules_to_check = [
    "tkinter",
    "cv2",
    "numpy",
    "PIL",
    "paddleocr",
    "easyocr"
]

for module_name in modules_to_check:
    try:
        if module_name == "PIL":
            __import__("PIL")
        elif module_name == "cv2":
            __import__("cv2")
        else:
            __import__(module_name)
        print(f"    [OK] {module_name} - 可用")
    except ImportError as e:
        print(f"    [X] {module_name} - 不可用: {e}")
    except Exception as e:
        print(f"    [?] {module_name} - 檢查時出錯: {e}")

# 5. 檢查模型目錄
print(f"\n[5] 檢查模型目錄...")
current_dir = Path(__file__).parent
possible_model_dirs = [
    current_dir / "models",
    current_dir / "portable_bundle" / "models",
    current_dir.parent / "models",
    current_dir.parent / "portable_bundle" / "models",
]

for model_dir in possible_model_dirs:
    if model_dir.exists():
        print(f"    [OK] 找到模型目錄: {model_dir}")
            # 檢查子目錄
            for subdir in ["paddlex", "easyocr"]:
                subdir_path = model_dir / subdir
                if subdir_path.exists():
                    print(f"      - {subdir}: 存在")
                else:
                    print(f"      - {subdir}: 不存在")
    else:
        print(f"    [X] 未找到: {model_dir}")

# 6. 嘗試導入 app_gui（但不執行）
print(f"\n[6] 嘗試導入 app_gui.py...")
try:
    # 只檢查語法，不執行
    with open(app_gui_path, 'r', encoding='utf-8') as f:
        code = f.read()
    compile(code, app_gui_path, 'exec')
    print("    [OK] 語法檢查通過")
except SyntaxError as e:
    print(f"    [X] 語法錯誤: {e}")
    print(f"       行號: {e.lineno}, 位置: {e.offset}")
except Exception as e:
    print(f"    ? 檢查時出錯: {e}")

print("\n" + "=" * 60)
print("診斷完成")
print("=" * 60)
print("\n如果所有檢查都通過，請嘗試直接執行 app_gui.py")
print("如果程序仍然沒有反應，請查看控制台輸出的 [啟動] 信息")

