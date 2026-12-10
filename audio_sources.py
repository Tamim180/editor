"""
audio_sources.py - get lyrics timing for a SPECIFIC version of a song
(cover, sped up, slowed, live...) by aligning words to that exact audio.

  download_youtube_audio(url, dir)   -> (Path to .m4a, video title)
  lyrics_text_online(title, artist)  -> plain lyric lines (no timing) or None
  align_audio(audio, dir, ...)       -> .lrc with word start/end times (WhisperX via generate_lrc.py)
"""

import os
import re
from pathlib import Path

import requests

import fetcher

_TAGS = re.compile(r"\[\d+:\d+(?:\.\d+)?\]|<\d+:\d+(?:\.\d+)?>")
_META = re.compile(r"^\[[A-Za-z]{2,}:.*\]$")


def strip_timestamps(text):
    """LRC / enhanced LRC text -> plain lyric lines."""
    lines = []
    for raw in text.splitlines():
        if _META.match(raw.strip()):
            continue
        s = re.sub(r"\s+", " ", _TAGS.sub(" ", raw)).strip()
        if s:
            lines.append(s)
    return "\n".join(lines)


def lyrics_text_online(title, artist):
    """Plain lyrics (words only) from Apple Music / LRCMux / LRCLIB. None if not found."""
    for fn in (fetcher.fetch_apple_music, fetcher.fetch_lrcmux):
        try:
            res = fn(title, artist)
        except Exception:
            res = None
        if res and res[0]:
            text = strip_timestamps(res[0])
            if text:
                return text
    try:
        resp = requests.get("https://lrclib.net/api/search",
                            params={"track_name": title, "artist_name": artist}, timeout=10)
        resp.raise_for_status()
        for item in resp.json():
            raw = item.get("plainLyrics") or item.get("syncedLyrics")
            if raw:
                text = strip_timestamps(raw)
                if text:
                    return text
    except Exception as e:
        print(f"  LRCLIB lookup failed: {e}")
    return None


def download_youtube_audio(url, out_dir, progress_callback=None):
    """Download a YouTube link's audio as m4a. Returns (Path, title) or (None, None)."""
    try:
        import yt_dlp
    except ImportError:
        print("  yt-dlp isn't installed - run: pip install yt-dlp")
        return None, None
    os.makedirs(out_dir, exist_ok=True)
    opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(out_dir, "audio.%(ext)s"),
        "noplaylist": True, "quiet": True, "no_warnings": True,
        "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "m4a"}],
    }
    if progress_callback:
        def progress_hook(data):
            status = data.get("status")
            if status == "downloading":
                total = data.get("total_bytes") or data.get("total_bytes_estimate")
                downloaded = data.get("downloaded_bytes", 0)
                pct = int(100 * downloaded / total) if total else -1
                progress_callback("Downloading audio", pct)
            elif status == "finished":
                progress_callback("Download complete; converting audio", -1)
        opts["progress_hooks"] = [progress_hook]
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
    except Exception as e:
        print(f"  Download failed: {e}")
        return None, None
    path = os.path.join(out_dir, "audio.m4a")
    if not os.path.exists(path):
        print("  The download finished but no audio file turned up.")
        return None, None
    return Path(path), (info or {}).get("title")


def align_audio(audio, work_dir, lyrics_text=None, lyrics_file=None, language=None,
                model="small", vocals=True, progress_callback=None):
    """Word-level .lrc for this exact audio. Pass lyrics_text/lyrics_file to align known words
    (accurate); pass neither to let Whisper transcribe (least accurate)."""
    import generate_lrc
    work_dir = Path(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    if lyrics_text:
        lyrics_file = work_dir / "lyrics_input.txt"
        lyrics_file.write_text(lyrics_text, encoding="utf-8")
    return generate_lrc.generate_lrc_file(
        audio, work_dir, model=model, language=language,
        lyrics_file=lyrics_file, no_vocals=not vocals,
        progress_callback=progress_callback)
