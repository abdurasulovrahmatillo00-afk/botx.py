import asyncio
import logging
import os
import yt_dlp
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, FSInputFile
from aiogram.filters import CommandStart

# =========================
#  TOKEN VA SOZLAMALAR
# =========================
BOT_TOKEN = "8249441777:AAHYU-ME6a1FZJ3L7R73y67VqiPRw2RDB3w"

DOWNLOAD_DIR = "downloads"
if not os.path.exists(DOWNLOAD_DIR):
    os.makedirs(DOWNLOAD_DIR)

# =========================
#  YOUTUBE'DAN VIDEO YUKLASH
# =========================
def download_video(url: str):
    """YouTube videosini mp4 formatida yuklab beradi"""
    # %(ext)s o'rniga mp4 deb yozsak ham bo'ladi, lekin video/audio birlashishi uchun ext qolgani ma'qul
    file_template = f"{DOWNLOAD_DIR}/%(title)s.%(ext)s"
    
    ydl_opts = {
        # 'best' - eng yaxshi sifatli video va audioni birga yuklash
        'format': 'best[ext=mp4]/best', 
        'outtmpl': file_template,
        'quiet': True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=True)
        return ydl.prepare_filename(info)

# =========================
#  BOT HANDLERLAR
# =========================
async def start_handler(message: Message):
    await message.answer(
        "🎬 Salom! Men YouTube'dan **VIDEO** yuklab beruvchi botman.\n\n"
        "Menga YouTube linkini yuboring, men sizga videoni yuboraman!"
    )

async def video_handler(message: Message):
    url = message.text
    if "youtube.com" not in url and "youtu.be" not in url:
        await message.answer("❗️ Iltimos, faqat YouTube havolasini yuboring.")
        return

    wait_msg = await message.answer("⏳ Video yuklanmoqda, iltimos kuting...")

    try:
        loop = asyncio.get_event_loop()
        # Videoni yuklab olish (alohida oqimda)
        file_path = await loop.run_in_executor(None, download_video, url)

        # Video faylni yuborish
        video_file = FSInputFile(file_path)
        await message.answer_video(video=video_file, caption="✅ Video tayyor!")
        
        # Xabarlarni tozalash
        await wait_msg.delete()
        os.remove(file_path) 

    except Exception as e:
        logging.error(f"Xatolik: {e}")
        await wait_msg.edit_text(f"❌ Xatolik yuz berdi: {e}")

# =========================
#  MAIN
# =========================
async def main():
    logging.basicConfig(level=logging.INFO)
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    dp.message.register(start_handler, CommandStart())
    dp.message.register(video_handler, F.text.contains("http"))

    print("🎬 Video yuklovchi bot ishga tushdi...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot to'xtatildi")