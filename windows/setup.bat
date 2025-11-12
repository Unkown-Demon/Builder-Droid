@echo off
REM --- Sozlash skripti (Windows) ---
REM Bu skript Windows muhitida ishlash uchun mo'ljallangan.
REM Android SDK'ni o'rnatish qo'lda bajarilishi yoki boshqa vositalar (masalan, Chocolatey) orqali amalga oshirilishi kerak.

echo --- Android Builder Bot uchun Sozlash Boshlandi (Windows) ---

REM Loyiha ildiz papkasiga o'tish
cd ..

REM 1. Python kutubxonalarini o'rnatish
echo 1. Python kutubxonalarini o'rnatish...
pip install -r requirements.txt

if errorlevel 1 (
    echo XATO: Python kutubxonalarini o'rnatishda xatolik yuz berdi.
    pause
    exit /b 1
)
echo Python kutubxonalari muvaffaqiyatli o'rnatildi.

REM 2. Android SDK o'rnatish
echo 2. Android SDK o'rnatish...
echo Iltimos, Android Studio'ni o'rnating va ANDROID_SDK_ROOT muhit o'zgaruvchisini sozlang.
echo Masalan: set ANDROID_SDK_ROOT=C:\Users\YourUser\AppData\Local\Android\Sdk

echo --- Sozlash Yakunlandi ---
echo Botni ishga tushirish uchun: start.bat
pause
