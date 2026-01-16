@echo off
setlocal enabledelayedexpansion

REM 此腳本將可攜包中的模型複製到系統快取目錄
REM 執行位置：可攜包解壓後的根目錄

echo =========================================
echo 安裝 OCR 模型到系統快取目錄
echo =========================================
echo.

REM 取得腳本所在目錄（可攜包根目錄）
set BUNDLE_DIR=%~dp0
set MODELS_DIR=%BUNDLE_DIR%models

REM 檢查 models 目錄是否存在
if not exist "%MODELS_DIR%" (
    echo [錯誤] 找不到 models 目錄：%MODELS_DIR%
    echo 請確認此腳本位於可攜包解壓後的根目錄。
    pause
    exit /b 1
)

REM 目標快取目錄
set PADDLEX_TARGET=%USERPROFILE%\.paddlex
set EASYOCR_TARGET=%USERPROFILE%\.EasyOCR

echo [1/2] 複製 PaddleOCR 模型...
if exist "%MODELS_DIR%\paddlex" (
    echo     來源：%MODELS_DIR%\paddlex
    echo     目標：%PADDLEX_TARGET%
    if not exist "%PADDLEX_TARGET%" mkdir "%PADDLEX_TARGET%"
    xcopy "%MODELS_DIR%\paddlex\*" "%PADDLEX_TARGET%\" /e /i /y >nul
    if errorlevel 1 (
        echo     [失敗] 複製 PaddleOCR 模型時發生錯誤
    ) else (
        echo     [成功] PaddleOCR 模型已安裝
    )
) else (
    echo     [警告] 找不到 PaddleOCR 模型目錄
)

echo.
echo [2/2] 複製 EasyOCR 模型...
if exist "%MODELS_DIR%\easyocr" (
    echo     來源：%MODELS_DIR%\easyocr
    echo     目標：%EASYOCR_TARGET%
    if not exist "%EASYOCR_TARGET%" mkdir "%EASYOCR_TARGET%"
    xcopy "%MODELS_DIR%\easyocr\*" "%EASYOCR_TARGET%\" /e /i /y >nul
    if errorlevel 1 (
        echo     [失敗] 複製 EasyOCR 模型時發生錯誤
    ) else (
        echo     [成功] EasyOCR 模型已安裝
    )
) else (
    echo     [警告] 找不到 EasyOCR 模型目錄
)

echo.
echo =========================================
echo 模型安裝完成！
echo =========================================
echo 現在可以執行 app\OCR_GUI.exe 開始使用。
echo.
pause

endlocal

