"""
fetcher.py - Looks up synced lyrics automatically by song title + artist,
so you don't have to go find and download a .lrc file by hand.

Tries, in order:
  1. Apple Music (word-by-word) via the `lrxy` package - most accurate
     timing, since Apple's lyrics are syllable/word synced. `lrxy` wraps a
     public proxy (Paxsenix) so this does NOT require your own Apple
     developer token.
  2. LRCMux (word-by-word) - a free, no-auth lyrics API (api.lrcmux.dev)
     with its own word-by-word endpoint. Only used as a word-level attempt;
     if it doesn't have word-level timing for the song either, we move on
     rather than using any line-level data it might also offer.
  3. Local generation (word-by-word, last resort) - downloads the song's
     audio via yt-dlp, then runs `generate_lrc.py`'s WhisperX + Demucs
     pipeline to forced-align word timings straight from the audio. This
     is the slowest step by far (can take several minutes on CPU), which
     is exactly why it's last - Apple Music/LRCMux are tried first since
     they're near-instant when they have the song.

There is no line-level fallback (LRCLIB) anymore - every source in this
chain is word-by-word, or nothing. If all three fail, fetch_lyrics()
returns (None, None) and the caller should prompt for a local .lrc file.

NOTE on accuracy of this file: `lrxy`'s internal Apple Music provider and
LRCMux's native word-by-word endpoint are NOT officially documented, so
their exact request/response shape here is best-effort - every failure
mode in both is caught and just falls through to the next source rather
than crashing. Worth occasionally checking lrcmux.dev/docs and lrxy's
README if word-by-word results seem to dry up.
"""

import os
import re
import tempfile
from pathlib import Path

import requests

LRCMUX_WORD_URL = "https://api.lrcmux.dev/v2/lyrics"  # best-effort: native word-by-word endpoint


def _write_lrc(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def fetch_lrcmux(title, artist):
    """
    Queries LRCMux's native word-by-word endpoint.
    Returns (lyric_text, True) if it found usable word-level timing, else
    None - this function is specifically the "word-by-word via LRCMux" step,
    sitting between Apple Music and LRCLIB in the fallback chain.
    """
    try:
        resp = requests.get(
            LRCMUX_WORD_URL,
            params={"track_name": title, "artist_name": artist, "word": "true"},
            timeout=10,
        )
        if not resp.ok:
            return None
        data = resp.json()
        text = None
        if isinstance(data, dict):
            text = data.get("syncedLyrics") or data.get("lyrics") or data.get("wordLyrics")
        if text and re.search(r"<\d+:\d+(?:\.\d+)?>", text):
            return text, True
    except Exception as e:
        print(f"  LRCMux request failed: {e}")
    return None


def _extract_text(obj, depth=0):
    """Dig a lyric string out of whatever shape the provider returned."""
    if isinstance(obj, str):
        return obj
    if depth > 4:
        return None
    if isinstance(obj, dict):
        for k in ("lyric", "lyrics", "syncedLyrics", "data", "lrc", "ttml", "content", "text"):
            if k in obj:
                r = _extract_text(obj[k], depth + 1)
                if r:
                    return r
        for v in obj.values():
            r = _extract_text(v, depth + 1)
            if r:
                return r
    return None


def _ttml_secs(s):
    """'12.5' / '1:23.456' / '01:23:45.6' / '12.5s' -> seconds (float)."""
    s = s.strip().rstrip("s")
    parts = s.split(":")
    secs = 0.0
    for p in parts:
        secs = secs * 60 + float(p)
    return secs


def _lrc_ts(sec):
    sec = max(0.0, sec)
    return f"{int(sec // 60):02d}:{sec % 60:05.2f}"


def ttml_to_lrc(xml_text):
    """Apple Music TTML -> enhanced LRC ([mm:ss.xx]<mm:ss.xx>word ...). None on failure."""
    import xml.etree.ElementTree as ET
    try:
        root = ET.fromstring(xml_text.strip())
    except Exception:
        return None
    local = lambda el: el.tag.split("}")[-1]
    out = []
    for p in root.iter():
        if local(p) != "p" or not p.get("begin"):
            continue
        try:
            p_start = _ttml_secs(p.get("begin"))
        except ValueError:
            continue
        words = []          # [start, text]
        glue = False        # True if next syllable should attach to previous word
        for sp in p.iter():
            if sp is p or local(sp) != "span" or not sp.get("begin"):
                continue
            role = next((v for k, v in sp.attrib.items() if k.endswith("role")), "")
            if role in ("x-translation", "x-roman"):
                continue
            txt = "".join(sp.itertext()).strip()
            if not txt:
                continue
            try:
                w_start = _ttml_secs(sp.get("begin"))
                w_end = _ttml_secs(sp.get("end")) if sp.get("end") else None
            except ValueError:
                continue
            if words and glue:
                words[-1][1] += txt
                if w_end is not None:
                    words[-1][2] = w_end
            else:
                words.append([w_start, txt, w_end])
            glue = not (sp.tail and sp.tail.strip() == "" and len(sp.tail) > 0)
        if words:
            out.append(f"[{_lrc_ts(p_start)}]" +
                       " ".join(f"<{_lrc_ts(w[0])}>{w[1]}" + (f" <{_lrc_ts(w[2])}>" if w[2] is not None else "")
                                for w in words))
        else:
            txt = "".join(p.itertext()).strip()
            if txt:
                out.append(f"[{_lrc_ts(p_start)}]{txt}")
    return "\n".join(out) if out else None


def fetch_apple_music(title, artist):
    """
    Attempts word-by-word lyrics via Apple Music using `lrxy`.
    Returns (lyric_text, is_word_synced) or None - never raises; any
    failure is caught and logged so the caller can fall back to LRCLIB.
    """
    try:
        from lrxy.providers import applemusic_api
    except ImportError:
        print("  (lrxy not installed, or this version doesn't expose an Apple "
              "Music provider function — run: "
              "pip install --upgrade lrxy --break-system-packages)")
        return None

    try:
        result = applemusic_api({"artist": artist, "title": title})
    except Exception as e:
        print(f"  Apple Music lookup failed: {e}")
        return None

    if not result:
        return None

    lyric_text = _extract_text(result)
    if not lyric_text:
        shape = list(result.keys()) if isinstance(result, dict) else type(result).__name__
        print(f"  Apple Music gave an unreadable format ({shape}); skipping.")
        return None

    # Apple Music's raw format is TTML (XML) - convert to enhanced LRC ourselves.
    if lyric_text.strip().startswith("<"):
        converted = ttml_to_lrc(lyric_text)
        if not converted:
            print("  Got Apple Music data but couldn't read its TTML format; skipping.")
            return None
        lyric_text = converted

    is_word_synced = bool(re.search(r"<\d+:\d+(?:\.\d+)?>", lyric_text))
    return lyric_text, is_word_synced


def _download_audio_ytdlp(title, artist, out_dir):
    """
    Downloads the song's audio (best-effort top search match) as a single
    .m4a file via yt-dlp. Returns its Path, or None on any failure - never
    raises, since this is already the last-resort fallback step.
    """
    try:
        import yt_dlp
    except ImportError:
        print("  yt-dlp not installed - run: pip install yt-dlp --break-system-packages")
        return None

    os.makedirs(out_dir, exist_ok=True)
    out_tmpl = os.path.join(out_dir, "audio.%(ext)s")
    ydl_opts = {
        "format": "bestaudio/best",
        "outtmpl": out_tmpl,
        "noplaylist": True,
        "quiet": True,
        "no_warnings": True,
        "default_search": "ytsearch1",
        "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "m4a"}],
    }
    query = f"{artist} {title} audio"
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.extract_info(query, download=True)
    except Exception as e:
        print(f"  yt-dlp download failed: {e}")
        return None

    candidate = os.path.join(out_dir, "audio.m4a")
    if os.path.exists(candidate):
        return Path(candidate)
    print("  yt-dlp ran but no audio file turned up afterward.")
    return None


def fetch_local_generate(title, artist, save_dir=None, model="small"):
    """
    Last-resort word-by-word source: downloads the song's audio via
    yt-dlp, then runs generate_lrc.py's WhisperX+Demucs pipeline to
    forced-align word timings straight from that audio. Slow (can take
    several minutes on CPU) - only reached once Apple Music and LRCMux
    have both already failed. Returns (lrc_text, True) or None.
    """
    try:
        import generate_lrc
    except ImportError:
        print("  generate_lrc.py isn't next to fetcher.py - can't generate locally.")
        return None

    work_dir = save_dir or tempfile.mkdtemp(prefix="lrcvid_gen_")
    audio_path = _download_audio_ytdlp(title, artist, work_dir)
    if not audio_path:
        return None

    try:
        lrc_path = generate_lrc.generate_lrc_file(audio_path, Path(work_dir), model=model)
    except Exception as e:
        print(f"  Local LRC generation failed: {e}")
        return None

    text = Path(lrc_path).read_text(encoding="utf-8")
    is_word_synced = bool(re.search(r"<\d+:\d+(?:\.\d+)?>", text))
    return text, is_word_synced


def fetch_lyrics(title, artist, save_dir=None):
    """
    Main entry point: tries Apple Music -> LRCMux -> LRCLIB, in that order.
    Returns (lrc_path, is_word_synced) - (None, None) if nothing was found
    anywhere, so the caller can tell the user to supply a file manually.
    """
    save_dir = save_dir or tempfile.gettempdir()
    os.makedirs(save_dir, exist_ok=True)
    safe_name = re.sub(r"[^\w\-]+", "_", f"{artist}_{title}").strip("_")[:80] or "lyrics"
    lrc_path = os.path.join(save_dir, f"{safe_name}.lrc")

    print(f"  [1/3] Trying Apple Music (word-by-word) for '{title}' by {artist}...")
    try:
        am = fetch_apple_music(title, artist)
    except Exception as e:
        print(f"  Apple Music step failed: {e}")
        am = None
    if am and am[1]:
        _write_lrc(lrc_path, am[0])
        print("  Found WORD-LEVEL timing via Apple Music.")
        return lrc_path, True
    if am:
        print("  Apple Music returned lyrics but without usable word-level tags.")

    print("  [2/3] Trying LRCMux (word-by-word)...")
    try:
        lm = fetch_lrcmux(title, artist)
    except Exception as e:
        print(f"  LRCMux step failed: {e}")
        lm = None
    if lm and lm[1]:
        _write_lrc(lrc_path, lm[0])
        print("  Found WORD-LEVEL timing via LRCMux.")
        return lrc_path, True

    print("  [3/3] Apple Music and LRCMux both came up empty - downloading audio "
          "and generating word timing locally (this is slow, can take a few minutes)...")
    gen = fetch_local_generate(title, artist)
    if gen:
        _write_lrc(lrc_path, gen[0])
        print("  Found WORD-LEVEL timing via local generation.")
        return lrc_path, True

    print("  No synced lyrics found on any source.")
    return None, None
