# -*- coding: utf-8 -*-
"""快速測試 app_gui 是否能正常啟動"""
import sys
import os

# 設置 UTF-8 編碼以避免中文顯示問題
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stderr.reconfigure(encoding='utf-8')
    except:
        pass

print("=" * 60)
print("快速啟動測試")
print("=" * 60)

print("\n步驟 1: 檢查基本模組...")
try:
    import tkinter as tk
    print("  [OK] tkinter")
except Exception as e:
    print(f"  [X] tkinter: {e}")
    sys.exit(1)

print("\n步驟 2: 檢查文件路徑...")
current_dir = os.path.dirname(os.path.abspath(__file__))
app_gui_path = os.path.join(current_dir, "app_gui.py")
print(f"  當前目錄: {current_dir}")
print(f"  app_gui.py: {app_gui_path}")
print(f"  文件存在: {os.path.exists(app_gui_path)}")

print("\n步驟 3: 嘗試導入 app_gui (只導入，不執行)...")
try:
    # 只檢查語法
    with open(app_gui_path, 'r', encoding='utf-8') as f:
        code = f.read()
    compile(code, app_gui_path, 'exec')
    print("  [OK] 語法檢查通過")
except Exception as e:
    print(f"  [X] 語法錯誤: {e}")
    sys.exit(1)

print("\n步驟 4: 嘗試執行 app_gui...")
print("  注意: 如果程序正常，應該會彈出 GUI 窗口")
print("  如果沒有反應，請查看下面的錯誤信息")
print("-" * 60)

try:
    # 執行主程序
    exec(open(app_gui_path, 'r', encoding='utf-8').read())
except KeyboardInterrupt:
    print("\n程序被用戶中斷")
except Exception as e:
    print(f"\n[錯誤] 執行時發生錯誤:")
    import traceback
    traceback.print_exc()
    input("\n按 Enter 鍵退出...")

