"""
使用 EasyOCR 的替代版本（支援 Python 3.14）
如果 PaddlePaddle 無法安裝，可以使用此版本
"""
import gradio as gr
import cv2
import numpy as np
import easyocr
from PIL import Image
import os

# 初始化 EasyOCR（支援中文和英文）
print("正在初始化 EasyOCR...")
reader = easyocr.Reader(['ch_sim', 'en'], gpu=False)  # 使用中文簡體和英文
print("EasyOCR 初始化完成！")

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
    
    # 進行 OCR 辨識
    try:
        results = reader.readtext(img_bgr)
        
        # 繪製檢測框和文字
        output_img = img_bgr.copy()
        recognized_text = []
        
        if results:
            for (bbox, text, confidence) in results:
                # bbox 格式：[[x1, y1], [x2, y2], [x3, y3], [x4, y4]]
                # 繪製文字框
                bbox = np.array(bbox, dtype=np.int32)
                cv2.polylines(output_img, [bbox], True, (0, 255, 0), 2)
                
                # 在框的上方顯示文字和置信度
                top_left = tuple(bbox[0])
                cv2.putText(
                    output_img,
                    f"{text} ({confidence:.2f})",
                    (top_left[0], top_left[1] - 10),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 0),
                    2
                )
                
                recognized_text.append(f"{text} (置信度: {confidence:.2f})")
        
        # 轉換回 RGB 格式用於顯示
        output_img_rgb = cv2.cvtColor(output_img, cv2.COLOR_BGR2RGB)
        
        # 組合辨識結果文字
        result_text = "\n".join(recognized_text) if recognized_text else "未檢測到文字"
        
        return output_img_rgb, result_text
    
    except Exception as e:
        return None, f"處理錯誤: {str(e)}"

# 創建 Gradio 介面
with gr.Blocks(title="EasyOCR 文字檢測與辨識", theme=gr.themes.Soft()) as demo:
    gr.Markdown(
        """
        # EasyOCR 文字檢測與辨識工具
        
        使用 **EasyOCR** 進行文字檢測和辨識（支援 Python 3.14）
        
        ## 使用說明
        1. 上傳或選擇一張圖片
        2. 點擊「開始辨識」按鈕
        3. 查看檢測結果（綠色框標示檢測到的文字區域）
        4. 查看辨識結果文字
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
    print("正在啟動 EasyOCR 文字檢測與辨識應用...")
    print("首次運行時，EasyOCR 會自動下載模型，請稍候...")
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False
    )

