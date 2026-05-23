@echo off
title Shield AI - Kurulum ve Baslatma
color 0A

echo.
echo  ================================
echo   Shield AI - Baslatiliyor...
echo  ================================
echo.

python -m pip show streamlit >nul 2>&1
if %errorlevel% neq 0 (
    echo  Kutuphaneler kuruluyor, lutfen bekleyin...
    python -m pip install streamlit scikit-learn pandas joblib requests anthropic
    echo.
    echo  Kurulum tamamlandi!
    echo.
)

echo  Uygulama baslatiliyor...
python -m streamlit run app.py
pause