"""
PyInstaller runtime hook for paddlex OCR dependencies.
This hook ensures that all OCR dependencies are imported before paddlex checks for them.
"""

# 預先導入所有 OCR 相關的依賴模組，讓 paddlex 的依賴檢查通過
try:
    import imagesize
except ImportError:
    pass

# 確保 cv2 已載入，避免下游 NameError
try:
    import cv2  # type: ignore
    import sys as _sys
    _sys.modules.setdefault("cv2", cv2)
    # 針對 paddlex 內部未明確 import cv2 的模組，強制注入
    try:
        import importlib
        _modules_to_patch = [
            "paddlex.inference.common.reader.image_reader",
            "paddlex.inference.models.common.vision.processors",
            "paddlex.inference.models.text_detection.processors",
            "paddlex.inference.pipelines.components.common.crop_image_regions",
            "paddlex.inference.pipelines.components.common.warp_image",
            "paddlex.inference.models.common.vision.funcs",
            "paddlex.inference.models.text_recognition.processors",
            "paddlex.inference.models.text_recognition.predictor",
            "paddlex.inference.models.base.predictor.base_predictor",
        ]
        for _mod_name in _modules_to_patch:
            try:
                _m = importlib.import_module(_mod_name)
                setattr(_m, "cv2", cv2)
            except Exception:
                pass
    except Exception:
        pass
except ImportError:
    pass

try:
    import pyclipper
except ImportError:
    pass

try:
    import pypdfium2
except ImportError:
    pass

try:
    import python_bidi
except ImportError:
    pass

try:
    import shapely
except ImportError:
    pass

# 強制注入 pyclipper / shapely 到 sys.modules，避免 paddlex require_deps 檢查失敗
try:
    import pyclipper  # type: ignore
    import sys as _sys
    import importlib
    _sys.modules.setdefault("pyclipper", pyclipper)
    # 針對 paddlex 文字檢測 processors 模組，強制注入 pyclipper
    try:
        _proc = importlib.import_module("paddlex.inference.models.text_detection.processors")
        setattr(_proc, "pyclipper", pyclipper)
    except Exception:
        pass
    # 保險：也注入到 text_detection.predictor
    try:
        _proc2 = importlib.import_module("paddlex.inference.models.text_detection.predictor")
        setattr(_proc2, "pyclipper", pyclipper)
    except Exception:
        pass
except ImportError:
    pass

# 再次強制 shapely 注入 sys.modules，避免後續 require_deps 檢查
try:
    import shapely  # type: ignore
    _sys.modules.setdefault("shapely", shapely)
except ImportError:
    pass

try:
    import einops
except ImportError:
    pass

try:
    import ftfy
except ImportError:
    pass

# 強制注入 python-bidi，避免 TextRecPredictor 依賴檢查失敗
try:
    import python_bidi  # type: ignore
    import sys as _sys
    _sys.modules.setdefault("python_bidi", python_bidi)
except ImportError:
    pass

# 確保 importlib.metadata 可以正確讀取 paddlex 的 metadata
import sys
import os
from pathlib import Path

# 如果是在 PyInstaller 打包的環境中，設置額外的路徑
if getattr(sys, 'frozen', False):
    # 獲取 exe 所在目錄
    base_path = Path(sys._MEIPASS)
    
    # 嘗試找到 paddlex 的 dist-info 目錄
    dist_info_path = base_path / 'paddlex-3.3.12.dist-info'
    if dist_info_path.exists():
        # 將 dist-info 目錄添加到 sys.path，讓 importlib.metadata 可以找到
        import site
        site.addsitedir(str(base_path))

