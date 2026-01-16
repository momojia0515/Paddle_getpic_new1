"""
PaddleOCR 文字檢測與辨識 GUI 應用
提供圖形化界面進行圖片文字檢測和識別
"""

import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
from tkinter import ttk
import os
import threading
import cv2
import numpy as np
from PIL import Image, ImageTk, ImageDraw, ImageFont

# 在導入 PaddleOCR 之前，修復 paddlex 依賴檢查（PyInstaller 打包環境）
try:
    import paddlex.utils.deps as deps_module
    # 保存原始函數
    _original_is_extra_available = deps_module.is_extra_available
    _original_is_dep_available = deps_module.is_dep_available

    # 對 'ocr'、'ocr-core' 總是返回 True
    def _patched_is_extra_available(extra):
        if extra in ('ocr', 'ocr-core'):
            return True
        return _original_is_extra_available(extra)

    # 對特定依賴強制視為可用，避免 PDFReaderBackend / DBPostProcess / TextRecPredictor 報缺少 opencv-contrib-python / pypdfium2 / shapely / pyclipper / python-bidi
    def _patched_is_dep_available(dep, check_version=False):
        if dep in ('opencv-contrib-python', 'pypdfium2', 'shapely', 'pyclipper', 'python-bidi'):
            return True
        return _original_is_dep_available(dep, check_version)

    deps_module.is_extra_available = _patched_is_extra_available
    deps_module.is_dep_available = _patched_is_dep_available
except (ImportError, AttributeError):
    # 如果無法導入或修改，繼續執行（可能不在 PyInstaller 環境中）
    pass

# 確保 paddlex 的 image_reader 能取得 cv2（避免 NameError）
try:
    import paddlex.inference.common.reader.image_reader as _px_img_reader
    _px_img_reader.cv2 = cv2
except Exception:
    pass

# 自動設定可攜包模型（在導入 PaddleOCR 之前）
import sys
import shutil
from pathlib import Path

def setup_portable_models():
    """自動設定可攜包模型"""
    try:
        # 檢測是否為 PyInstaller 打包的 exe 環境
        if getattr(sys, 'frozen', False):
            # exe 所在目錄
            exe_dir = Path(sys.executable).parent
            # 可攜包根目錄（假設 exe 在 app 子目錄中）
            bundle_root = exe_dir.parent
            models_dir = bundle_root / 'models'
        else:
            # 開發環境：檢查當前文件所在目錄及其可能的模型位置
            current_dir = Path(__file__).parent
            models_dir = None
            
            # 優先順序 1: 當前目錄下的 models 子目錄
            if (current_dir / 'models').exists():
                models_dir = current_dir / 'models'
                print(f"[路徑檢測] 找到模型目錄（當前目錄）: {models_dir}")
            # 優先順序 2: 當前目錄下的 portable_bundle/models 子目錄
            elif (current_dir / 'portable_bundle' / 'models').exists():
                models_dir = current_dir / 'portable_bundle' / 'models'
                print(f"[路徑檢測] 找到模型目錄（portable_bundle）: {models_dir}")
            # 優先順序 3: 父目錄下的 models 子目錄
            elif (current_dir.parent / 'models').exists():
                models_dir = current_dir.parent / 'models'
                print(f"[路徑檢測] 找到模型目錄（父目錄）: {models_dir}")
            # 優先順序 4: 父目錄下的 portable_bundle/models 子目錄
            elif (current_dir.parent / 'portable_bundle' / 'models').exists():
                models_dir = current_dir.parent / 'portable_bundle' / 'models'
                print(f"[路徑檢測] 找到模型目錄（父目錄/portable_bundle）: {models_dir}")
            else:
                print(f"[路徑檢測] 未找到模型目錄，當前目錄: {current_dir}")
                models_dir = None
        
        # 系統快取目錄
        user_home = Path.home()
        paddlex_cache = user_home / '.paddlex'
        easyocr_cache = user_home / '.EasyOCR'
        
        # 檢查並複製 PaddleOCR/PaddleX 模型到系統快取
        if models_dir is None:
            print(f"[自動安裝] 未找到模型目錄，跳過模型複製")
        else:
            paddlex_portable = models_dir / 'paddlex'
            if paddlex_portable.exists() and paddlex_portable.is_dir():
                print(f"[自動安裝] 檢測到可攜包 PaddleX 模型: {paddlex_portable}")
                
                # 檢查系統快取是否已有模型
                if not paddlex_cache.exists() or not any(paddlex_cache.iterdir()):
                    print(f"[自動安裝] 正在複製 PaddleX 模型到系統快取: {paddlex_cache}")
                    try:
                        if paddlex_cache.exists():
                            shutil.rmtree(paddlex_cache)
                        shutil.copytree(paddlex_portable, paddlex_cache)
                        print(f"[自動安裝] PaddleX 模型安裝完成")
                    except Exception as e:
                        print(f"[自動安裝] PaddleX 模型複製失敗: {e}")
                else:
                    print(f"[自動安裝] 系統快取中已有 PaddleX 模型，跳過複製")
            
            # 檢查並複製 EasyOCR 模型到系統快取
            easyocr_portable = models_dir / 'easyocr'
            if easyocr_portable.exists() and easyocr_portable.is_dir():
                print(f"[自動安裝] 檢測到可攜包 EasyOCR 模型: {easyocr_portable}")
                
                # 檢查系統快取是否已有模型
                if not easyocr_cache.exists() or not any(easyocr_cache.iterdir()):
                    print(f"[自動安裝] 正在複製 EasyOCR 模型到系統快取: {easyocr_cache}")
                    try:
                        if easyocr_cache.exists():
                            shutil.rmtree(easyocr_cache)
                        shutil.copytree(easyocr_portable, easyocr_cache)
                        print(f"[自動安裝] EasyOCR 模型安裝完成")
                    except Exception as e:
                        print(f"[自動安裝] EasyOCR 模型複製失敗: {e}")
                else:
                    print(f"[自動安裝] 系統快取中已有 EasyOCR 模型，跳過複製")
        
        # 返回可攜包模型目錄路徑（用於 EasyOCR 初始化）
        return models_dir if models_dir and models_dir.exists() else None
        
    except Exception as e:
        print(f"[自動安裝] 模型安裝過程發生錯誤: {e}")
        import traceback
        traceback.print_exc()
        return None

# 在導入 PaddleOCR 之前調用自動模型安裝
print("[啟動] 開始初始化程序...")
try:
    _portable_models_dir = setup_portable_models()
    print(f"[啟動] 模型目錄設定完成: {_portable_models_dir}")
except Exception as e:
    print(f"[啟動] 模型設定過程發生錯誤: {e}")
    import traceback
    traceback.print_exc()
    _portable_models_dir = None

print("[啟動] 正在導入 PaddleOCR...")
try:
    from paddleocr import PaddleOCR
    print("[啟動] PaddleOCR 導入成功")
except Exception as e:
    print(f"[啟動] PaddleOCR 導入失敗: {e}")
    import traceback
    traceback.print_exc()
    raise

print("[啟動] 正在檢查 EasyOCR...")
try:
    import easyocr
    EASYOCR_AVAILABLE = True
    print("[啟動] EasyOCR 可用")
except ImportError:
    EASYOCR_AVAILABLE = False
    print("[啟動] EasyOCR 未安裝（可選依賴）")
except Exception as e:
    print(f"[啟動] EasyOCR 檢查時發生錯誤: {e}")
    EASYOCR_AVAILABLE = False


def preprocess_image_for_ocr(img_bgr, enable_preprocessing=True, is_roi_curved_text=False):
    """
    圖片預處理函數，改善彎曲、傾斜和反光文字的辨識
    
    Args:
        img_bgr: BGR 格式的圖片（numpy array）
        enable_preprocessing: 是否啟用預處理（預設 True）
        is_roi_curved_text: 是否為 ROI 區域的彎曲文字（如輪胎上的圓周文字）
        
    Returns:
        預處理後的圖片（BGR 格式）
    """
    if not enable_preprocessing:
        return img_bgr
    
    # 1. 轉換為灰度圖進行處理
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    
    # 2. 去反光處理：使用 CLAHE (Contrast Limited Adaptive Histogram Equalization)
    # 對於彎曲文字，使用更強的對比度增強
    if is_roi_curved_text:
        clahe = cv2.createCLAHE(clipLimit=4.0, tileGridSize=(8, 8))  # 提高 clipLimit
    else:
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    gray_enhanced = clahe.apply(gray)
    
    # 3. 去噪處理：減少圖片噪點，但保持文字清晰
    denoised = cv2.fastNlMeansDenoising(gray_enhanced, None, h=10, templateWindowSize=7, searchWindowSize=21)
    
    # 4. 銳化處理：使文字邊緣更清晰
    # 對於彎曲文字，使用更強的銳化
    if is_roi_curved_text:
        kernel_sharpen = np.array([[-1, -1, -1, -1, -1],
                                   [-1,  2,  2,  2, -1],
                                   [-1,  2,  8,  2, -1],
                                   [-1,  2,  2,  2, -1],
                                   [-1, -1, -1, -1, -1]]) / 8.0
    else:
        kernel_sharpen = np.array([[-1, -1, -1],
                                   [-1,  9, -1],
                                   [-1, -1, -1]])
    sharpened = cv2.filter2D(denoised, -1, kernel_sharpen)
    
    # 5. 結合處理結果：使用加權平均平衡去噪和銳化
    if is_roi_curved_text:
        processed_gray = cv2.addWeighted(denoised, 0.5, sharpened, 0.5, 0)  # 更偏向銳化
    else:
        processed_gray = cv2.addWeighted(denoised, 0.6, sharpened, 0.4, 0)
    
    # 6. 對比度增強：使用 gamma 校正
    # 對於彎曲文字，使用更強的對比度增強
    if is_roi_curved_text:
        gamma = 1.3  # 提高 gamma 值
    else:
        gamma = 1.2
    inv_gamma = 1.0 / gamma
    table = np.array([((i / 255.0) ** inv_gamma) * 255 for i in np.arange(0, 256)]).astype("uint8")
    processed_gray = cv2.LUT(processed_gray, table)
    
    # 7. 針對彎曲文字的額外處理：對比度拉伸
    if is_roi_curved_text:
        # 使用自適應對比度拉伸，進一步增強文字與背景的對比
        processed_gray = cv2.convertScaleAbs(processed_gray, alpha=1.15, beta=5)
    
    # 8. 轉回 BGR 格式（保持三通道，PaddleOCR 需要）
    img_processed = cv2.cvtColor(processed_gray, cv2.COLOR_GRAY2BGR)
    
    return img_processed


def get_chinese_font(size=20):
    """獲取支持中文的字體"""
    font_paths = [
        "C:/Windows/Fonts/msyh.ttc",  # 微軟雅黑
        "C:/Windows/Fonts/simhei.ttf",  # 黑體
        "C:/Windows/Fonts/simsun.ttc",  # 宋體
    ]
    
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                return ImageFont.truetype(font_path, size)
            except:
                continue
    
    return ImageFont.load_default()


class PaddleOCRGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("PaddleOCR 文字檢測與辨識系統")
        self.root.geometry("1400x900")
        
        # OCR 模型（延遲初始化）
        self.ocr = None  # PaddleOCR（用於識別）
        self.craft_reader = None  # EasyOCR（用於 CRAFT 檢測）
        self.actual_device = None  # 記錄實際使用的設備類型（'GPU' 或 'CPU'）
        self.current_image_path = None
        self.current_image = None
        self.original_image = None  # 保存原始圖片
        self.image_with_results = None  # 保存帶結果的圖片
        self.current_results = []
        self.zoom_factor = 1.0  # 縮放比例
        
        # ROI 相關變數
        self.roi_mode = False  # ROI 選擇模式
        self.roi_start = None  # ROI 起始座標（圖片座標）
        self.roi_end = None  # ROI 結束座標（圖片座標）
        self.roi_coords = None  # ROI 在原始圖片中的座標 (x1, y1, x2, y2)
        self.roi_angle = 0.0  # ROI 旋轉角度（度）
        self.roi_rect_id = None  # Canvas 上 ROI 矩形的 ID
        
        # 批量處理相關變數
        self.input_folder_path = None  # 輸入資料夾路徑
        self.output_folder_path = None  # 輸出資料夾路徑
        self.batch_processing = False  # 是否正在批量處理
        self.stop_batch_flag = threading.Event()  # 停止批量處理的標誌
        self.batch_progress = {'current': 0, 'total': 0}  # 批量處理進度信息
        
        # 創建界面
        self.create_widgets()
        
        # 狀態標籤
        self.status_label.config(text="就緒 - 請選擇圖片開始辨識")
    
    def create_widgets(self):
        """創建界面組件"""
        # 頂部工具欄
        toolbar = tk.Frame(self.root, bg='#f0f0f0', height=60)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        # 選擇圖片按鈕
        btn_select = tk.Button(toolbar, text="選擇圖片", command=self.select_image,
                              bg='#4CAF50', fg='white', font=('Arial', 12, 'bold'),
                              padx=20, pady=10)
        btn_select.pack(side=tk.LEFT, padx=5)
        
        # 辨識按鈕
        btn_recognize = tk.Button(toolbar, text="開始辨識", command=self.start_recognition,
                                 bg='#2196F3', fg='white', font=('Arial', 12, 'bold'),
                                 padx=20, pady=10, state=tk.DISABLED)
        btn_recognize.pack(side=tk.LEFT, padx=5)
        self.btn_recognize = btn_recognize
        
        # ROI 選擇按鈕
        btn_roi = tk.Button(toolbar, text="選擇 ROI", command=self.toggle_roi_mode,
                            bg='#FF9800', fg='white', font=('Arial', 12, 'bold'),
                            padx=20, pady=10)
        btn_roi.pack(side=tk.LEFT, padx=5)
        self.btn_roi = btn_roi
        
        # 清除 ROI 按鈕
        btn_clear_roi = tk.Button(toolbar, text="清除 ROI", command=self.clear_roi,
                                 bg='#FF5722', fg='white', font=('Arial', 12, 'bold'),
                                 padx=20, pady=10)
        btn_clear_roi.pack(side=tk.LEFT, padx=5)
        
        # 清除結果按鈕
        btn_clear = tk.Button(toolbar, text="清除結果", command=self.clear_results,
                             bg='#f44336', fg='white', font=('Arial', 12, 'bold'),
                             padx=20, pady=10)
        btn_clear.pack(side=tk.LEFT, padx=5)
        
        # 狀態標籤
        self.status_label = tk.Label(toolbar, text="就緒", font=('Arial', 10),
                                    bg='#f0f0f0', anchor='w')
        self.status_label.pack(side=tk.LEFT, padx=20, fill=tk.X, expand=True)
        
        # 進度條
        self.progress = ttk.Progressbar(toolbar, mode='indeterminate')
        self.progress.pack(side=tk.RIGHT, padx=5)
        
        # 批量處理區域
        batch_frame = tk.LabelFrame(self.root, text="批量處理", font=('Arial', 10, 'bold'))
        batch_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 輸入資料夾選擇區域
        input_folder_frame = tk.Frame(batch_frame)
        input_folder_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Label(input_folder_frame, text="輸入資料夾:", font=('Arial', 9), width=12, anchor='w').pack(side=tk.LEFT, padx=5)
        self.input_folder_entry = tk.Entry(input_folder_frame, font=('Arial', 9))
        self.input_folder_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        btn_browse_input = tk.Button(input_folder_frame, text="瀏覽", command=self.select_input_folder,
                                     font=('Arial', 9), width=8)
        btn_browse_input.pack(side=tk.LEFT, padx=5)
        
        # 輸出資料夾選擇區域
        output_folder_frame = tk.Frame(batch_frame)
        output_folder_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Label(output_folder_frame, text="結果保存:", font=('Arial', 9), width=12, anchor='w').pack(side=tk.LEFT, padx=5)
        self.output_folder_entry = tk.Entry(output_folder_frame, font=('Arial', 9))
        self.output_folder_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        btn_browse_output = tk.Button(output_folder_frame, text="辨識結果保存", command=self.select_output_folder,
                                     font=('Arial', 9), width=12)
        btn_browse_output.pack(side=tk.LEFT, padx=5)
        
        # 批量處理按鈕和進度顯示
        batch_control_frame = tk.Frame(batch_frame)
        batch_control_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.btn_batch_process = tk.Button(batch_control_frame, text="批次處理", command=self.start_batch_processing,
                                          bg='#4CAF50', fg='white', font=('Arial', 10, 'bold'),
                                          padx=15, pady=5)
        self.btn_batch_process.pack(side=tk.LEFT, padx=5)
        
        self.btn_stop_batch = tk.Button(batch_control_frame, text="停止處理", command=self.stop_batch_processing,
                                        bg='#f44336', fg='white', font=('Arial', 10, 'bold'),
                                        padx=15, pady=5, state=tk.DISABLED)
        self.btn_stop_batch.pack(side=tk.LEFT, padx=5)
        
        # 進度顯示
        self.batch_progress_label = tk.Label(batch_control_frame, text="就緒", font=('Arial', 9),
                                             anchor='w', justify=tk.LEFT)
        self.batch_progress_label.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        
        # 批量處理進度條
        self.batch_progress_bar = ttk.Progressbar(batch_control_frame, mode='determinate', length=200)
        self.batch_progress_bar.pack(side=tk.RIGHT, padx=5)
        
        # 主內容區域
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 左側：圖片顯示區域
        left_frame = tk.Frame(main_frame, bg='white', relief=tk.SUNKEN, bd=2)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # 圖片標籤
        img_label_frame = tk.LabelFrame(left_frame, text="圖片預覽", font=('Arial', 10, 'bold'))
        img_label_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 縮放控制按鈕
        zoom_frame = tk.Frame(img_label_frame)
        zoom_frame.pack(fill=tk.X, padx=5, pady=2)
        
        tk.Label(zoom_frame, text="縮放:", font=('Arial', 9)).pack(side=tk.LEFT, padx=5)
        btn_zoom_out = tk.Button(zoom_frame, text="縮小 (-)", command=self.zoom_out,
                                font=('Arial', 8), width=8)
        btn_zoom_out.pack(side=tk.LEFT, padx=2)
        
        self.zoom_label = tk.Label(zoom_frame, text="100%", font=('Arial', 9), width=8)
        self.zoom_label.pack(side=tk.LEFT, padx=2)
        
        btn_zoom_in = tk.Button(zoom_frame, text="放大 (+)", command=self.zoom_in,
                               font=('Arial', 8), width=8)
        btn_zoom_in.pack(side=tk.LEFT, padx=2)
        
        btn_zoom_reset = tk.Button(zoom_frame, text="重置", command=self.zoom_reset,
                                  font=('Arial', 8), width=8)
        btn_zoom_reset.pack(side=tk.LEFT, padx=2)
        
        # 圖片顯示區域（帶滾動條）
        img_canvas_frame = tk.Frame(img_label_frame)
        img_canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        self.img_canvas = tk.Canvas(img_canvas_frame, bg='white')
        img_scrollbar_v = tk.Scrollbar(img_canvas_frame, orient=tk.VERTICAL, command=self.img_canvas.yview)
        img_scrollbar_h = tk.Scrollbar(img_canvas_frame, orient=tk.HORIZONTAL, command=self.img_canvas.xview)
        self.img_canvas.configure(yscrollcommand=img_scrollbar_v.set, xscrollcommand=img_scrollbar_h.set)
        
        # 綁定滾輪縮放
        self.img_canvas.bind("<MouseWheel>", self.on_mousewheel)
        self.img_canvas.bind("<Button-4>", self.on_mousewheel)  # Linux
        self.img_canvas.bind("<Button-5>", self.on_mousewheel)  # Linux
        
        # 綁定 ROI 選擇事件
        self.img_canvas.bind("<Button-1>", self.on_canvas_click)
        self.img_canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.img_canvas.bind("<ButtonRelease-1>", self.on_canvas_release)
        
        self.img_canvas.focus_set()
        
        img_scrollbar_v.pack(side=tk.RIGHT, fill=tk.Y)
        img_scrollbar_h.pack(side=tk.BOTTOM, fill=tk.X)
        self.img_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 右側：結果顯示區域
        right_frame = tk.Frame(main_frame, width=400)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(5, 0))
        right_frame.pack_propagate(False)
        
        # ROI 控制面板
        roi_control_frame = tk.LabelFrame(right_frame, text="ROI 控制", font=('Arial', 10, 'bold'))
        roi_control_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # ROI 狀態顯示
        self.roi_status_label = tk.Label(roi_control_frame, text="未選擇 ROI", font=('Arial', 9),
                                         anchor='w', justify=tk.LEFT)
        self.roi_status_label.pack(fill=tk.X, padx=5, pady=2)
        
        # 旋轉角度控制
        angle_frame = tk.Frame(roi_control_frame)
        angle_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Label(angle_frame, text="旋轉角度:", font=('Arial', 9)).pack(side=tk.LEFT, padx=5)
        
        self.angle_var = tk.DoubleVar(value=0.0)
        angle_scale = tk.Scale(angle_frame, from_=-45, to=45, orient=tk.HORIZONTAL,
                              variable=self.angle_var, resolution=0.5,
                              command=self.on_angle_change, length=200)
        angle_scale.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        
        self.angle_label = tk.Label(angle_frame, text="0.0°", font=('Arial', 9), width=6)
        self.angle_label.pack(side=tk.LEFT, padx=5)
        
        # 角度輸入框（精確控制）
        angle_entry_frame = tk.Frame(roi_control_frame)
        angle_entry_frame.pack(fill=tk.X, padx=5, pady=2)
        
        tk.Label(angle_entry_frame, text="角度:", font=('Arial', 9)).pack(side=tk.LEFT, padx=5)
        self.angle_entry = tk.Entry(angle_entry_frame, width=10, font=('Arial', 9))
        self.angle_entry.pack(side=tk.LEFT, padx=5)
        self.angle_entry.insert(0, "0.0")
        self.angle_entry.bind("<Return>", self.on_angle_entry_change)
        
        btn_apply_angle = tk.Button(angle_entry_frame, text="應用", command=self.on_angle_entry_change,
                                    font=('Arial', 8), width=6)
        btn_apply_angle.pack(side=tk.LEFT, padx=5)
        
        # 模型信息顯示區域
        model_info_frame = tk.LabelFrame(right_frame, text="模型信息", font=('Arial', 10, 'bold'))
        model_info_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # 檢測模型版本
        det_model_frame = tk.Frame(model_info_frame)
        det_model_frame.pack(fill=tk.X, padx=5, pady=2)
        tk.Label(det_model_frame, text="檢測模型:", font=('Arial', 9), width=10, anchor='w').pack(side=tk.LEFT)
        self.det_model_label = tk.Label(det_model_frame, text="未初始化", font=('Arial', 9),
                                        anchor='w', fg='#666')
        self.det_model_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        # 辨識模型版本
        rec_model_frame = tk.Frame(model_info_frame)
        rec_model_frame.pack(fill=tk.X, padx=5, pady=2)
        tk.Label(rec_model_frame, text="辨識模型:", font=('Arial', 9), width=10, anchor='w').pack(side=tk.LEFT)
        self.rec_model_label = tk.Label(rec_model_frame, text="未初始化", font=('Arial', 9),
                                        anchor='w', fg='#666')
        self.rec_model_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        # 辨識結果標籤
        result_label_frame = tk.LabelFrame(right_frame, text="辨識結果", font=('Arial', 10, 'bold'))
        result_label_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 統計信息
        stats_frame = tk.Frame(result_label_frame)
        stats_frame.pack(fill=tk.X, padx=5, pady=5)
        
        self.stats_label = tk.Label(stats_frame, text="尚未辨識", font=('Arial', 9),
                                    anchor='w', justify=tk.LEFT)
        self.stats_label.pack(fill=tk.X)
        
        # 文字顯示區域（帶滾動條）
        text_frame = tk.Frame(result_label_frame)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 文字顯示（使用 ScrolledText）
        self.text_display = scrolledtext.ScrolledText(text_frame, wrap=tk.WORD,
                                                      font=('Microsoft YaHei', 11),
                                                      bg='#fafafa', fg='#333')
        self.text_display.pack(fill=tk.BOTH, expand=True)
        
        # 複製按鈕
        btn_copy = tk.Button(result_label_frame, text="複製文字", command=self.copy_text,
                            bg='#9C27B0', fg='white', font=('Arial', 10))
        btn_copy.pack(pady=5)
    
    def check_gpu_available(self):
        """檢測 GPU 是否可用
        
        Returns:
            bool: True 表示 GPU 可用，False 表示只能使用 CPU
        """
        try:
            import paddle
            
            # 檢查 PaddlePaddle 是否編譯了 CUDA 支持
            is_cuda_compiled = paddle.is_compiled_with_cuda()
            if not is_cuda_compiled:
                print("[GPU 檢測] PaddlePaddle 未編譯 CUDA 支持，將使用 CPU")
                return False
            
            # 檢查是否有可用的 GPU
            try:
                gpu_count = paddle.device.cuda.device_count()
                if gpu_count > 0:
                    # 嘗試獲取 GPU 信息
                    try:
                        gpu_name = paddle.device.cuda.get_device_name(0)
                        print(f"[GPU 檢測] 檢測到 {gpu_count} 個 GPU，使用 GPU 0: {gpu_name}")
                    except:
                        print(f"[GPU 檢測] 檢測到 {gpu_count} 個 GPU，將使用 GPU")
                    return True
                else:
                    print("[GPU 檢測] 未檢測到可用的 GPU，將使用 CPU")
                    return False
            except Exception as e:
                print(f"[GPU 檢測] 檢查 GPU 時發生錯誤: {e}，將使用 CPU")
                return False
                
        except ImportError:
            print("[GPU 檢測] 無法導入 paddle，將使用 CPU")
            return False
        except Exception as e:
            print(f"[GPU 檢測] GPU 檢測失敗: {e}，將使用 CPU")
            return False
    
    def detect_device_type(self):
        """檢測 PaddleOCR 使用的設備類型（CPU 或 GPU）
        
        Returns:
            tuple: (det_device, rec_device) - 檢測模型和辨識模型的設備類型
        """
        det_device = "未知"
        rec_device = "未知"
        
        try:
            import paddle
            
            # 檢查 PaddlePaddle 是否編譯了 CUDA 支持
            is_cuda_compiled = paddle.is_compiled_with_cuda()
            
            # 檢查是否有可用的 GPU
            is_gpu_available = False
            if is_cuda_compiled:
                try:
                    gpu_count = paddle.device.cuda.device_count()
                    if gpu_count > 0:
                        is_gpu_available = True
                except Exception:
                    is_gpu_available = False
            
            # 如果 GPU 可用，檢查當前使用的設備
            if is_gpu_available:
                try:
                    # 獲取當前設備
                    current_device = paddle.device.get_device()
                    if current_device.startswith('gpu'):
                        # 使用 GPU
                        det_device = "GPU"
                        rec_device = "GPU"
                    else:
                        # 使用 CPU
                        det_device = "CPU"
                        rec_device = "CPU"
                except Exception:
                    # 如果無法獲取當前設備，優先使用記錄的實際設備類型
                    # 如果沒有記錄，保守地假設使用 CPU（因為 GPU 可能初始化失敗）
                    if hasattr(self, 'actual_device') and self.actual_device is not None:
                        det_device = self.actual_device
                        rec_device = self.actual_device
                    else:
                        # 無法確定時，保守地假設使用 CPU
                        det_device = "CPU"
                        rec_device = "CPU"
            else:
                # GPU 不可用，使用 CPU
                det_device = "CPU"
                rec_device = "CPU"
                
        except ImportError:
            # 無法導入 paddle，默認為 CPU
            det_device = "CPU"
            rec_device = "CPU"
        except Exception:
            # 其他錯誤，默認為 CPU
            det_device = "CPU"
            rec_device = "CPU"
        
        return det_device, rec_device
    
    def update_model_info(self):
        """更新模型信息顯示"""
        if self.ocr is not None:
            # 優先使用記錄的實際設備類型，如果沒有則嘗試檢測
            if self.actual_device is not None:
                device_str = self.actual_device
            else:
                # 如果沒有記錄，嘗試檢測（向後兼容）
                det_device, rec_device = self.detect_device_type()
                device_str = det_device  # 使用檢測到的設備類型
            
            self.det_model_label.config(text=f"PP-OCRv5 (DBNet) - {device_str}")
            self.rec_model_label.config(text=f"PP-OCRv5 (SVTR) - {device_str}")
        else:
            self.det_model_label.config(text="未初始化")
            self.rec_model_label.config(text="未初始化")
    
    def initialize_ocr(self):
        """初始化 OCR 模型（延遲載入）"""
        # 初始化 PaddleOCR（用於識別）
        if self.ocr is None:
            try:
                # 檢測 GPU 可用性，優先使用 GPU
                use_gpu = self.check_gpu_available()
                
                if use_gpu:
                    self.root.after(0, self.update_status, "正在初始化 PaddleOCR 識別模型（GPU 模式）...")
                else:
                    self.root.after(0, self.update_status, "正在初始化 PaddleOCR 識別模型（CPU 模式）...")
                
                # 嘗試使用 GPU 初始化，如果失敗則回退到 CPU
                # PaddleOCR 3.x 使用 device 參數而不是 use_gpu
                device = 'gpu:0' if use_gpu else 'cpu'
                try:
                    self.ocr = PaddleOCR(
                        device=device,  # 使用 device 參數：'gpu:0' 或 'cpu'
                        use_doc_orientation_classify=False,
                        use_doc_unwarping=False,
                        use_textline_orientation=True,  # 啟用文字行方向檢測
                        lang='ch',  # 支援中文和英文
                        ocr_version='PP-OCRv5',  # 使用 PP-OCRv5（server 版本，最高精度）
                        # 調整檢測參數以提升對完整圖片的檢測靈敏度
                        text_det_limit_side_len=1920,  # 增加檢測時的最大邊長（預設 960），避免大圖片被過度縮放
                        text_det_limit_type='max',     # 使用最大邊限制
                        text_det_thresh=0.2,           # 降低檢測閾值（預設 0.3），檢測更多文字
                        text_det_box_thresh=0.5,       # 降低檢測框閾值（預設 0.6），保留更多檢測框
                        text_det_unclip_ratio=2.0      # 保持預設的 unclip 比例
                    )
                    # 記錄實際使用的設備類型
                    self.actual_device = "GPU" if use_gpu else "CPU"
                    device_str = self.actual_device
                    print(f"[設備確認] PaddleOCR 初始化成功，實際使用設備: {device_str}")
                    self.root.after(0, self.update_status, f"PaddleOCR 識別模型初始化完成（{device_str} 模式）")
                except Exception as gpu_error:
                    # 如果 GPU 初始化失敗，嘗試使用 CPU
                    if use_gpu:
                        print(f"[警告] GPU 初始化失敗: {gpu_error}，嘗試使用 CPU 模式")
                        self.root.after(0, self.update_status, "GPU 初始化失敗，正在切換到 CPU 模式...")
                        self.ocr = PaddleOCR(
                            device='cpu',  # 強制使用 CPU
                            use_doc_orientation_classify=False,
                            use_doc_unwarping=False,
                            use_textline_orientation=True,
                            lang='ch',
                            ocr_version='PP-OCRv5',
                            text_det_limit_side_len=1920,
                            text_det_limit_type='max',
                            text_det_thresh=0.2,
                            text_det_box_thresh=0.5,
                            text_det_unclip_ratio=2.0
                        )
                        # 記錄實際使用的設備類型為 CPU（因為 GPU 初始化失敗）
                        self.actual_device = "CPU"
                        print(f"[設備確認] GPU 初始化失敗，實際使用設備: CPU")
                        self.root.after(0, self.update_status, "PaddleOCR 識別模型初始化完成（CPU 模式）")
                    else:
                        # CPU 模式也失敗，拋出錯誤
                        raise
                
                # 更新模型信息顯示
                self.root.after(0, self.update_model_info)
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("錯誤", f"初始化 PaddleOCR 模型失敗: {str(e)}"))
                raise
        
        # 初始化 EasyOCR（用於 CRAFT 檢測，可選）
        # 注意：目前代碼主要使用 PaddleOCR，EasyOCR 為可選依賴
        if self.craft_reader is None and EASYOCR_AVAILABLE:
            try:
                self.root.after(0, self.update_status, "正在初始化 CRAFT 檢測模型...")
                # 檢查是否有可攜包模型目錄
                easyocr_model_dir = None
                if _portable_models_dir:
                    easyocr_portable = _portable_models_dir / 'easyocr'
                    if easyocr_portable.exists() and easyocr_portable.is_dir():
                        easyocr_model_dir = str(easyocr_portable)
                        print(f"[EasyOCR] 使用可攜包模型目錄: {easyocr_model_dir}")
                
                # 初始化 EasyOCR，使用 detector=True, recognizer=True
                # 雖然我們只使用檢測功能，但 recognizer 必須為 True，因為 detect 方法內部可能需要它
                # 我們會使用 detect() 方法而不是 readtext() 方法來只獲取檢測框
                if easyocr_model_dir:
                    self.craft_reader = easyocr.Reader(
                        ['ch_sim', 'en'], 
                        gpu=False, 
                        detector=True, 
                        recognizer=True,
                        model_storage_directory=easyocr_model_dir
                    )
                else:
                    self.craft_reader = easyocr.Reader(['ch_sim', 'en'], gpu=False, detector=True, recognizer=True)
                self.root.after(0, self.update_status, "CRAFT 檢測模型初始化完成")
            except Exception as e:
                # EasyOCR 初始化失敗不影響主要功能，只記錄警告
                print(f"[警告] EasyOCR 初始化失敗: {str(e)}，將僅使用 PaddleOCR")
                self.root.after(0, self.update_status, "EasyOCR 初始化失敗，將僅使用 PaddleOCR")
                self.craft_reader = None  # 標記為不可用
        elif not EASYOCR_AVAILABLE:
            # EasyOCR 未安裝不影響主要功能，只顯示提示信息
            print("[提示] EasyOCR 未安裝，將僅使用 PaddleOCR 進行辨識")
            print("[提示] 如需使用 EasyOCR 的 CRAFT 檢測功能，請執行: pip install easyocr")
            self.root.after(0, self.update_status, "EasyOCR 未安裝，將僅使用 PaddleOCR")
    
    def select_image(self):
        """選擇圖片文件"""
        file_path = filedialog.askopenfilename(
            title="選擇圖片",
            filetypes=[
                ("圖片文件", "*.jpg *.jpeg *.png *.bmp *.gif *.tiff"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            self.current_image_path = file_path
            self.load_image_preview(file_path)
            self.btn_recognize.config(state=tk.NORMAL)
            self.status_label.config(text=f"已選擇: {os.path.basename(file_path)}")
    
    def load_image_preview(self, image_path):
        """載入圖片預覽"""
        try:
            # 讀取圖片
            img = Image.open(image_path)
            self.original_image = img.copy()
            self.current_image = img.copy()
            
            # 重置縮放比例和 ROI
            self.zoom_factor = 1.0
            self.clear_roi()
            
            # 更新圖片顯示
            self.update_image_display()
            
        except Exception as e:
            messagebox.showerror("錯誤", f"無法載入圖片: {str(e)}")
    
    def start_recognition(self):
        """開始辨識（在新線程中執行）"""
        if not self.current_image_path:
            messagebox.showwarning("警告", "請先選擇圖片")
            return
        
        # 禁用按鈕
        self.btn_recognize.config(state=tk.DISABLED)
        self.progress.start()
        self.status_label.config(text="正在初始化模型和辨識中...")
        
        # 在新線程中執行辨識
        thread = threading.Thread(target=self.recognize_image, daemon=True)
        thread.start()
    
    def safe_predict(self, img_bgr, max_retries=2):
        """安全的 PaddleOCR predict 調用，帶重試機制
        
        Args:
            img_bgr: BGR 格式的圖片（numpy array）
            max_retries: 最大重試次數（預設 2，即最多嘗試 3 次）
            
        Returns:
            PaddleOCR 的預測結果
            
        Raises:
            Exception: 如果所有重試都失敗
        """
        import time
        
        # 驗證輸入數據
        if img_bgr is None or img_bgr.size == 0:
            raise ValueError("輸入圖片為空")
        
        if len(img_bgr.shape) != 3 or img_bgr.shape[2] != 3:
            raise ValueError(f"輸入圖片格式不正確，期望 BGR 格式，實際: {img_bgr.shape}")
        
        # 確保數據類型正確
        if img_bgr.dtype != np.uint8:
            img_bgr = img_bgr.astype(np.uint8)
        
        # 確保圖片是連續的內存布局
        if not img_bgr.flags['C_CONTIGUOUS']:
            img_bgr = np.ascontiguousarray(img_bgr)
        
        last_error = None
        for attempt in range(max_retries + 1):
            try:
                if attempt > 0:
                    # 重試前等待一小段時間，讓資源有時間釋放
                    time.sleep(0.1)
                    print(f"[重試] 第 {attempt + 1} 次嘗試預測...")
                
                # 執行預測
                result = self.ocr.predict(input=img_bgr)
                return result
                
            except RuntimeError as e:
                last_error = e
                error_msg = str(e)
                print(f"[預測錯誤] 嘗試 {attempt + 1}/{max_retries + 1}: {error_msg}")
                
                # 如果是 "Unknown exception"，可能是內部狀態問題，嘗試清理
                if "Unknown exception" in error_msg or "unknown" in error_msg.lower():
                    if attempt < max_retries:
                        # 嘗試清理 GPU 記憶體（如果使用 GPU）
                        try:
                            import paddle
                            if paddle.is_compiled_with_cuda():
                                paddle.device.cuda.empty_cache()
                                print("[清理] 已清理 GPU 快取")
                        except Exception:
                            pass
                        continue
                
                # 其他錯誤，直接重試
                if attempt < max_retries:
                    continue
                else:
                    raise
                    
            except Exception as e:
                last_error = e
                print(f"[預測錯誤] 嘗試 {attempt + 1}/{max_retries + 1}: {type(e).__name__}: {str(e)}")
                if attempt < max_retries:
                    continue
                else:
                    raise
        
        # 如果所有重試都失敗
        if last_error:
            raise last_error
        else:
            raise RuntimeError("預測失敗：未知錯誤")
    
    def recognize_image(self):
        """執行圖片辨識（混合方案：CRAFT 檢測 + PaddleOCR 識別）"""
        try:
            # 初始化模型（如果尚未初始化）
            self.initialize_ocr()
            
            # 讀取圖片
            self.root.after(0, self.update_status, "正在讀取圖片...")
            img_array = np.array(self.original_image)
            
            # 確保是 BGR 格式（OpenCV 格式）
            if len(img_array.shape) == 3 and img_array.shape[2] == 3:
                img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
            else:
                img_bgr = img_array
            
            # 保存原始圖片用於顯示
            original_img_bgr = img_bgr.copy()
            
            # 如果有 ROI，裁剪並旋轉圖片
            roi_offset = (0, 0)  # ROI 相對於原圖的偏移量
            rotation_applied = False  # 是否應用了旋轉
            original_roi_size = None  # 旋轉前的 ROI 尺寸（用於座標轉換）
            
            if self.roi_coords:
                x1, y1, x2, y2 = self.roi_coords
                h, w = img_bgr.shape[:2]
                
                # 確保座標在圖片範圍內
                x1 = max(0, min(int(x1), w))
                y1 = max(0, min(int(y1), h))
                x2 = max(0, min(int(x2), w))
                y2 = max(0, min(int(y2), h))
                
                # 確保 x1 < x2, y1 < y2
                if x1 > x2:
                    x1, x2 = x2, x1
                if y1 > y2:
                    y1, y2 = y2, y1
                
                # 檢查 ROI 是否有效
                if x2 - x1 < 10 or y2 - y1 < 10:
                    self.root.after(0, lambda: messagebox.showwarning("警告", "ROI 區域太小，無法進行辨識"))
                    self.root.after(0, self.recognition_complete)
                    return
                
                # 添加邊距（10% 的區域大小，最小 20 像素）
                # 增加邊距以確保文字區域完整包含在ROI內
                roi_width = abs(x2 - x1)
                roi_height = abs(y2 - y1)
                padding_x = max(int(roi_width * 0.10), 20)
                padding_y = max(int(roi_height * 0.10), 20)
                
                # 應用邊距
                x1_padded = max(0, x1 - padding_x)
                y1_padded = max(0, y1 - padding_y)
                x2_padded = min(w, x2 + padding_x)
                y2_padded = min(h, y2 + padding_y)
                
                # 裁剪圖片
                img_bgr_roi = img_bgr[y1_padded:y2_padded, x1_padded:x2_padded]
                
                # 檢查裁剪後的圖片是否有效
                if img_bgr_roi.size == 0 or img_bgr_roi.shape[0] == 0 or img_bgr_roi.shape[1] == 0:
                    self.root.after(0, lambda: messagebox.showerror("錯誤", "ROI 區域裁剪失敗，請重新選擇"))
                    self.root.after(0, self.recognition_complete)
                    return
                
                roi_offset = (x1_padded, y1_padded)
                
                # 保存旋轉前的尺寸（用於座標轉換）
                original_roi_size = (img_bgr_roi.shape[1], img_bgr_roi.shape[0])  # (width, height)
                
                # 如果設定了旋轉角度，進行旋轉校正
                if abs(self.roi_angle) > 0.1:
                    self.root.after(0, self.update_status, f"正在旋轉 ROI 區域（角度: {self.roi_angle:.1f}°）...")
                    img_bgr_roi = self.rotate_image(img_bgr_roi, self.roi_angle)
                    rotation_applied = True
                
                # 使用裁剪後的 ROI 圖片
                img_bgr = img_bgr_roi
                self.root.after(0, self.update_status, f"已裁剪到 ROI 區域 ({x1},{y1})-({x2},{y2})，尺寸: {img_bgr.shape[1]}x{img_bgr.shape[0]}，邊距: ({padding_x},{padding_y})")
            
            # 圖片預處理：改善彎曲、傾斜和反光文字的辨識
            # 對於 ROI 和完整圖片，都使用相同的預處理參數
            is_roi_region = self.roi_coords is not None
            self.root.after(0, self.update_status, "正在預處理圖片...")
            # 使用與完整圖片相同的預處理參數（is_roi_curved_text=False）
            img_bgr_processed = preprocess_image_for_ocr(img_bgr, enable_preprocessing=True, is_roi_curved_text=False)
            
            # 對於 ROI 區域，直接使用 PaddleOCR 進行檢測和識別
            if is_roi_region:
                self.root.after(0, self.update_status, "ROI 區域：直接使用 PaddleOCR 進行檢測和識別...")
                # 使用安全的 predict 方法（帶重試機制）
                rec_result = self.safe_predict(img_bgr_processed)
                
                results = []
                if rec_result and len(rec_result) > 0:
                    rec_res = rec_result[0]
                    rec_texts = rec_res.get('rec_texts', [])
                    rec_scores = rec_res.get('rec_scores', [])
                    dt_polys = rec_res.get('dt_polys', [])  # PaddleOCR 的檢測框
                    
                    # 如果有檢測框，使用檢測框；否則使用整個 ROI 區域
                    if dt_polys and len(dt_polys) > 0:
                        # 使用 PaddleOCR 的檢測框
                        for idx, poly in enumerate(dt_polys):
                            if idx < len(rec_texts):
                                text = rec_texts[idx]
                                score = float(rec_scores[idx]) if idx < len(rec_scores) else 0.0
                                
                                # 轉換座標回原圖
                                if rotation_applied and original_roi_size:
                                    # 使用與旋轉相反方向的角度將座標轉回原 ROI
                                    poly = self.reverse_rotate_coords(poly, original_roi_size, -self.roi_angle)
                                
                                # 加上 ROI 偏移量
                                adjusted_poly = []
                                for point in poly:
                                    adjusted_poly.append([int(point[0] + roi_offset[0]), int(point[1] + roi_offset[1])])
                                poly = adjusted_poly
                                
                                results.append({
                                    'bbox': poly,
                                    'text': text,
                                    'confidence': score
                                })
                    else:
                        # 如果 PaddleOCR 也沒有檢測框，但可能有識別結果，使用整個 ROI 作為邊界框
                        if rec_texts and len(rec_texts) > 0:
                            # 使用整個 ROI 區域作為邊界框
                            h_roi, w_roi = img_bgr_processed.shape[:2]
                            # 計算 ROI 在原圖中的座標
                            if rotation_applied and original_roi_size:
                                # 如果旋轉了，使用原始 ROI 尺寸
                                orig_w, orig_h = original_roi_size
                                poly = [[0, 0], [orig_w, 0], [orig_w, orig_h], [0, orig_h]]
                            else:
                                poly = [[0, 0], [w_roi, 0], [w_roi, h_roi], [0, h_roi]]
                            
                            # 轉換回原圖座標
                            adjusted_poly = []
                            for point in poly:
                                adjusted_poly.append([int(point[0] + roi_offset[0]), int(point[1] + roi_offset[1])])
                            
                            # 合併所有識別的文字
                            combined_text = ' '.join(rec_texts) if len(rec_texts) > 1 else rec_texts[0]
                            avg_score = sum(rec_scores) / len(rec_scores) if rec_scores else 0.0
                            
                            results.append({
                                'bbox': adjusted_poly,
                                'text': combined_text,
                                'confidence': avg_score
                            })
                
                self.current_results = results
                img_with_results = self.draw_results_on_image(original_img_bgr, results)
                self.image_with_results = Image.fromarray(cv2.cvtColor(img_with_results, cv2.COLOR_BGR2RGB))
                self.root.after(0, self.update_results, results)
                self.root.after(0, self.display_image_with_results)
                return
            
            # 步驟 1：使用 PaddleOCR 進行文字檢測和識別（完整圖片）
            # 由於 ROI 模式證明 PaddleOCR 可以檢測到 "R21" 等白色實體塊印刷字，
            # 因此對完整圖片也使用 PaddleOCR 進行檢測和識別
            self.root.after(0, self.update_status, "正在使用 PaddleOCR 進行文字檢測和識別...")
            
            # 使用安全的 predict 方法（帶重試機制）
            rec_result = self.safe_predict(img_bgr_processed)
            
            results = []
            if rec_result and len(rec_result) > 0:
                rec_res = rec_result[0]
                rec_texts = rec_res.get('rec_texts', [])
                rec_scores = rec_res.get('rec_scores', [])
                dt_polys = rec_res.get('dt_polys', [])  # PaddleOCR 的檢測框
                
                # 使用 PaddleOCR 的檢測框和識別結果
                for idx, poly in enumerate(dt_polys):
                    if idx < len(rec_texts):
                        text = rec_texts[idx]
                        score = float(rec_scores[idx]) if idx < len(rec_scores) else 0.0
                        
                        # 轉換為標準格式
                        poly_formatted = [[int(p[0]), int(p[1])] for p in poly]
                        
                        results.append({
                            'bbox': poly_formatted,
                            'text': text,
                            'confidence': score
                        })
            
            self.current_results = results
            
            # 繪製檢測框和文字（在原圖上）
            img_with_results = self.draw_results_on_image(original_img_bgr, results)
            self.image_with_results = Image.fromarray(cv2.cvtColor(img_with_results, cv2.COLOR_BGR2RGB))
            
            # 更新界面
            self.root.after(0, self.update_results, results)
            self.root.after(0, self.display_image_with_results)
            
        except Exception as e:
            import traceback
            error_msg = f"辨識失敗: {str(e)}\n詳細資訊:\n{traceback.format_exc()}"
            self.root.after(0, lambda: messagebox.showerror("錯誤", error_msg))
        finally:
            self.root.after(0, self.recognition_complete)
    
    def draw_results_on_image(self, img_bgr, results):
        """在圖片上繪製檢測框和文字"""
        if not results:
            return img_bgr
        
        # 先用 OpenCV 繪製所有檢測框
        output_img = img_bgr.copy()
        for result in results:
            bbox = result['bbox']
            if bbox is not None:
                poly = np.array(bbox, dtype=np.int32)
                cv2.polylines(output_img, [poly], True, (0, 255, 0), 2)
        
        # 轉換為 PIL Image 以便繪製中文文字
        output_img_rgb = cv2.cvtColor(output_img, cv2.COLOR_BGR2RGB)
        pil_img = Image.fromarray(output_img_rgb)
        draw = ImageDraw.Draw(pil_img)
        
        # 獲取中文字體
        font = get_chinese_font(size=20)
        
        # 繪製文字標籤
        for result in results:
            bbox = result['bbox']
            text = result['text']
            score = result['confidence']
            
            if bbox is not None:
                # 轉換為 numpy array
                poly = np.array(bbox, dtype=np.int32)
                
                # 在框的上方顯示文字和置信度
                top_left = tuple(poly[0])
                display_text = f"{text} ({score:.2f})"
                
                # 確保文字不會超出圖片邊界
                text_y = max(top_left[1] - 25, 5)
                text_x = top_left[0]
                
                # 獲取文字邊界框
                bbox_text = draw.textbbox((text_x, text_y), display_text, font=font)
                padding = 3
                
                # 繪製文字背景（綠色背景）
                draw.rectangle(
                    [(bbox_text[0] - padding, bbox_text[1] - padding), 
                     (bbox_text[2] + padding, bbox_text[3] + padding)],
                    fill=(0, 255, 0),
                    outline=(0, 200, 0)
                )
                
                # 繪製文字（白色文字）
                draw.text(
                    (text_x, text_y),
                    display_text,
                    fill=(255, 255, 255),
                    font=font
                )
        
        # 轉回 numpy array
        return cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
    
    def update_status(self, message):
        """更新狀態標籤"""
        self.status_label.config(text=message)
    
    def recognition_complete(self):
        """辨識完成"""
        self.progress.stop()
        self.btn_recognize.config(state=tk.NORMAL)
        self.status_label.config(text="辨識完成")
    
    def update_results(self, results):
        """更新辨識結果顯示"""
        # 更新統計信息
        if results:
            total_text = len(results)
            avg_confidence = sum(r['confidence'] for r in results) / total_text if total_text > 0 else 0
            self.stats_label.config(
                text=f"檢測到 {total_text} 個文字區域 | 平均置信度: {avg_confidence:.2%}"
            )
        else:
            self.stats_label.config(text="未檢測到文字")
        
        # 更新文字顯示
        self.text_display.delete(1.0, tk.END)
        if results:
            for i, result in enumerate(results, 1):
                text = result['text']
                confidence = result['confidence']
                self.text_display.insert(tk.END, f"{i}. {text} (置信度: {confidence:.2%})\n")
        else:
            self.text_display.insert(tk.END, "未檢測到文字")
    
    def display_image_with_results(self):
        """顯示帶有檢測結果的圖片"""
        if self.image_with_results:
            self.current_image = self.image_with_results.copy()
            self.update_image_display()
    
    def update_image_display(self):
        """更新圖片顯示"""
        if self.current_image is None:
            return
        
        # 計算縮放後的尺寸
        width, height = self.current_image.size
        scaled_width = int(width * self.zoom_factor)
        scaled_height = int(height * self.zoom_factor)
        
        # 縮放圖片
        scaled_image = self.current_image.resize((scaled_width, scaled_height), Image.Resampling.LANCZOS)
        
        # 轉換為 PhotoImage
        photo = ImageTk.PhotoImage(scaled_image)
        
        # 更新 Canvas
        self.img_canvas.delete("all")
        self.img_canvas.create_image(0, 0, anchor=tk.NW, image=photo)
        self.img_canvas.configure(scrollregion=self.img_canvas.bbox("all"))
        
        # 保存引用（避免被垃圾回收）
        self.img_canvas.image = photo
        
        # 如果有 ROI，重新繪製 ROI 框
        if self.roi_coords:
            self.draw_roi_on_canvas()
        
        # 更新縮放標籤
        self.zoom_label.config(text=f"{int(self.zoom_factor * 100)}%")
    
    def zoom_in(self):
        """放大圖片"""
        self.zoom_factor *= 1.2
        self.update_image_display()
    
    def zoom_out(self):
        """縮小圖片"""
        self.zoom_factor /= 1.2
        if self.zoom_factor < 0.1:
            self.zoom_factor = 0.1
        self.update_image_display()
    
    def zoom_reset(self):
        """重置縮放"""
        self.zoom_factor = 1.0
        self.update_image_display()
    
    def on_mousewheel(self, event):
        """處理滾輪縮放"""
        if event.delta > 0 or event.num == 4:
            self.zoom_in()
        else:
            self.zoom_out()
    
    def clear_results(self):
        """清除結果"""
        self.current_results = []
        self.image_with_results = None
        if self.original_image:
            self.current_image = self.original_image.copy()
            self.update_image_display()
        self.text_display.delete(1.0, tk.END)
        self.stats_label.config(text="尚未辨識")
        self.status_label.config(text="結果已清除")
    
    def copy_text(self):
        """複製文字到剪貼板"""
        text = self.text_display.get(1.0, tk.END).strip()
        if text:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            messagebox.showinfo("成功", "文字已複製到剪貼板")
        else:
            messagebox.showwarning("警告", "沒有可複製的文字")
    
    def toggle_roi_mode(self):
        """切換 ROI 選擇模式"""
        self.roi_mode = not self.roi_mode
        if self.roi_mode:
            self.btn_roi.config(text="取消選擇 ROI", bg='#E91E63')
            self.status_label.config(text="ROI 模式：請在圖片上拖動滑鼠選擇區域")
        else:
            self.btn_roi.config(text="選擇 ROI", bg='#FF9800')
            self.status_label.config(text="已退出 ROI 模式")
    
    def clear_roi(self):
        """清除 ROI"""
        self.roi_mode = False
        self.roi_start = None
        self.roi_end = None
        self.roi_coords = None
        self.roi_angle = 0.0
        self.angle_var.set(0.0)
        self.angle_entry.delete(0, tk.END)
        self.angle_entry.insert(0, "0.0")
        if self.roi_rect_id:
            self.img_canvas.delete(self.roi_rect_id)
            self.roi_rect_id = None
        self.btn_roi.config(text="選擇 ROI", bg='#FF9800')
        self.roi_status_label.config(text="未選擇 ROI")
        if self.original_image:
            self.current_image = self.original_image.copy()
            self.update_image_display()
    
    def canvas_to_image_coords(self, canvas_x, canvas_y):
        """將 Canvas 座標轉換為原始圖片座標"""
        if self.current_image is None:
            return None, None
        
        # 獲取 Canvas 的滾動位置（使用 canvasx/canvasy 獲取可見區域的左上角座標）
        canvas_scroll_x = self.img_canvas.canvasx(0)
        canvas_scroll_y = self.img_canvas.canvasy(0)
        
        # 計算實際的 Canvas 座標（考慮滾動）
        # 注意：canvasx/canvasy 已經考慮了滾動，所以這裡需要加上滾動偏移
        actual_x = canvas_x + canvas_scroll_x
        actual_y = canvas_y + canvas_scroll_y
        
        # 轉換為原始圖片座標（考慮縮放）
        # 使用浮點數計算以提高精度
        img_x = actual_x / self.zoom_factor
        img_y = actual_y / self.zoom_factor
        
        # 確保座標在圖片範圍內
        width, height = self.current_image.size
        img_x = max(0, min(int(round(img_x)), width - 1))
        img_y = max(0, min(int(round(img_y)), height - 1))
        
        return img_x, img_y
    
    def draw_roi_on_canvas(self):
        """在 Canvas 上繪製 ROI 框（考慮旋轉）"""
        if not self.roi_coords:
            return
        
        # 刪除舊的 ROI 框
        if self.roi_rect_id:
            self.img_canvas.delete(self.roi_rect_id)
            self.roi_rect_id = None
        
        x1, y1, x2, y2 = self.roi_coords
        
        # 計算中心點
        center_x = (x1 + x2) / 2
        center_y = (y1 + y2) / 2
        
        # 計算四個角點（相對於中心）
        width = abs(x2 - x1)
        height = abs(y2 - y1)
        half_w = width / 2
        half_h = height / 2
        
        # 四個角點（未旋轉）
        corners = [
            [-half_w, -half_h],  # 左上
            [half_w, -half_h],   # 右上
            [half_w, half_h],    # 右下
            [-half_w, half_h]    # 左下
        ]
        
        # 如果有旋轉角度，旋轉角點
        if abs(self.roi_angle) > 0.1:
            import math
            angle_rad = math.radians(self.roi_angle)
            cos_a = math.cos(angle_rad)
            sin_a = math.sin(angle_rad)
            
            rotated_corners = []
            for corner in corners:
                rx = corner[0] * cos_a - corner[1] * sin_a
                ry = corner[0] * sin_a + corner[1] * cos_a
                rotated_corners.append([rx, ry])
            corners = rotated_corners
        
        # 轉換為 Canvas 座標（使用絕對座標，避免因滾動偏移）
        canvas_corners = []
        for corner in corners:
            img_x = center_x + corner[0]
            img_y = center_y + corner[1]
            
            canvas_x = int(img_x * self.zoom_factor)
            canvas_y = int(img_y * self.zoom_factor)
            
            canvas_corners.append((canvas_x, canvas_y))
        
        # 繪製旋轉後的矩形（使用多邊形）
        if len(canvas_corners) == 4:
            self.roi_rect_id = self.img_canvas.create_polygon(
                canvas_corners[0][0], canvas_corners[0][1],
                canvas_corners[1][0], canvas_corners[1][1],
                canvas_corners[2][0], canvas_corners[2][1],
                canvas_corners[3][0], canvas_corners[3][1],
                outline='red', width=2, fill='', tags="roi"
            )
    
    def on_canvas_click(self, event):
        """Canvas 點擊事件（開始選擇 ROI）"""
        if not self.roi_mode:
            return
        
        # 轉換為圖片座標
        img_x, img_y = self.canvas_to_image_coords(event.x, event.y)
        if img_x is None or img_y is None:
            return
        
        self.roi_start = (img_x, img_y)
        self.roi_end = None
    
    def on_canvas_drag(self, event):
        """Canvas 拖動事件（繪製 ROI 矩形）"""
        if not self.roi_mode or self.roi_start is None:
            return
        
        # 轉換為圖片座標
        img_x, img_y = self.canvas_to_image_coords(event.x, event.y)
        if img_x is None or img_y is None:
            return
        
        self.roi_end = (img_x, img_y)
        
        # 刪除舊的矩形
        if self.roi_rect_id:
            self.img_canvas.delete(self.roi_rect_id)
            self.roi_rect_id = None
        
        # 計算 Canvas 座標（使用絕對座標，避免因滾動偏移）
        canvas_x1 = int(self.roi_start[0] * self.zoom_factor)
        canvas_y1 = int(self.roi_start[1] * self.zoom_factor)
        canvas_x2 = int(img_x * self.zoom_factor)
        canvas_y2 = int(img_y * self.zoom_factor)
        
        # 繪製臨時矩形
        self.roi_rect_id = self.img_canvas.create_rectangle(
            canvas_x1, canvas_y1, canvas_x2, canvas_y2,
            outline='red', width=2, dash=(5, 5), tags="roi"
        )
    
    def on_canvas_release(self, event):
        """Canvas 釋放事件（完成 ROI 選擇）"""
        if not self.roi_mode or self.roi_start is None:
            return
        
        # 轉換為圖片座標
        img_x, img_y = self.canvas_to_image_coords(event.x, event.y)
        if img_x is None or img_y is None:
            return
        
        self.roi_end = (img_x, img_y)
        
        # 確保座標順序正確
        x1 = min(self.roi_start[0], self.roi_end[0])
        y1 = min(self.roi_start[1], self.roi_end[1])
        x2 = max(self.roi_start[0], self.roi_end[0])
        y2 = max(self.roi_start[1], self.roi_end[1])
        
        # 檢查 ROI 是否有效（至少 20x20 像素，提高最小尺寸要求）
        if abs(x2 - x1) < 20 or abs(y2 - y1) < 20:
            messagebox.showwarning("警告", f"ROI 區域太小（{abs(x2-x1)}x{abs(y2-y1)}），請選擇至少 20x20 像素的區域")
            self.clear_roi()
            return
        
        # 確保座標在圖片範圍內
        if self.original_image:
            img_width, img_height = self.original_image.size
            x1 = max(0, min(x1, img_width - 1))
            y1 = max(0, min(y1, img_height - 1))
            x2 = max(0, min(x2, img_width - 1))
            y2 = max(0, min(y2, img_height - 1))
        
        # 保存 ROI 座標
        self.roi_coords = (x1, y1, x2, y2)
        
        # 退出 ROI 模式
        self.roi_mode = False
        self.btn_roi.config(text="選擇 ROI", bg='#FF9800')
        self.status_label.config(text=f"ROI 已選擇: ({x1},{y1}) - ({x2},{y2})，尺寸: {x2-x1}x{y2-y1}")
        self.roi_status_label.config(text=f"ROI: ({x1},{y1}) - ({x2},{y2}) | 角度: {self.roi_angle:.1f}°")
        
        # 重新繪製 ROI 框（確保正確顯示）
        self.draw_roi_on_canvas()
    
    def on_angle_change(self, value):
        """角度滑桿變化事件"""
        try:
            angle = float(value)
            self.roi_angle = angle
            self.angle_label.config(text=f"{angle:.1f}°")
            self.angle_entry.delete(0, tk.END)
            self.angle_entry.insert(0, f"{angle:.1f}")
            
            # 更新 ROI 狀態
            if self.roi_coords:
                x1, y1, x2, y2 = self.roi_coords
                self.roi_status_label.config(text=f"ROI: ({x1},{y1}) - ({x2},{y2}) | 角度: {angle:.1f}°")
            
            # 重新繪製 ROI 框
            if self.roi_coords:
                self.draw_roi_on_canvas()
        except:
            pass
    
    def on_angle_entry_change(self, event=None):
        """角度輸入框變化事件"""
        try:
            angle = float(self.angle_entry.get())
            # 限制角度範圍
            angle = max(-45, min(45, angle))
            self.roi_angle = angle
            self.angle_var.set(angle)
            self.angle_label.config(text=f"{angle:.1f}°")
            self.angle_entry.delete(0, tk.END)
            self.angle_entry.insert(0, f"{angle:.1f}")
            
            # 更新 ROI 狀態
            if self.roi_coords:
                x1, y1, x2, y2 = self.roi_coords
                self.roi_status_label.config(text=f"ROI: ({x1},{y1}) - ({x2},{y2}) | 角度: {angle:.1f}°")
            
            # 重新繪製 ROI 框
            if self.roi_coords:
                self.draw_roi_on_canvas()
        except ValueError:
            messagebox.showerror("錯誤", "請輸入有效的數字")
            self.angle_entry.delete(0, tk.END)
            self.angle_entry.insert(0, f"{self.roi_angle:.1f}")
    
    def rotate_image(self, img_bgr, angle):
        """旋轉圖片（以中心為旋轉點）"""
        import math
        
        h, w = img_bgr.shape[:2]
        center = (w // 2, h // 2)
        
        # 計算旋轉矩陣
        rotation_matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
        
        # 計算旋轉後的邊界框
        cos = abs(rotation_matrix[0, 0])
        sin = abs(rotation_matrix[0, 1])
        new_w = int((h * sin) + (w * cos))
        new_h = int((h * cos) + (w * sin))
        
        # 調整旋轉矩陣的平移部分
        rotation_matrix[0, 2] += (new_w / 2) - center[0]
        rotation_matrix[1, 2] += (new_h / 2) - center[1]
        
        # 執行旋轉
        rotated = cv2.warpAffine(img_bgr, rotation_matrix, (new_w, new_h),
                                 flags=cv2.INTER_LINEAR,
                                 borderMode=cv2.BORDER_CONSTANT,
                                 borderValue=(255, 255, 255))
        
        return rotated
    
    def reverse_rotate_coords(self, coords, original_size, angle):
        """將旋轉後的座標轉換回旋轉前的座標
        
        這個函數使用與 rotate_image 相同的旋轉邏輯來反向轉換座標。
        旋轉是以圖片中心為旋轉點，並且會擴展畫布以容納旋轉後的圖片。
        
        Args:
            coords: 旋轉後圖片上的座標列表 [[x1, y1], [x2, y2], ...]
            original_size: 旋轉前圖片的尺寸 (width, height)
            angle: 旋轉角度（度數，順時針為正）
            
        Returns:
            旋轉前圖片上的座標列表
        """
        import math
        
        # 明確處理 None / 空，避免 numpy array 的布林歧義
        if coords is None or len(coords) == 0:
            return coords
        
        # 若 coords 是 numpy array，轉為 Python list 以避免布林判斷歧義
        try:
            if hasattr(coords, "tolist"):
                coords = coords.tolist()
        except Exception:
            pass
        
        original_w, original_h = original_size
        
        # 計算旋轉後的圖片尺寸（與 rotate_image 中的計算一致）
        angle_rad = math.radians(angle)
        cos = abs(math.cos(angle_rad))
        sin = abs(math.sin(angle_rad))
        rotated_w = int((original_h * sin) + (original_w * cos))
        rotated_h = int((original_h * cos) + (original_w * sin))
        
        # 旋轉中心（在旋轉後的圖片中，位於新畫布的中心）
        rotated_center_x = rotated_w / 2.0
        rotated_center_y = rotated_h / 2.0
        
        # 原始圖片中心（在旋轉前的圖片中）
        original_center_x = original_w / 2.0
        original_center_y = original_h / 2.0
        
        # 反向旋轉矩陣（逆時針旋轉 -angle，即順時針旋轉 angle 的逆變換）
        reverse_angle_rad = math.radians(-angle)
        cos_rev = math.cos(reverse_angle_rad)
        sin_rev = math.sin(reverse_angle_rad)
        
        reversed_coords = []
        for point in coords:
            # 相對於旋轉後圖片中心的座標
            x_rel = point[0] - rotated_center_x
            y_rel = point[1] - rotated_center_y
            
            # 反向旋轉（使用旋轉矩陣的逆變換）
            x_rev = x_rel * cos_rev - y_rel * sin_rev
            y_rev = x_rel * sin_rev + y_rel * cos_rev
            
            # 轉換回原始圖片座標（相對於原始圖片中心）
            x_orig = x_rev + original_center_x
            y_orig = y_rev + original_center_y
            
            # 確保座標為整數並四捨五入
            reversed_coords.append([int(round(x_orig)), int(round(y_orig))])
        
        return reversed_coords
    
    def select_input_folder(self):
        """選擇輸入資料夾"""
        folder_path = filedialog.askdirectory(title="選擇輸入資料夾")
        if folder_path:
            self.input_folder_path = folder_path
            self.input_folder_entry.delete(0, tk.END)
            self.input_folder_entry.insert(0, folder_path)
    
    def select_output_folder(self):
        """選擇輸出資料夾"""
        folder_path = filedialog.askdirectory(title="選擇結果保存資料夾")
        if folder_path:
            self.output_folder_path = folder_path
            self.output_folder_entry.delete(0, tk.END)
            self.output_folder_entry.insert(0, folder_path)
    
    def scan_image_files(self, folder_path):
        """掃描資料夾內所有圖片文件並按文件名排序
        
        Args:
            folder_path: 資料夾路徑
            
        Returns:
            圖片文件路徑列表（按文件名排序）
        """
        image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.gif', '.tiff', '.tif'}
        image_files = []
        
        try:
            for filename in os.listdir(folder_path):
                file_path = os.path.join(folder_path, filename)
                if os.path.isfile(file_path):
                    _, ext = os.path.splitext(filename.lower())
                    if ext in image_extensions:
                        image_files.append(file_path)
            
            # 按文件名排序
            image_files.sort()
            return image_files
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("錯誤", f"掃描資料夾失敗: {str(e)}"))
            return []
    
    def start_batch_processing(self):
        """開始批量處理"""
        # 從 entry 中獲取輸入資料夾路徑（如果用戶直接輸入）
        input_path = self.input_folder_entry.get().strip()
        if input_path:
            self.input_folder_path = input_path
        
        # 檢查輸入資料夾
        if not self.input_folder_path or not os.path.exists(self.input_folder_path):
            messagebox.showwarning("警告", "請先選擇有效的輸入資料夾")
            return
        
        # 從 entry 中獲取輸出資料夾路徑（如果用戶直接輸入）
        output_path = self.output_folder_entry.get().strip()
        if output_path:
            self.output_folder_path = output_path
        
        # 檢查輸出資料夾
        if not self.output_folder_path:
            messagebox.showwarning("警告", "請先選擇結果保存資料夾")
            return
        
        # 創建輸出資料夾（如果不存在）
        try:
            os.makedirs(self.output_folder_path, exist_ok=True)
        except Exception as e:
            messagebox.showerror("錯誤", f"無法創建輸出資料夾: {str(e)}")
            return
        
        # 掃描圖片文件
        image_files = self.scan_image_files(self.input_folder_path)
        if not image_files:
            messagebox.showwarning("警告", "輸入資料夾中沒有找到圖片文件")
            return
        
        # 重置停止標誌
        self.stop_batch_flag.clear()
        self.batch_processing = True
        
        # 更新 UI 狀態
        self.btn_batch_process.config(state=tk.DISABLED)
        self.btn_stop_batch.config(state=tk.NORMAL)
        self.batch_progress_bar['maximum'] = len(image_files)
        self.batch_progress_bar['value'] = 0
        self.batch_progress = {'current': 0, 'total': len(image_files)}
        self.update_batch_progress(0, len(image_files))
        
        # 在新線程中執行批量處理
        thread = threading.Thread(target=self.batch_process_images, args=(image_files,), daemon=True)
        thread.start()
    
    def stop_batch_processing(self):
        """停止批量處理"""
        if self.batch_processing:
            self.stop_batch_flag.set()
            self.root.after(0, self.update_status, "正在停止批量處理...")
    
    def update_batch_progress(self, current, total):
        """更新批量處理進度顯示"""
        self.batch_progress = {'current': current, 'total': total}
        progress_text = f"第 {current} 張 / 總共 {total} 張"
        self.batch_progress_label.config(text=progress_text)
        self.batch_progress_bar['value'] = current
    
    def update_batch_display(self, img_with_results_pil, results, image_path):
        """更新批量處理時的圖片和文字顯示（線程安全）
        
        Args:
            img_with_results_pil: 帶有檢測結果的圖片（PIL Image，RGB 格式）
            results: 辨識結果列表
            image_path: 當前處理的圖片路徑
        """
        # 保存處理結果
        self.image_with_results = img_with_results_pil
        self.current_results = results
        self.current_image_path = image_path
        
        # 更新辨識結果文字顯示
        self.update_results(results)
        
        # 更新圖片預覽顯示
        self.display_image_with_results()
    
    def batch_process_images(self, image_files):
        """批量處理圖片（在後台線程中執行）
        
        Args:
            image_files: 圖片文件路徑列表
        """
        try:
            # 初始化 OCR 模型（如果尚未初始化）
            self.initialize_ocr()
            
            success_count = 0
            fail_count = 0
            failed_files = []
            
            # 遍歷所有圖片文件
            for idx, image_path in enumerate(image_files):
                # 檢查停止標誌
                if self.stop_batch_flag.is_set():
                    self.root.after(0, self.update_status, "批量處理已停止")
                    # 更新進度為當前已處理的數量
                    self.root.after(0, self.update_batch_progress, idx, len(image_files))
                    break
                
                # 更新進度
                self.root.after(0, self.update_batch_progress, idx + 1, len(image_files))
                self.root.after(0, self.update_status, f"正在處理: {os.path.basename(image_path)}")
                
                # 處理單張圖片
                try:
                    img_with_results_pil, results = self.process_single_image_for_batch(image_path, self.output_folder_path)
                    success_count += 1
                    
                    # 實時更新 UI 顯示（線程安全）
                    # 更新圖片預覽和辨識結果
                    self.root.after(0, self.update_batch_display, img_with_results_pil, results, image_path)
                    
                except Exception as e:
                    fail_count += 1
                    failed_files.append((os.path.basename(image_path), str(e)))
                    print(f"[批量處理] 處理失敗: {image_path}, 錯誤: {str(e)}")
            
            # 更新最終進度（如果沒有停止）
            if not self.stop_batch_flag.is_set():
                self.root.after(0, self.update_batch_progress, len(image_files), len(image_files))
            
            # 顯示統計信息
            was_stopped = self.stop_batch_flag.is_set()
            self.root.after(0, self.batch_processing_complete, success_count, fail_count, failed_files, was_stopped)
            
        except Exception as e:
            import traceback
            error_msg = f"批量處理失敗: {str(e)}\n詳細資訊:\n{traceback.format_exc()}"
            self.root.after(0, lambda: messagebox.showerror("錯誤", error_msg))
        finally:
            self.batch_processing = False
            self.root.after(0, self.btn_batch_process.config, {'state': tk.NORMAL})
            self.root.after(0, self.btn_stop_batch.config, {'state': tk.DISABLED})
    
    def process_single_image_for_batch(self, image_path, output_folder):
        """處理單張圖片（用於批量處理）
        
        Args:
            image_path: 圖片文件路徑
            output_folder: 輸出資料夾路徑
            
        Returns:
            tuple: (img_with_results_pil, results)
                - img_with_results_pil: 帶有檢測框和文字的圖片（PIL Image，RGB 格式）
                - results: 辨識結果列表 [{'bbox': ..., 'text': ..., 'confidence': ...}, ...]
        """
        try:
            # 讀取圖片
            img_array = np.array(Image.open(image_path))
            
            # 確保是 BGR 格式（OpenCV 格式）
            if len(img_array.shape) == 3 and img_array.shape[2] == 3:
                img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
            else:
                img_bgr = img_array
            
            # 保存原始圖片用於顯示
            original_img_bgr = img_bgr.copy()
            
            # 圖片預處理
            img_bgr_processed = preprocess_image_for_ocr(img_bgr, enable_preprocessing=True, is_roi_curved_text=False)
            
            # 使用安全的 predict 方法（帶重試機制）
            rec_result = self.safe_predict(img_bgr_processed)
            
            results = []
            if rec_result and len(rec_result) > 0:
                rec_res = rec_result[0]
                rec_texts = rec_res.get('rec_texts', [])
                rec_scores = rec_res.get('rec_scores', [])
                dt_polys = rec_res.get('dt_polys', [])
                
                # 使用 PaddleOCR 的檢測框和識別結果
                for idx, poly in enumerate(dt_polys):
                    if idx < len(rec_texts):
                        text = rec_texts[idx]
                        score = float(rec_scores[idx]) if idx < len(rec_scores) else 0.0
                        
                        # 轉換為標準格式
                        poly_formatted = [[int(p[0]), int(p[1])] for p in poly]
                        
                        results.append({
                            'bbox': poly_formatted,
                            'text': text,
                            'confidence': score
                        })
            
            # 繪製檢測框和文字（在原圖上）
            img_with_results_bgr = self.draw_results_on_image(original_img_bgr, results)
            
            # 轉換為 RGB 格式（用於顯示）
            img_with_results_rgb = cv2.cvtColor(img_with_results_bgr, cv2.COLOR_BGR2RGB)
            img_with_results_pil = Image.fromarray(img_with_results_rgb)
            
            # 保存結果圖片
            # 文件命名：原文件名 + _ocr + 原擴展名
            base_name = os.path.splitext(os.path.basename(image_path))[0]
            ext = os.path.splitext(image_path)[1]
            output_filename = f"{base_name}_ocr{ext}"
            output_path = os.path.join(output_folder, output_filename)
            
            # 保持原圖格式
            cv2.imwrite(output_path, img_with_results_bgr)
            
            # 返回處理結果（用於實時顯示）
            return img_with_results_pil, results
            
        except Exception as e:
            # 重新拋出異常，讓上層處理
            raise Exception(f"處理圖片 {os.path.basename(image_path)} 時發生錯誤: {str(e)}")
    
    def batch_processing_complete(self, success_count, fail_count, failed_files, was_stopped=False):
        """批量處理完成，顯示統計信息
        
        Args:
            success_count: 成功處理的數量
            fail_count: 失敗的數量
            failed_files: 失敗的文件列表
            was_stopped: 是否被用戶停止
        """
        if was_stopped:
            self.update_status("批量處理已停止")
            title = "批量處理已停止"
            message = f"批量處理已停止\n\n"
        else:
            self.update_status("批量處理完成")
            title = "批量處理完成"
            message = f"批量處理完成！\n\n"
        
        message += f"成功: {success_count} 張\n"
        message += f"失敗: {fail_count} 張\n"
        
        if failed_files:
            message += f"\n失敗的文件:\n"
            for filename, error in failed_files[:10]:  # 最多顯示10個失敗的文件
                message += f"  - {filename}: {error[:50]}...\n"
            if len(failed_files) > 10:
                message += f"  ... 還有 {len(failed_files) - 10} 個文件失敗\n"
        
        messagebox.showinfo(title, message)
    
def main():
    """主函數"""
    try:
        print("[啟動] 正在創建 GUI 窗口...")
        root = tk.Tk()
        print("[啟動] 正在初始化應用程序...")
        app = PaddleOCRGUI(root)
        print("[啟動] 應用程序初始化完成，進入主循環...")
        root.mainloop()
    except Exception as e:
        print(f"[錯誤] 程序執行時發生錯誤: {e}")
        import traceback
        traceback.print_exc()
        # 嘗試顯示錯誤對話框
        try:
            import tkinter.messagebox as mb
            mb.showerror("啟動錯誤", f"程序啟動失敗:\n{str(e)}\n\n詳細信息請查看控制台輸出")
        except:
            pass
        raise


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[啟動] 程序被用戶中斷")
    except Exception as e:
        print(f"\n[錯誤] 程序異常退出: {e}")
        import traceback
        traceback.print_exc()
        input("\n按 Enter 鍵退出...")

