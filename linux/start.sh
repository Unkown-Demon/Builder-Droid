#!/bin/bash

# --- Botni ishga tushirish skripti (Linux) ---

# Muhit o'zgaruvchilarini sozlash (setup.sh da o'rnatilgan bo'lishi kerak)

# Loyiha ildiz papkasiga o'tish
cd ..
export ANDROID_SDK_ROOT="$HOME/android-sdk"
export PATH="$PATH:$ANDROID_SDK_ROOT/cmdline-tools/latest/bin:$ANDROID_SDK_ROOT/platform-tools"

echo "--- Android Builder Bot ishga tushmoqda ---"

# Botni ishga tushirish
python3 bot.py

if [ $? -ne 0 ]; then
    echo "XATO: Botni ishga tushirishda xatolik yuz berdi. Kodni yoki TELEGRAM_BOT_TOKEN'ni tekshiring."
fi
