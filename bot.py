import logging
import os
import subprocess
import re
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from git import Repo
from pathlib import Path

# Logging ni sozlash
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Global sozlamalar
BUILD_DIR = Path("build_projects")
BUILD_DIR.mkdir(exist_ok=True)

# --- Yordamchi funksiyalar ---

def is_git_url(url: str) -> bool:
    """Berilgan matn Git URL ekanligini tekshiradi."""
    # Oddiy tekshiruv: .git bilan tugashi yoki http/https bilan boshlanishi
    return re.match(r'^(git|http(s)?|ssh):\/\/.+\.git$', url) is not None or re.match(r'^https:\/\/github\.com\/[^\/]+\/[^\/]+$', url) is not None

def run_build(project_path: Path) -> tuple[bool, str]:
    """Berilgan loyiha papkasida Gradle build jarayonini boshlaydi."""
    try:
        # Gradle wrapper'ni ishga tushirish (Linux/macOS uchun)
        # Windows uchun alohida sozlash kerak bo'ladi, lekin bot Linux muhitida ishlaydi deb taxmin qilamiz
        gradle_command = [str(project_path / 'gradlew'), 'assembleRelease']
        
        # gradlew'ga ijro etish huquqini berish
        subprocess.run(['chmod', '+x', str(project_path / 'gradlew')], check=True, capture_output=True)

        result = subprocess.run(
            gradle_command,
            cwd=project_path,
            capture_output=True,
            text=True,
            check=True,
            timeout=600 # 10 daqiqa timeout
        )
        return True, result.stdout
    except subprocess.CalledProcessError as e:
        return False, f"Build xatosi:\n{e.stderr}"
    except FileNotFoundError:
        return False, "Loyihada 'gradlew' fayli topilmadi. Bu Android loyihasi emasga o'xshaydi."
    except subprocess.TimeoutExpired:
        return False, "Build jarayoni 10 daqiqadan oshib ketdi va to'xtatildi."
    except Exception as e:
        return False, f"Kutilmagan xato: {e}"

def find_apk(project_path: Path) -> Path | None:
    """Build qilingan APK faylini topadi."""
    # Odatda app/build/outputs/apk/release/*.apk joylashadi
    for path in project_path.glob('**/build/outputs/apk/release/*.apk'):
        return path
    for path in project_path.glob('**/build/outputs/apk/*/*.apk'): # Boshqa turlarni ham tekshirish
        return path
    return None

# --- Bot handler'lari ---

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/start buyrug'i uchun javob qaytaradi."""
    user = update.effective_user
    await update.message.reply_html(
        f"Salom {user.mention_html()}! Men Android loyihalarni build qila oladigan botman. \n\n"
        f"Menga **GitHub repozitoriyasining URL manzilini** yoki loyihaning **ZIP faylini** yuboring.",
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Oddiy xabarlarni (URL deb taxmin qilinadi) qayta ishlaydi."""
    url = update.message.text.strip()
    chat_id = update.effective_chat.id
    
    if not is_git_url(url):
        await update.message.reply_text("Kechirasiz, bu haqiqiy Git repozitoriyasi URL manziliga o'xshamaydi. Iltimos, to'g'ri URL yoki ZIP fayl yuboring.")
        return

    await update.message.reply_text(f"URL qabul qilindi: `{url}`. Loyiha klonlanmoqda...", parse_mode='Markdown')
    
    project_name = url.split('/')[-1].replace('.git', '')
    project_path = BUILD_DIR / f"{project_name}_{chat_id}"
    
    if project_path.exists():
        # Oldingi loyihani o'chirish
        import shutil
        shutil.rmtree(project_path)
        
    # Klonlash jarayonini xato bilan boshqarish
    try:
        # Repozitoriyani klonlash
        Repo.clone_from(url, project_path)
        await update.message.reply_text("Loyiha muvaffaqiyatli klonlandi. Build jarayoni boshlanmoqda...")
    except Exception as e:
        await update.message.reply_text(f"Klonlash jarayonida xato yuz berdi: {e}")
        return

    try:
        # Build qilish
        success, output = run_build(project_path)
        
        if success:
            apk_path = find_apk(project_path)
            if apk_path:
                await update.message.reply_text(f"Build muvaffaqiyatli yakunlandi! APK fayli topildi: `{apk_path.name}`. Yuborilmoqda...", parse_mode='Markdown')
                with open(apk_path, 'rb') as f:
                    await context.bot.send_document(chat_id=chat_id, document=f, filename=apk_path.name)
                await update.message.reply_text("APK fayli yuborildi. Rahmat!")
            else:
                await update.message.reply_text("Build muvaffaqiyatli yakunlandi, ammo APK fayli topilmadi. Loyiha tuzilmasini tekshiring.")
        else:
            await update.message.reply_text(f"Build jarayonida xato yuz berdi:\n\n```\n{output[:1000]}...\n```", parse_mode='Markdown')

    except Exception as e:
        await update.message.reply_text(f"Build jarayonida kutilmagan xato yuz berdi: {e}")
    finally:
        # Loyiha papkasini tozalash
        if project_path.exists():
            import shutil
            shutil.rmtree(project_path)
                await update.message.reply_text("Build muvaffaqiyatli yakunlandi, ammo APK fayli topilmadi. Loyiha tuzilmasini tekshiring.")
        else:
            await update.message.reply_text(f"Build jarayonida xato yuz berdi:\n\n```\n{output[:1000]}...\n```", parse_mode='Markdown')

    except Exception as e:
        await update.message.reply_text(f"Klonlash yoki build jarayonida kutilmagan xato yuz berdi: {e}")
    finally:
        # Loyiha papkasini tozalash
        if project_path.exists():
            import shutil
            shutil.rmtree(project_path)

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Fayllarni (ZIP deb taxmin qilinadi) qayta ishlaydi."""
    document = update.message.document
    chat_id = update.effective_chat.id
    
    if document.mime_type == 'application/zip':
        await update.message.reply_text("ZIP fayl qabul qilindi. Yuklab olinmoqda...")
        
        # Faylni yuklab olish
        file_id = document.file_id
        new_file = await context.bot.get_file(file_id)
        zip_path = BUILD_DIR / f"project_{chat_id}.zip"
        await new_file.download_to_drive(custom_path=zip_path)
        
        project_path = BUILD_DIR / f"project_{chat_id}_unzipped"
        
        if project_path.exists():
            import shutil
            shutil.rmtree(project_path)
            
        try:
            # ZIP faylni ochish
            import zipfile
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(project_path)
            
            await update.message.reply_text("ZIP fayl muvaffaqiyatli ochildi. Build jarayoni boshlanmoqda...")
            
            # Build qilish
            success, output = run_build(project_path)
            
            if success:
                apk_path = find_apk(project_path)
                if apk_path:
                    await update.message.reply_text(f"Build muvaffaqiyatli yakunlandi! APK fayli topildi: `{apk_path.name}`. Yuborilmoqda...", parse_mode='Markdown')
                    with open(apk_path, 'rb') as f:
                        await context.bot.send_document(chat_id=chat_id, document=f, filename=apk_path.name)
                    await update.message.reply_text("APK fayli yuborildi. Rahmat!")
                else:
                    await update.message.reply_text("Build muvaffaqiyatli yakunlandi, ammo APK fayli topilmadi. Loyiha tuzilmasini tekshiring.")
            else:
                await update.message.reply_text(f"Build jarayonida xato yuz berdi:\n\n```\n{output[:1000]}...\n```", parse_mode='Markdown')

        except Exception as e:
            await update.message.reply_text(f"ZIP faylni qayta ishlash yoki build jarayonida kutilmagan xato yuz berdi: {e}")
        finally:
            # Fayllarni tozalash
            if zip_path.exists():
                os.remove(zip_path)
            if project_path.exists():
                import shutil
                shutil.rmtree(project_path)
    else:
        await update.message.reply_text("Iltimos, faqat ZIP formatidagi fayllarni yuboring.")


def main() -> None:
    """Botni ishga tushirish."""
    # Telegram Bot Tokeningizni shu yerga kiriting
    # Bu token bot ishga tushiriladigan muhitda (masalan, .env faylida) bo'lishi kerak
    TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN_HERE")
    
    if TOKEN == "YOUR_TELEGRAM_BOT_TOKEN_HERE":
        logger.error("TELEGRAM_BOT_TOKEN o'rnatilmagan. Iltimos, tokeningizni kiriting.")
        return

    # Application yaratish
    application = Application.builder().token(TOKEN).build()

    # Buyruqlar uchun handler'lar
    application.add_handler(CommandHandler("start", start_command))

    # Xabarlar va fayllar uchun handler'lar
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    application.add_handler(MessageHandler(filters.Document.ALL, handle_document)) # Barcha fayllarni qabul qilib, keyin ZIP ekanligini tekshiramiz

    # Botni ishga tushirish
    logger.info("Bot ishga tushmoqda...")
    application.run_polling()

if __name__ == "__main__":
    main()
