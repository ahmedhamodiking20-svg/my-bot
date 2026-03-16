import yt_dlp
import asyncio
import os
from pathlib import Path

async def download_url(url: str, workdir: str) -> Path:
    path_workdir = Path(workdir)
    if not path_workdir.exists():
        path_workdir.mkdir(parents=True, exist_ok=True)

    ydl_opts = {
        'format': 'bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best',
        'outtmpl': f'{workdir}/%(id)s.%(ext)s',
        'merge_output_format': 'mp4',
        # حذفنا سطر ffmpeg_location لأن السيرفر سيتعرف عليه تلقائياً
        'quiet': True,
        'no_warnings': True,
    }

    loop = asyncio.get_event_loop()
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = await loop.run_in_executor(None, lambda: ydl.extract_info(url, download=True))
        file_path = Path(ydl.prepare_filename(info))
        return file_path