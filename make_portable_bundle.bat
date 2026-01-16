@echo off
setlocal enabledelayedexpansion

REM 根目錄（此批次檔所在目錄）
set BASE=%~dp0
set SRC=%BASE%dist
set BUNDLE=%BASE%portable_bundle
set OUTZIP=%BASE%portable_bundle.zip

REM 模型快取路徑（如有需帶走以離線使用）
set PADDLE_CACHE=%USERPROFILE%\.paddleocr
set PADDLEX_CACHE=%USERPROFILE%\.paddlex
set EASYOCR_CACHE=%USERPROFILE%\.EasyOCR

echo =========================================
echo 建立可攜包（含模型快取，如存在）
echo =========================================

REM 檢查 dist 是否已有 exe
if not exist "%SRC%\OCR_GUI.exe" (
    echo [錯誤] 找不到 %SRC%\OCR_GUI.exe ；請先完成 PyInstaller 打包。
    exit /b 1
)

REM 清理舊的可攜包目錄與 zip
if exist "%BUNDLE%" rmdir /s /q "%BUNDLE%"
if exist "%OUTZIP%" del /f /q "%OUTZIP%"

REM 建立目錄
mkdir "%BUNDLE%\app"
mkdir "%BUNDLE%\models"

echo [1/4] 複製應用程式檔案...
xcopy "%SRC%" "%BUNDLE%\app" /e /i /y >nul

echo [2/4] 複製 PaddleOCR 模型快取（若存在）...
set PADDLE_FOUND=0
if exist "%PADDLE_CACHE%" (
    xcopy "%PADDLE_CACHE%" "%BUNDLE%\models\paddleocr" /e /i /y >nul
    set PADDLE_FOUND=1
    echo    已複製 %PADDLE_CACHE%
)
if exist "%PADDLEX_CACHE%" (
    if not exist "%BUNDLE%\models\paddlex" mkdir "%BUNDLE%\models\paddlex"
    xcopy "%PADDLEX_CACHE%" "%BUNDLE%\models\paddlex" /e /i /y >nul
    set PADDLE_FOUND=1
    echo    已複製 %PADDLEX_CACHE%
)
if %PADDLE_FOUND%==0 (
    echo    未找到 PaddleOCR/PaddleX 模型快取，略過。
)

echo [3/4] 複製 EasyOCR 模型快取（若存在）...
if exist "%EASYOCR_CACHE%" (
    xcopy "%EASYOCR_CACHE%" "%BUNDLE%\models\easyocr" /e /i /y >nul
) else (
    echo    未找到 %EASYOCR_CACHE%，略過。
)

echo [4/5] 複製模型安裝腳本...
copy "%BASE%setup_models.bat" "%BUNDLE%\setup_models.bat" >nul

echo [5/5] 複製使用說明...
copy "%BASE%README_PORTABLE.txt" "%BUNDLE%\README_PORTABLE.txt" >nul

echo 建立壓縮檔...
powershell -NoLogo -Command "Compress-Archive -Path '%BUNDLE%\*' -DestinationPath '%OUTZIP%' -Force" 1>nul

echo 完成！可攜包路徑：
echo   %OUTZIP%
echo 如需離線部署，解壓 portable_bundle.zip 到目標電腦後，執行 app\OCR_GUI.exe

endlocal

