@echo off
REM --- Botni ishga tushirish skripti (Windows) ---

REM Loyiha ildiz papkasiga o'tish
cd ..

echo --- Android Builder Bot ishga tushmoqda ---

REM Botni ishga tushirish
python bot.py

if errorlevel 1 (
    echo XATO: Botni ishga tushirishda xatolik yuz berdi. Kodni yoki TELEGRAM_BOT_TOKEN'ni tekshiring.
    pause
    exit /b 1
)
