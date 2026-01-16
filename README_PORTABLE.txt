可攜包使用說明
================

此可攜包包含：
- app\OCR_GUI.exe：已打包的執行檔
- models\paddlex：PaddleOCR 模型快取（包含檢測、識別、文字方向等模型）
- models\easyocr：EasyOCR 模型快取（包含 CRAFT 檢測模型和中文識別模型）

在目標電腦使用步驟：
1. 將 portable_bundle.zip 解壓縮到任意資料夾（例如：C:\OCR_App）。
2. 直接執行 app\OCR_GUI.exe 開始使用。

【重要】自動模型安裝說明：
- 程式會自動檢測可攜包中的 models 目錄。
- 首次執行時，程式會自動將模型複製到系統快取目錄：
  * %USERPROFILE%\.paddlex（PaddleOCR 模型）
  * %USERPROFILE%\.EasyOCR（EasyOCR 模型）
- 首次執行可能需要幾秒鐘進行模型安裝，請耐心等待。
- 如果系統快取中已有模型，程式會跳過複製步驟，直接使用現有模型。
- 如果模型安裝失敗，程式會回退到嘗試從網路下載（需要網路連線）。

【備用選項】手動安裝模型：
- 如果需要手動安裝模型，可以執行解壓後資料夾內的 setup_models.bat。
- 此腳本會將 models 目錄中的模型複製到系統快取目錄。

注意事項：
- 若使用 GPU，需目標機具備相容的 NVIDIA 驅動與 CUDA（否則使用 CPU）。
- 若出現權限或防毒阻擋，請在目標機允許執行或解除封鎖檔案。
- 如需更新可攜包，請在原專案重新執行 make_portable_bundle.bat 生成新的 portable_bundle.zip。

