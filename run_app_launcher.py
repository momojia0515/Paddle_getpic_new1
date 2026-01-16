"""
啟動 tire2 應用的啟動器。
優先使用同目錄下的 venv\Scripts\python.exe 來執行 app.py。
"""

from pathlib import Path
import subprocess
import sys
import os


def main() -> int:
    base_dir = Path(__file__).resolve().parent

    # 依序尋找可用的 Python 執行檔
    candidates = [
        base_dir / "venv" / "Scripts" / "python.exe",
        base_dir / "venv" / "Scripts" / "pythonw.exe",
        Path(sys.executable),
    ]
    python_exe = None
    for cand in candidates:
        if cand.exists():
            python_exe = cand
            break

    if python_exe is None:
        sys.stderr.write("找不到可用的 Python，請先在此目錄建立 venv。\n")
        return 1

    app_py = base_dir / "app.py"
    if not app_py.exists():
        sys.stderr.write("找不到 app.py，請確認檔案是否存在於專案根目錄。\n")
        return 1

    try:
        result = subprocess.run(
            [str(python_exe), str(app_py)],
            cwd=base_dir,
            check=False,
        )
        return result.returncode
    except FileNotFoundError:
        sys.stderr.write(f"無法執行 Python：{python_exe}\n")
        return 1
    except Exception as e:
        sys.stderr.write(f"啟動失敗：{e}\n")
        return 1


if __name__ == "__main__":
    exit_code = main()
    os._exit(exit_code)

