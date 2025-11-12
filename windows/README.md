# Windows Sozlamalari

Bu papkadagi skriptlar (setup.bat, start.bat) Windows muhitida ishlash uchun mo'ljallangan.

**DIQQAT:** Bu skriptlar faqat namuna hisoblanadi, chunki Windows muhitini to'liq sozlash (Android SDK o'rnatish) avtomatlashtirilgan sandbox muhitida imkonsiz.

## setup.bat (Namuna)

```batch
@echo off
echo --- Android Builder Bot uchun Sozlash Boshlandi (Windows) ---

:: 1. Python kutubxonalarini o'rnatish
echo 1. Python kutubxonalarini o'rnatish...
pip install -r ..\requirements.txt

:: 2. Android SDK o'rnatish
echo 2. Android SDK o'rnatish...
echo Iltimos, Android Studio'ni o'rnating va ANDROID_SDK_ROOT muhit o'zgaruvchisini sozlang.

echo --- Sozlash Yakunlandi ---
echo Botni ishga tushirish uchun: start.bat
```

## start.bat (Namuna)

```batch
@echo off
echo --- Android Builder Bot ishga tushmoqda ---

:: Botni ishga tushirish
python ..\bot.py
```

**Eslatma:** Haqiqiy Windows muhitida, `setup.bat` skripti Android SDK'ni yuklab olish va o'rnatish logikasini o'z ichiga olishi kerak. Bu jarayon odatda qo'lda bajariladigan qadamlarni talab qiladi yoki Chocolatey kabi paket menejerlari orqali amalga oshiriladi.
