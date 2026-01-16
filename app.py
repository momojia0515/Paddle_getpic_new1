import gradio as gr
import cv2
import numpy as np
from paddleocr import PaddleOCR
from PIL import Image, ImageDraw, ImageFont
import os

def preprocess_image_for_ocr(img_bgr, enable_preprocessing=True):
    """
    圖片預處理函數，改善彎曲、傾斜和反光文字的辨識
    
    Args:
        img_bgr: BGR 格式的圖片（numpy array）
        enable_preprocessing: 是否啟用預處理（預設 True）
        
    Returns:
        預處理後的圖片（BGR 格式）
    """
    if not enable_preprocessing:
        return img_bgr
    
    # 1. 轉換為灰度圖進行處理
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    
    # 2. 去反光處理：使用 CLAHE (Contrast Limited Adaptive Histogram Equalization)
    # 這可以改善局部對比度，減少反光影響，特別適合處理輪胎側面的反光文字
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    gray_enhanced = clahe.apply(gray)
    
    # 3. 去噪處理：減少圖片噪點，但保持文字清晰
    denoised = cv2.fastNlMeansDenoising(gray_enhanced, None, h=10, templateWindowSize=7, searchWindowSize=21)
    
    # 4. 銳化處理：使文字邊緣更清晰，特別有助於辨識模糊或反光的文字
    kernel_sharpen = np.array([[-1, -1, -1],
                               [-1,  9, -1],
                               [-1, -1, -1]])
    sharpened = cv2.filter2D(denoised, -1, kernel_sharpen)
    
    # 5. 結合處理結果：使用加權平均平衡去噪和銳化
    # 去噪保留細節，銳化增強邊緣
    processed_gray = cv2.addWeighted(denoised, 0.6, sharpened, 0.4, 0)
    
    # 6. 對比度增強：進一步提升文字與背景的對比
    # 使用 gamma 校正來改善對比度
    gamma = 1.2
    inv_gamma = 1.0 / gamma
    table = np.array([((i / 255.0) ** inv_gamma) * 255 for i in np.arange(0, 256)]).astype("uint8")
    processed_gray = cv2.LUT(processed_gray, table)
    
    # 7. 轉回 BGR 格式（保持三通道，PaddleOCR 需要）
    img_processed = cv2.cvtColor(processed_gray, cv2.COLOR_GRAY2BGR)
    
    return img_processed

# 初始化 PaddleOCR
# PaddleOCR 3.3.2 使用新的 API
# 使用 PP-OCRv5 進行文字檢測和辨識（內建 DBNet 和 SVTR）
# 保持最高精度，不限制辨識能力

ocr = PaddleOCR(
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=True,  # 啟用文字行方向檢測，改善傾斜文字辨識
    lang='ch',  # 支援中文和英文
    ocr_version='PP-OCRv5',  # 使用 PP-OCRv5（server 版本，最高精度）
    # 不設置 text_det_limit_side_len，使用預設值以保持最佳精度
)

def process_image(image):
    """
    處理圖片進行文字檢測和辨識
    
    Args:
        image: PIL Image 或 numpy array
        
    Returns:
        tuple: (處理後的圖片, 辨識結果文字)
    """
    if image is None:
        return None, "請上傳圖片"
    
    # 轉換為 numpy array
    if isinstance(image, Image.Image):
        img_array = np.array(image)
    else:
        img_array = image
    
    # 確保是 BGR 格式（OpenCV 格式）
    if len(img_array.shape) == 3 and img_array.shape[2] == 3:
        # 如果是 RGB，轉換為 BGR
        img_bgr = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
    else:
        img_bgr = img_array
    
    # 保存原始圖片用於顯示
    original_img_bgr = img_bgr.copy()
    
    # 圖片預處理：改善彎曲、傾斜和反光文字的辨識
    img_bgr_processed = preprocess_image_for_ocr(img_bgr)
    
    # 不限制圖片尺寸，保持原始解析度以獲得最佳辨識精度
    # 進行 OCR 辨識
    try:
        # PaddleOCR 3.3.2 使用 predict() 方法（使用預處理後的圖片進行辨識）
        result = ocr.predict(input=img_bgr_processed)
        
        # 繪製檢測框和文字（使用原始圖片，不是預處理後的）
        output_img = original_img_bgr.copy()
        
        recognized_text = []
        
        # 處理結果（PaddleOCR 3.3.2 的返回格式）
        if result:
            res = result[0]  # 獲取第一個結果
            
            # 從結果中獲取數據
            dt_polys = res.get('dt_polys', [])  # 檢測框（多邊形）
            rec_texts = res.get('rec_texts', [])  # 識別的文字
            rec_scores = res.get('rec_scores', [])  # 置信度
            
            # 先用 OpenCV 繪製所有檢測框
            for poly in dt_polys:
                poly = np.array(poly, dtype=np.int32)
                cv2.polylines(output_img, [poly], True, (0, 255, 0), 2)
            
            # 轉換為 PIL Image 以便繪製中文文字
            output_img_rgb = cv2.cvtColor(output_img, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(output_img_rgb)
            draw = ImageDraw.Draw(pil_img)
            
            # 嘗試載入中文字體，如果失敗則使用預設字體
            try:
                # Windows 系統字體路徑
                font_paths = [
                    "C:/Windows/Fonts/msyh.ttc",  # 微軟雅黑
                    "C:/Windows/Fonts/simhei.ttf",  # 黑體
                    "C:/Windows/Fonts/simsun.ttc",  # 宋體
                ]
                font = None
                for font_path in font_paths:
                    if os.path.exists(font_path):
                        try:
                            font = ImageFont.truetype(font_path, 20)
                            break
                        except:
                            continue
                if font is None:
                    font = ImageFont.load_default()
            except:
                font = ImageFont.load_default()
            
            # 使用 PIL 繪製中文文字標籤
            for i, (poly, text, score) in enumerate(zip(dt_polys, rec_texts, rec_scores)):
                poly = np.array(poly, dtype=np.int32)
                top_left = tuple(poly[0])
                display_text = f"{text} ({score:.2f})"
                
                # 確保文字不會超出圖片邊界
                text_y = max(top_left[1] - 25, 5)
                text_x = top_left[0]
                
                # 獲取文字邊界框
                bbox = draw.textbbox((text_x, text_y), display_text, font=font)
                padding = 3
                
                # 繪製文字背景（綠色背景）
                draw.rectangle(
                    [(bbox[0] - padding, bbox[1] - padding), 
                     (bbox[2] + padding, bbox[3] + padding)],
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
                
                recognized_text.append(f"{text} (置信度: {score:.2f})")
        
        # 轉換回 numpy array
        output_img_rgb = np.array(pil_img)
        
        # 組合辨識結果文字
        result_text = "\n".join(recognized_text) if recognized_text else "未檢測到文字"
        
        return output_img_rgb, result_text
    
    except Exception as e:
        import traceback
        error_msg = f"處理錯誤: {str(e)}\n詳細資訊: {traceback.format_exc()}"
        return None, error_msg

# 創建 Gradio 介面
with gr.Blocks(title="PaddleOCR 文字檢測與辨識") as demo:
    gr.Markdown(
        """
        # PaddleOCR 文字檢測與辨識工具
        
        使用 **DBNet** 進行文字檢測，**SVTR** 進行文字辨識
        
        ## 使用說明
        1. 上傳或選擇一張圖片
        2. 點擊「開始辨識」按鈕
        3. 查看檢測結果（綠色框標示檢測到的文字區域）
        4. 查看辨識結果文字
        
        ## 特殊功能
        - ✅ **自動預處理**：改善彎曲、傾斜和反光文字的辨識
        - ✅ **文字行方向檢測**：自動處理傾斜文字
        - ✅ **去反光處理**：使用 CLAHE 增強對比度
        - ✅ **銳化處理**：使文字邊緣更清晰
        """
    )
    
    with gr.Row():
        with gr.Column():
            input_image = gr.Image(
                label="上傳圖片",
                type="numpy",
                height=400
            )
            process_btn = gr.Button("開始辨識", variant="primary", size="lg")
        
        with gr.Column():
            output_image = gr.Image(
                label="檢測結果（綠色框標示文字區域）",
                type="numpy",
                height=400
            )
            output_text = gr.Textbox(
                label="辨識結果",
                lines=10,
                placeholder="辨識的文字將顯示在這裡..."
            )
    
    # 範例圖片
    gr.Markdown("## 範例圖片")
    example_images = []
    if os.path.exists("1020729.jpg"):
        example_images.append("1020729.jpg")
    
    if example_images:
        gr.Examples(
            examples=example_images,
            inputs=input_image,
            label="點擊範例圖片快速載入"
        )
    
    # 綁定事件
    process_btn.click(
        fn=process_image,
        inputs=input_image,
        outputs=[output_image, output_text]
    )
    
    # 自動處理（當圖片上傳時自動辨識）
    input_image.change(
        fn=process_image,
        inputs=input_image,
        outputs=[output_image, output_text]
    )

if __name__ == "__main__":
    import socket
    
    print("正在啟動 PaddleOCR 文字檢測與辨識應用...")
    print("首次運行時，PaddleOCR 會自動下載模型，請稍候...")
    
    # 檢查端口是否可用，如果被占用則自動尋找其他端口
    def find_free_port(start_port=7860, max_attempts=10):
        for port in range(start_port, start_port + max_attempts):
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.bind(('0.0.0.0', port))
                    return port
            except OSError:
                continue
        return None
    
    port = find_free_port(7860)
    if port is None:
        print("警告：無法找到可用端口，使用預設端口 7860")
        port = 7860
    elif port != 7860:
        print(f"注意：端口 7860 已被占用，使用端口 {port}")
    
    demo.launch(
        server_name="0.0.0.0",
        server_port=port,
        share=False,
        theme=gr.themes.Soft(),
        inbrowser=True  # 自動打開瀏覽器
    )

