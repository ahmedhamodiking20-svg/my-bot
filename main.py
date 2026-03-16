import os
import logging
import asyncio
from dotenv import load_dotenv
from pyrogram import Client, filters
from pyrogram.types import Message
from downloader import download_url
from pathlib import Path
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
API_ID = int(os.getenv("API_ID") or 37423987)
API_HASH = os.getenv("API_HASH")
WORKDIR = os.getenv("WORKDIR") or "/tmp/downloader"
MAX_FILE_SIZE_MB = int(os.getenv("MAX_FILE_SIZE_MB") or 2000)
CONCURRENCY = int(os.getenv("CONCURRENCY") or 2)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

sema = asyncio.Semaphore(CONCURRENCY)

app = Client(
    "all_in_one_downloader",
    bot_token=BOT_TOKEN,
    api_id=API_ID,
    api_hash=API_HASH,
    workdir=WORKDIR
)


def extract_url(text: str):
    import re
    urls = re.findall(r"(https?://[^\s]+)", text)
    return urls[0] if urls else None


@app.on_message((filters.command("start") | filters.command("ابدأ")) & filters.private)
async def start(_, message: Message):
    await message.reply_text(
        "اووو هم انت\n"
        "حبيبي ارسلي الرابط (YouTube، TikTok، إنستا، ... ).\n"
        "الأوامر:\n"
        "/start أو /ابدأ - رسالة البداية \n"
        "/help أو /مساعدة -  نصايح لكيفية الاستخدام"
    )


@app.on_message((filters.command("help") | filters.command("مساعدة")) & filters.private)
async def help_cmd(_, message: Message):
    await message.reply_text(
        "طريقة الاستخدام:\n"
        "- ارسلي رابط واحد في الرسالة لا ابسطك.\n"
        "ملاحظة: لو رسلت قائمة تشغيل من يوتيوب، بشكل افتراضي البوت بينزّل أول فيديو."
    )


@app.on_message(filters.private & filters.text)
async def handle_link(_, message: Message):
    text = message.text or ""
    url = extract_url(text)

    if not url:
        await message.reply_text("دز رابط يزمال")
        return

    async with sema:
        status_msg = await message.reply_text(f"اصبر ادبسز: {url}")
        file_path = None

        try:
            file_path = await download_url(url, WORKDIR)

            if not file_path:
                await status_msg.edit_text("ما ينزل هذه يمطي.")
                return

            size_mb = file_path.stat().st_size / (1024 * 1024)

            if size_mb > MAX_FILE_SIZE_MB:
                await status_msg.edit_text(
                    f"حجم الملف كبير قوي ({size_mb:.1f} MB). الحد المسموح {MAX_FILE_SIZE_MB} MB."
                )
                return

            await status_msg.edit_text(f"اصبر جاي ينزل... ")

            await message.reply_document(
                document=str(file_path),
            )

            await status_msg.delete()

        except Exception as e:
            logger.exception("حصل خطأ أثناء المعالجة")
            await status_msg.edit_text(f"حصل حاجة غلط: {e}")

        finally:
            try:
                if file_path and Path(file_path).exists():
                    Path(file_path).unlink()
            except Exception:
                pass


if __name__ == "__main__":
    app.run()