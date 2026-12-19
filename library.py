"""
library.py - one folder per song under library/.

  library/<song>/meta.json       song info + list of renders
  library/<song>/lyrics.lrc      final timed lyrics (the result of all the slow steps)
  library/<song>/lyrics_plain.txt  the plain lyric words used for alignment
  library/<song>/audio.m4a       downloaded YouTube audio
  library/<song>/renders/        every project .json and finished .mp4

prepare_song() fetches / aligns only what is missing, so re-rolling a seed or style
for a song you already did never repeats the AI work.
"""

import hashlib
import json
import os
import re
import shutil
import tempfile
import time
from pathlib import Path

LIBRARY_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "library")


class NeedsLyricsFile(RuntimeError):
    """LRCLIB had no lyrics and no own lyrics file was given."""


def _slug(text, limit=48):
    return re.sub(r"[^\w\-]+", "_", text or "").strip("_")[:limit] or "song"


def _norm(text):
    return " ".join(re.sub(r"[^\w\s]", " ", (text or "").lower()).split())


def _sha(*parts):
    h = hashlib.sha1()
    for p in parts:
        h.update(str(p).encode("utf-8", "replace"))
        h.update(b"\x00")
    return h.hexdigest()


def youtube_id(url):
    m = re.search(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([A-Za-z0-9_-]{11})", url or "")
    return m.group(1) if m else None


def _file_identity(path):
    p = Path(path).expanduser()
    try:
        st = p.stat()
        return f"{p.resolve()}|{st.st_size}|{int(st.st_mtime)}"
    except OSError:
        return str(p)


class Song:
    def __init__(self, folder):
        self.dir = Path(folder)
        self.meta = {}
        mp = self.dir / "meta.json"
        if mp.is_file():
            try:
                self.meta = json.loads(mp.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                self.meta = {}

    @property
    def name(self):
        return self.dir.name

    @property
    def lrc_path(self):
        return self.dir / "lyrics.lrc"

    @property
    def plain_path(self):
        return self.dir / "lyrics_plain.txt"

    @property
    def audio_path(self):
        return self.dir / "audio.m4a"

    @property
    def renders_dir(self):
        return self.dir / "renders"

    def save(self):
        self.dir.mkdir(parents=True, exist_ok=True)
        self.meta["updated"] = time.time()
        (self.dir / "meta.json").write_text(json.dumps(self.meta, indent=2, ensure_ascii=False), encoding="utf-8")

    def cached_lrc(self, align_key=None):
        if not self.lrc_path.is_file() or self.lrc_path.stat().st_size == 0:
            return None
        if align_key is not None and self.meta.get("align_key") != align_key:
            return None
        return self.lrc_path

    def cached_plain(self):
        if self.plain_path.is_file():
            text = self.plain_path.read_text(encoding="utf-8", errors="replace")
            return text if text.strip() else None
        return None

    def store_lrc(self, src, source, align_key=None):
        self.dir.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(str(src), self.lrc_path)
        self.meta["lrc_source"] = source
        self.meta["align_key"] = align_key
        self.save()
        return self.lrc_path

    def store_plain(self, text):
        self.dir.mkdir(parents=True, exist_ok=True)
        self.plain_path.write_text(text, encoding="utf-8")

    def title(self):
        return self.meta.get("title") or self.meta.get("label") or self.name


def _find_by_key(key):
    suffix = "_" + key[:6]
    if os.path.isdir(LIBRARY_DIR):
        for d in os.listdir(LIBRARY_DIR):
            if d.endswith(suffix) and os.path.isdir(os.path.join(LIBRARY_DIR, d)):
                return Song(os.path.join(LIBRARY_DIR, d))
    return None


def song_for(kind, ident, label=""):
    """Open (or create) the folder for a song. kind: lookup / youtube / audio / lrc."""
    key = _sha(kind, ident)
    song = _find_by_key(key)
    if song is None:
        song = Song(os.path.join(LIBRARY_DIR, f"{_slug(label or ident)}_{key[:6]}"))
        song.meta.update({"kind": kind, "key": key, "label": label or str(ident),
                          "created": time.time(), "renders": []})
        song.save()
    elif label and not song.meta.get("label"):
        song.meta["label"] = label
        song.save()
    return song


def open_song(name):
    """Open an existing song folder by its folder name (None if it doesn't exist)."""
    if not name or name != os.path.basename(name):
        return None
    path = os.path.join(LIBRARY_DIR, name)
    return Song(path) if os.path.isdir(path) else None


def has_cached_youtube(url):
    vid = youtube_id(url) or _sha(url)
    song = _find_by_key(_sha("youtube", vid))
    return bool(song and song.cached_lrc() and song.cached_plain())


def prepare_song(c, progress=None, force=False):
    """
    Get a timed lyrics file for the requested source, reusing everything already saved.
    c: source (lookup/lrc/audio/youtube/library) plus the fields each source needs.
    Returns (song, lrc_path, base_title).
    """
    import audio_sources
    import fetcher

    def step(msg, value=-1):
        if progress:
            progress(msg, value)

    source = c.get("source", "lookup")
    vocals = bool(c.get("vocals", True))
    model = c.get("whisperModel") or "small"

    if source == "library":
        song = open_song(c.get("librarySong"))
        if not song or not song.cached_lrc():
            raise ValueError("That saved song no longer has lyrics. Pick another song or add it again.")
        step("Using saved song", 100)
        print(f"  Using saved lyrics for {song.title()}")
        return song, song.lrc_path, song.meta.get("base_title") or _slug(song.title())

    if source == "lookup":
        title, artist = c.get("songTitle", "").strip(), c.get("artist", "").strip()
        song = song_for("lookup", f"{_norm(title)}|{_norm(artist)}", f"{artist} - {title}")
        song.meta.update({"title": title, "artist": artist, "base_title": _slug(title)})
        if not force and song.cached_lrc():
            step("Using saved lyrics", 100)
            print(f"  Using saved lyrics for {title} (skipping lookup and alignment).")
            song.save()
            return song, song.lrc_path, song.meta["base_title"]
        with tempfile.TemporaryDirectory(prefix="lrcvid_lookup_") as tmp:
            found, _ = fetcher.fetch_lyrics(title, artist, save_dir=tmp, progress_callback=progress)
            if not found:
                raise RuntimeError("Couldn't find timed lyrics or alignable LRCLIB lyrics for that song.")
            song.store_lrc(found, "lookup")
        return song, song.lrc_path, song.meta["base_title"]

    if source == "lrc":
        src = Path(c.get("lrcPath", "")).expanduser()
        if not src.is_file():
            raise ValueError("Choose an existing .lrc file.")
        song = song_for("lrc", str(src.resolve()), src.stem)
        song.meta.update({"title": src.stem, "base_title": _slug(src.stem), "source_file": str(src.resolve())})
        song.store_lrc(src, "own .lrc")
        return song, song.lrc_path, song.meta["base_title"]

    if source == "audio":
        audio = Path(c.get("audioPath", "")).expanduser()
        if not audio.is_file():
            raise ValueError("Choose a local audio file.")
        song = song_for("audio", str(audio.resolve()), audio.stem)
        song.meta.update({"title": audio.stem, "base_title": _slug(audio.stem), "audio_file": str(audio.resolve())})
        text = c.get("lyricsText")
        lyrics_file = None
        if not text and c.get("lyricsPath"):
            lyrics_file = Path(c["lyricsPath"]).expanduser()
            if not lyrics_file.is_file():
                raise ValueError("Choose a plain text lyrics file (one lyric line per line).")
            text = lyrics_file.read_text(encoding="utf-8", errors="replace")
        key = _sha(_file_identity(audio), text or "", "" if text else model, vocals)
        if not force and song.cached_lrc(key):
            step("Using saved alignment", 100)
            print(f"  Using saved alignment for {audio.name} (skipping Whisper).")
            return song, song.lrc_path, song.meta["base_title"]
        if text:
            song.store_plain(text)
        with tempfile.TemporaryDirectory(prefix="lrcvid_align_") as work:
            made = audio_sources.align_audio(audio, work, lyrics_text=text, model=model, vocals=vocals,
                                             progress_callback=progress)
            song.store_lrc(made, "aligned local audio" if text else "whisper transcript", key)
        return song, song.lrc_path, song.meta["base_title"]

    if source == "youtube":
        url = c.get("youtubeUrl", "").strip()
        vid = youtube_id(url) or _sha(url)
        title, artist = c.get("youtubeSongTitle", "").strip(), c.get("youtubeArtist", "").strip()
        song = song_for("youtube", vid, f"{artist} - {title}" if title and artist else f"youtube {vid}")
        song.meta.update({"url": url})
        if title:
            song.meta["title"] = title
        if artist:
            song.meta["artist"] = artist

        own = (c.get("youtubeLrcPath") or "").strip()
        language = song.meta.get("language")
        if own:
            f = Path(own).expanduser()
            if not f.is_file():
                raise ValueError("The chosen lyrics file doesn't exist.")
            text = audio_sources.strip_timestamps(f.read_text(encoding="utf-8", errors="replace"))
            if not text.strip():
                raise ValueError("The chosen lyrics file has no lyric lines.")
        elif not force and song.cached_plain():
            text = song.cached_plain()
        else:
            text = None
            if title and artist:
                found = fetcher.fetch_lrclib_lyrics(title, artist, progress_callback=progress)
                if found:
                    text, language = found
            if not text:
                raise NeedsLyricsFile("LRCLIB has no lyrics for that title and artist. "
                                      "Choose your own .lrc or .txt lyrics file under the YouTube link and run again.")
            song.meta["language"] = language
        key = _sha(text, vocals, language or "")
        if not force and song.cached_lrc(key):
            step("Using saved alignment", 100)
            print("  Using the saved alignment for this video (skipping download and Whisper).")
            song.save()
            return song, song.lrc_path, song.meta.get("base_title") or _slug(song.title())

        song.store_plain(text)
        if not song.audio_path.is_file():
            audio, video_title = audio_sources.download_youtube_audio(url, str(song.dir), progress_callback=progress)
            if not audio:
                raise RuntimeError("Could not download audio from that video.")
            if video_title:
                song.meta.setdefault("title", video_title)
                song.meta["video_title"] = video_title
        else:
            print("  Using the audio already saved for this video.")
        song.meta.setdefault("title", song.meta.get("video_title") or f"youtube {vid}")
        song.meta["base_title"] = _slug(song.meta["title"])
        with tempfile.TemporaryDirectory(prefix="lrcvid_align_") as work:
            made = audio_sources.align_audio(song.audio_path, work, lyrics_text=text, language=language,
                                             vocals=vocals, progress_callback=progress)
            song.store_lrc(made, "aligned YouTube audio", key)
        return song, song.lrc_path, song.meta["base_title"]

    raise ValueError(f"Unknown source: {source}")


def render_paths(song, title):
    """(project json path, output mp4 path) for a render inside the song's folder."""
    song.renders_dir.mkdir(parents=True, exist_ok=True)
    return str(song.renders_dir / f"{title}.json"), str(song.renders_dir / f"{title}.mp4")


def project_folder(project):
    name = project.get("folder")
    return open_song(name) if name else None


def record_render(project, project_path):
    """Add / update this render in its song's history."""
    song = project_folder(project)
    if not song:
        return
    style = project.get("style") or {}
    entry = {
        "title": project["title"], "project": str(project_path), "output": project["output"],
        "edit": style.get("edit"), "seed": style.get("_seed"),
        "width": project.get("width"), "height": project.get("height"), "fps": project.get("fps"),
        "date": time.time(),
    }
    renders = [r for r in song.meta.get("renders", []) if r.get("title") != entry["title"]]
    renders.append(entry)
    song.meta["renders"] = renders
    song.save()


def list_songs():
    """Songs for the history screen, newest first. Plain dicts, ready for QML."""
    import styles
    out = []
    if not os.path.isdir(LIBRARY_DIR):
        return out
    for d in os.listdir(LIBRARY_DIR):
        full = os.path.join(LIBRARY_DIR, d)
        if not os.path.isfile(os.path.join(full, "meta.json")):
            continue
        song = Song(full)
        if not song.cached_lrc() and not song.meta.get("renders"):
            continue
        renders = []
        for r in sorted(song.meta.get("renders", []), key=lambda r: r.get("date", 0), reverse=True):
            try:
                style_name = styles.edit_label(r["edit"]) if r.get("edit") else "Classic preset"
            except Exception:
                style_name = str(r.get("edit") or "Classic preset")
            renders.append({
                "title": r.get("title", ""), "styleName": style_name, "seed": str(r.get("seed") or ""),
                "date": time.strftime("%d %b %Y, %H:%M", time.localtime(r.get("date", 0))),
                "output": r.get("output", ""), "project": r.get("project", ""),
                "exists": os.path.isfile(r.get("output", "")),
                "size": f"{r.get('width')}×{r.get('height')} · {r.get('fps')} fps" if r.get("width") else "",
            })
        out.append({
            "name": song.name, "label": song.title(), "kind": song.meta.get("kind", ""),
            "source": song.meta.get("lrc_source", ""), "folder": str(song.dir),
            "updated": time.strftime("%d %b %Y, %H:%M", time.localtime(song.meta.get("updated", 0))),
            "updatedRaw": song.meta.get("updated", 0),
            "hasLyrics": bool(song.cached_lrc()), "hasAudio": song.audio_path.is_file(),
            "renders": renders,
        })
    out.sort(key=lambda s: s["updatedRaw"], reverse=True)
    return out


def usable_songs():
    return [{"name": s["name"], "label": s["label"]} for s in list_songs() if s["hasLyrics"]]


def delete_song(name):
    song = open_song(name)
    if not song:
        return False
    root = Path(LIBRARY_DIR).resolve()
    if root not in song.dir.resolve().parents:
        return False
    shutil.rmtree(song.dir, ignore_errors=True)
    return True

