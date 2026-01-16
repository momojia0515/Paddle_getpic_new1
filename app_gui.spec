# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

import os
from pathlib import Path

# 獲取 paddlex 套件路徑並包含必要的資料檔案
try:
    import paddlex
    import site
    paddlex_path = Path(paddlex.__file__).parent
    paddlex_datas = [
        (str(paddlex_path / '.version'), 'paddlex'),
    ]
    collected_binaries = []
    # 檢查是否有其他隱藏檔案需要包含
    for hidden_file in ['.pdx_gen.version']:
        hidden_path = paddlex_path / hidden_file
        if hidden_path.exists():
            paddlex_datas.append((str(hidden_path), 'paddlex'))
    # 包含 configs 目錄（包含 pipeline 配置檔案）
    configs_path = paddlex_path / 'configs'
    if configs_path.exists():
        paddlex_datas.append((str(configs_path), 'paddlex/configs'))
    # 包含 paddlex 的 dist-info 目錄（包含 metadata，用於依賴檢查）
    for site_packages_dir in site.getsitepackages():
        dist_info_path = Path(site_packages_dir) / 'paddlex-3.3.12.dist-info'
        if dist_info_path.exists():
            paddlex_datas.append((str(dist_info_path), 'paddlex-3.3.12.dist-info'))
            # 也收集 paddle/libs 下的 dll（含 mklml.dll 等）
            paddle_libs = Path(site_packages_dir) / 'paddle' / 'libs'
            if paddle_libs.exists():
                for dll_path in paddle_libs.glob('*.dll'):
                    collected_binaries.append((str(dll_path), '.'))
            # 收集 shapely 的本地 dll
            shapely_libs = Path(site_packages_dir) / 'shapely.libs'
            if shapely_libs.exists():
                for dll_path in shapely_libs.glob('*.dll'):
                    collected_binaries.append((str(dll_path), '.'))
            # 收集 pyclipper 的 pyd/dll
            for pattern in ['pyclipper*.pyd', 'pyclipper*.dll']:
                for pc_path in Path(site_packages_dir).glob(pattern):
                    collected_binaries.append((str(pc_path), '.'))
            # 收集 python-bidi 的 pyd/dll
            for pattern in ['python_bidi*.pyd', 'python_bidi*.dll']:
                for pb_path in Path(site_packages_dir).glob(pattern):
                    collected_binaries.append((str(pb_path), '.'))
            
            # 收集 NVIDIA CUDA 相關的 DLL（GPU 支持必需）
            # 這些 DLL 位於 nvidia/*/bin/ 目錄中
            nvidia_base = Path(site_packages_dir) / 'nvidia'
            if nvidia_base.exists():
                # 收集所有 nvidia/*/bin/*.dll
                for nvidia_pkg in nvidia_base.iterdir():
                    if nvidia_pkg.is_dir():
                        bin_dir = nvidia_pkg / 'bin'
                        if bin_dir.exists():
                            for dll_path in bin_dir.glob('*.dll'):
                                collected_binaries.append((str(dll_path), '.'))
                                print(f"[打包] 收集 CUDA DLL: {dll_path.name}")
            break
except ImportError:
    paddlex_datas = []
    collected_binaries = []

a = Analysis(
    ['app_gui.py'],
    pathex=[],
    binaries=collected_binaries,
    datas=paddlex_datas,
    hiddenimports=[
        'paddleocr',
        'easyocr',
        'cv2',
        'numpy',
        'PIL',
        'tkinter',
        'tkinter.filedialog',
        'tkinter.messagebox',
        'tkinter.scrolledtext',
        'tkinter.ttk',
        'threading',
        'paddleocr.paddleocr',
        'paddleocr.tools.infer.predict_system',
        'easyocr.easyocr',
        'cv2.cv2',
        # OCR 相關依賴
        'imagesize',
        'pyclipper',
        'pypdfium2',
        'python_bidi',
        'shapely',
        'shapely.geometry',
        'shapely.affinity',
        'shapely.ops',
        'einops',
        'ftfy',
        'importlib.metadata',
        'importlib.metadata._adapters',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=['pyi_rth_paddlex_ocr.py'],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='OCR_GUI',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 隱藏控制台視窗（GUI 應用程式）
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=None,  # 可以指定圖示檔案路徑
)

