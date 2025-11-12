#!/bin/bash

# --- Sozlash skripti (Linux) ---
# Bu skript Android build muhitini va Python botini ishga tushirish uchun kerakli kutubxonalarni o'rnatadi.

echo "--- Android Builder Bot uchun Sozlash Boshlandi (Linux) ---"

# Skript papkasiga o'tish
cd "$(dirname "$0")"

# Loyiha ildiz papkasiga o'tish
cd ..

# Kerakli paketlarni o'rnatish (unzip)
sudo apt update && sudo apt install -y unzip

# 1. Python kutubxonalarini o'rnatish
echo "1. Python kutubxonalarini o'rnatish..."
sudo python3 -m pip install -r ../requirements.txt

if [ $? -ne 0 ]; then
    echo "XATO: Python kutubxonalarini o'rnatishda xatolik yuz berdi."
    exit 1
fi
echo "Python kutubxonalari muvaffaqiyatli o'rnatildi."

# 2. Android SDK o'rnatish (SDK Command-line Tools)
# Android SDK'ni o'rnatish uchun standart usulni qo'llaymiz.
ANDROID_SDK_ROOT="$HOME/android-sdk"
CMDLINE_TOOLS_URL="https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip"
CMDLINE_TOOLS_ZIP="cmdline-tools.zip"

echo "2. Android SDK Command-line Tools yuklab olinmoqda..."
mkdir -p "$ANDROID_SDK_ROOT"
wget -q --show-progress "$CMDLINE_TOOLS_URL" -O "$ANDROID_SDK_ROOT/$CMDLINE_TOOLS_ZIP"

if [ $? -ne 0 ]; then
    echo "XATO: Command-line Tools yuklab olishda xatolik yuz berdi."
    exit 1
fi

echo "Yuklab olindi. O'rnatilmoqda..."
unzip -q "$ANDROID_SDK_ROOT/$CMDLINE_TOOLS_ZIP" -d "$ANDROID_SDK_ROOT"
rm "$ANDROID_SDK_ROOT/$CMDLINE_TOOLS_ZIP"

# Tools papkasini to'g'ri joyga ko'chirish
mkdir -p "$ANDROID_SDK_ROOT/cmdline-tools/latest"
mv "$ANDROID_SDK_ROOT/cmdline-tools/"* "$ANDROID_SDK_ROOT/cmdline-tools/latest/" 2>/dev/null

# 3. Muhit o'zgaruvchilarini sozlash
echo "3. Muhit o'zgaruvchilari sozlanmoqda..."
export ANDROID_SDK_ROOT="$ANDROID_SDK_ROOT"
export PATH="$PATH:$ANDROID_SDK_ROOT/cmdline-tools/latest/bin:$ANDROID_SDK_ROOT/platform-tools"

# 4. Kerakli SDK paketlarini o'rnatish (Masalan, platform-tools va eng keng tarqalgan platforma)
echo "4. Kerakli SDK paketlari o'rnatilmoqda (platform-tools, platform-34)..."
SDK_MANAGER_PATH="$ANDROID_SDK_ROOT/cmdline-tools/latest/bin/sdkmanager"

yes | $SDK_MANAGER_PATH --licenses > /dev/null
$SDK_MANAGER_PATH "platform-tools" "platforms;android-34" "build-tools;34.0.0"

if [ $? -ne 0 ]; then
    echo "XATO: SDK paketlarini o'rnatishda xatolik yuz berdi. Internet aloqasini tekshiring."
    exit 1
fi

echo "Android build muhiti muvaffaqiyatli sozlandi."

# 5. Start skriptini ijro etishga ruxsat berish
chmod +x linux/start.sh 2>/dev/null

echo "--- Sozlash Yakunlandi ---"
echo "Botni ishga tushirish uchun: ./start.sh"
