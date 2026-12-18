#!/usr/bin/env python3
"""
lrcvid - Lyric Motion Graphics Video Generator

Usage:
  python main.py                              interactive mode
  python main.py config.json                  config file mode
  python main.py --resume project.json        resume rendering a saved project without lyric lookup/alignment
  python main.py --edit project.json [opts]   re-render / fix sync on an existing project
  python main.py --resume project.json --workers 4   render with four Chromium workers

Render options (any mode):
  --watch              also open a live Chromium window that mirrors the animation
  --watch-every N     update the watch window every N frames (default 3; higher = faster render)
  --workers N         Chromium frame-rendering workers (1-10; default 1)

Sync-fix options (used with --edit):
  --offset SECONDS     shift every timestamp (e.g. --offset 1.2 or --offset -0.8)
  --stretch RATIO      multiply every timestamp (e.g. --stretch 1.03) for tempo drift
  --fix-line N TIME    manually set line N's start time to TIME seconds
"""

import argparse
import json
import os
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time

import lrc_parser
import styles
import renderer
import fetcher
import audio_sources

PROJECTS_DIR = os.path.join(os.path.dirname(__file__), "projects")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
LYRICS_DIR = os.path.join(os.path.dirname(__file__), "lyrics")


def ask(prompt, default=None):
    display = f"  {prompt} [{default}]: " if default is not None else f"  {prompt}: "
    while True:
        val = input(display).strip()
        if val:
            return val
        if default is not None:
            return str(default)
        print("  (required)")


def ask_choice(prompt, options, default=None):
    print(f"  {prompt}")
    for i, opt in enumerate(options, 1):
        print(f"    {i}. {opt}")
    raw = ask("Choice", default=str(options.index(default) + 1) if default in options else "1")
    try:
        idx = int(raw) - 1
        return options[idx]
    except (ValueError, IndexError):
        print("  (invalid, using first option)")
        return options[0]


def parse_seed(raw):
    raw = (raw or "").strip()
    if not raw:
        return random.randrange(1, 10**6)
    return int(raw) if raw.isdigit() else raw


def ask_workers():
    while True:
        raw = ask("Chromium render workers (1-10)", default=1)
        try:
            workers = int(raw)
        except ValueError:
            workers = 0
        if 1 <= workers <= 10:
            return workers
        print("  Enter a whole number from 1 to 10.")


def make_style(pick, seed):
    """pick = 'random' (seed also decides the edit style) or an engine edit code."""
    code = styles.pick_edit_for_seed(seed) if pick == "random" else pick
    return styles.edit_style(code, seed)


def describe_style(style):
    return f"{styles.edit_label(style['edit'])} (seed {style.get('_seed')})"


def choose_style_interactive():
    """Returns (style, pick). pick is None for old line-by-line looks (no seed workflow)."""
    mode = ask_choice(
        "How do you want the visual style picked?",
        ["random (any edit style, decided by the seed)", "choose an edit style",
         "saved template", "old line-by-line presets"],
        default="random (any edit style, decided by the seed)",
    )
    if mode.startswith("random"):
        seed = parse_seed(ask("Seed (blank = random)", default=""))
        style = make_style("random", seed)
        print(f"\n  Style: {describe_style(style)}\n")
        return style, "random"
    if mode.startswith("choose"):
        name = ask_choice("Pick an edit style", list(styles.EDIT_STYLES), default="pen-trail")
        seed = parse_seed(ask("Seed (blank = random)", default=""))
        style = make_style(styles.EDIT_STYLES[name], seed)
        print(f"\n  Style: {describe_style(style)}\n")
        return style, styles.EDIT_STYLES[name]
    if mode.startswith("saved"):
        existing = styles.list_templates()
        if not existing:
            print("  No saved templates yet - using a random edit style.")
            style = make_style("random", parse_seed(""))
            return style, "random"
        name = ask_choice("Pick a saved template", existing, default=existing[0])
        style = styles.load_template(name)
        return style, style.get("edit")
    legacy = styles.list_legacy_presets()
    name = ask_choice("Pick an old preset", legacy, default=legacy[0])
    return styles.get_preset(name), None


def clean_path(p):
    return os.path.expanduser(p.strip().strip("'\""))


def safe_name(s):
    return re.sub(r"[^\w\-]+", "_", s).strip("_")[:60] or "lyric_video"


def get_lyrics_interactive():
    """Returns (lrc_path, default project name)."""
    source = ask_choice(
        "Where should the song come from?",
        ["find from song name + artist (original version)",
         "from a YouTube link (a specific version: cover, sped up, slowed...)",
         "from a local audio file (mp3, m4a...)",
         "I already have a .lrc file"],
        default="find from song name + artist (original version)",
    )

    if source.startswith("find"):
        song_title = ask("Song title")
        artist = ask("Artist")
        lrc_path, _ = fetcher.fetch_lyrics(song_title, artist)
        if lrc_path is None:
            print("  Couldn't find lyrics automatically for that song/artist. "
                  "Double-check spelling, or use a YouTube link / local file instead.")
            sys.exit(1)
        return lrc_path, safe_name(song_title)

    if source.startswith("I already"):
        lrc_path = clean_path(ask("Path to .lrc file"))
        if not os.path.exists(lrc_path):
            print(f"  ! File not found: {lrc_path}")
            sys.exit(1)
        return lrc_path, safe_name(os.path.splitext(os.path.basename(lrc_path))[0])

    # ---- audio-based: the words get aligned to THIS exact audio ----
    work = tempfile.mkdtemp(prefix="lrcvid_audio_")
    if source.startswith("from a YouTube"):
        url = ask("YouTube link")
        print("  Downloading audio...")
        audio, yt_title = audio_sources.download_youtube_audio(url, work)
        if audio is None:
            sys.exit(1)
        default_title = safe_name(yt_title or "youtube_song")
    else:
        path = clean_path(ask("Path to the audio file"))
        if not os.path.isfile(path):
            print(f"  ! File not found: {path}")
            sys.exit(1)
        audio = path
        default_title = safe_name(os.path.splitext(os.path.basename(path))[0])

    lyrics_text = lyrics_file = language = None
    model = "small"
    if source.startswith("from a YouTube"):
        # This route deliberately uses LRCLIB alone: its line lyrics are aligned
        # against the exact downloaded version instead of transcribing new words.
        song_title = ask("Song title", default=yt_title or "")
        artist = ask("Artist")
        found = fetcher.fetch_lrclib_lyrics(song_title, artist)
        if found:
            lyrics_text, language = found
            print(f"  Found LRCLIB lyrics ({len(lyrics_text.splitlines())} lines).")
        else:
            print("  Couldn't find lyrics on LRCLIB for that song/artist.")
            while True:
                own = clean_path(ask("Path to a .lrc (or .txt) lyrics file to align to this audio"))
                if os.path.isfile(own):
                    break
                print(f"  ! File not found: {own}")
            with open(own, encoding="utf-8", errors="replace") as f:
                lyrics_text = audio_sources.strip_timestamps(f.read())
            if not lyrics_text.strip():
                print("  ! That file has no lyric lines.")
                sys.exit(1)
            print(f"  Using your lyrics file ({len(lyrics_text.splitlines())} lines); Whisper will align it to the audio.")
    else:
        while True:
            how = ask_choice(
                "Where should the lyric words come from?",
                ["find the lyrics text online (song name + artist)",
                 "my own lyrics text file (one lyric line per line)",
                 "let Whisper transcribe them"],
                default="find the lyrics text online (song name + artist)",
            )
            if how.startswith("find"):
                t = ask("Song title")
                a = ask("Artist")
                lyrics_text = audio_sources.lyrics_text_online(t, a)
                if lyrics_text:
                    print(f"  Found the lyrics text ({len(lyrics_text.splitlines())} lines).")
                    break
                print("  Couldn't find the lyrics text online - pick another way.")
            elif how.startswith("my own"):
                lyrics_file = clean_path(ask("Path to your lyrics .txt file (one lyric line per line)"))
                if os.path.isfile(lyrics_file):
                    break
                print(f"  ! File not found: {lyrics_file}")
            else:
                model = ask("Whisper model: tiny / base / small / medium", default="small")
                break
    vocals = ask("Separate the vocals first with Demucs? Slower but more accurate (y/n)",
                 default="y").lower().startswith("y")

    print("\n  Aligning words to the audio - this can take several minutes on CPU...")
    try:
        lrc_tmp = audio_sources.align_audio(audio, work, lyrics_text=lyrics_text, lyrics_file=lyrics_file,
                                            language=language, model=model, vocals=vocals)
    except Exception as e:
        print(f"  Alignment failed: {e}")
        sys.exit(1)
    os.makedirs(LYRICS_DIR, exist_ok=True)
    lrc_path = os.path.join(LYRICS_DIR, f"{default_title}.lrc")
    shutil.copy(str(lrc_tmp), lrc_path)
    print(f"  Lyrics timing saved -> {lrc_path}")
    return lrc_path, default_title


def interactive_config(workers=None):
    print(f"\n{'='*60}")
    print("  lrcvid  -  interactive setup")
    print(f"{'='*60}\n")

    lrc_path, default_title = get_lyrics_interactive()

    # Re-parse from disk either way - this is the single source of truth for
    # whether word-level timing is actually usable (fetcher's own flag is
    # just a hint for its log messages).
    lines, word_synced = lrc_parser.parse_lrc(lrc_path)
    if word_synced:
        print(f"  Found WORD-LEVEL timing ({len(lines)} lines). Full kinetic word-by-word available.")
    else:
        print(f"  Only LINE-LEVEL timing found ({len(lines)} lines). "
              f"Rendering whole lines at a time — not estimating word timing.")

    title = ask("Project name (used for output filename)", default=default_title)
    if title.lower().endswith(".mp4"):
        title = title[:-4]
    width = int(ask("Width", default=1920))
    height = int(ask("Height", default=1080))
    fps = int(ask("FPS", default=30))
    workers = ask_workers() if workers is None else workers

    style, pick = choose_style_interactive()

    base_title = title
    if style.get("edit"):   # one file per seed, so re-rolls never overwrite each other
        title = f"{base_title}_s{re.sub(r'[^A-Za-z0-9_-]+', '_', str(style.get('_seed')))}"
    output_path = os.path.join(OUTPUT_DIR, f"{title}.mp4")

    project = {
        "title": title,
        "base_title": base_title,
        "pick": pick,
        "lrc_path": os.path.abspath(lrc_path),
        "word_synced": word_synced,
        "lines": [l.to_dict() for l in lines],
        "style": style,
        "width": width,
        "height": height,
        "fps": fps,
        "workers": workers,
        "output": output_path,
    }
    return project


def save_project(project):
    os.makedirs(PROJECTS_DIR, exist_ok=True)
    path = os.path.join(PROJECTS_DIR, f"{project['title']}.json")
    with open(path, "w") as f:
        json.dump(project, f, indent=2)
    print(f"  Project saved -> {path}  (reuse with: --edit {path})")
    return path


def load_project(path):
    with open(path) as f:
        return json.load(f)


def project_to_lines(project):
    return [lrc_parser.LyricLine.from_dict(d) for d in project["lines"]]


def run_render(project, watch=False, watch_every=3, progress_callback=None, control=None,
               workers=None):
    lines = project_to_lines(project)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    t0 = time.monotonic()
    workers = int(project.get("workers", 1) if workers is None else workers)
    if not 1 <= workers <= 10:
        raise ValueError("Chromium workers must be between 1 and 10.")
    renderer.render_video(
        lines, project["style"], project["output"],
        width=project["width"], height=project["height"], fps=project["fps"],
        watch=watch, watch_every=watch_every, progress_callback=progress_callback,
        control=control, workers=workers,
    )
    mins, secs = divmod(int(time.monotonic() - t0), 60)
    print(f"  Render took {mins}m {secs:02d}s")


def open_video(path):
    opener = shutil.which("xdg-open")
    if opener:
        subprocess.Popen([opener, path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        print(f"  Open it yourself: {path}")


def post_render_loop(project, watch=False, watch_every=3):
    """After a seeded render: watch it, save the look as a template, or re-roll with a new seed."""
    while project["style"].get("edit") and project.get("pick"):
        style = project["style"]
        if ask("Open the video to watch it? (y/n)", default="y").lower().startswith("y"):
            open_video(project["output"])
        if ask(f"Save this look [{describe_style(style)}] as a template? (y/n)", default="n").lower().startswith("y"):
            name = ask("Template name")
            print(f"  Saved -> {styles.save_template(name, style)}")
            return
        ans = ask("Render the same song with a different seed? "
                  "(Enter = new random seed, type a seed, or n to stop)", default="")
        if ans.lower() in ("n", "no", "stop", "q"):
            return
        seed = parse_seed(ans)
        style = make_style(project["pick"], seed)
        print(f"\n  Style: {describe_style(style)}\n")
        project = dict(project)
        project["style"] = style
        project["title"] = f"{project['base_title']}_s{re.sub(r'[^A-Za-z0-9_-]+', '_', str(seed))}"
        project["output"] = os.path.join(OUTPUT_DIR, f"{project['title']}.mp4")
        save_project(project)
        run_render(project, watch, watch_every)


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("config", nargs="?")
    parser.add_argument("--edit", "--resume", dest="edit",
                        help="resume/re-render from a saved project JSON without fetching lyrics again")
    parser.add_argument("--offset", type=float)
    parser.add_argument("--stretch", type=float)
    parser.add_argument("--fix-line", nargs=2, metavar=("N", "TIME"))
    parser.add_argument("--watch", action="store_true")
    parser.add_argument("--watch-every", type=int, default=3)
    parser.add_argument("--workers", type=int,
                        help="Chromium frame-rendering workers (1-10; default: saved setting or 1)")
    parser.add_argument("-h", "--help", action="store_true")
    args = parser.parse_args()

    if args.workers is not None and not 1 <= args.workers <= 10:
        parser.error("--workers must be between 1 and 10")

    if args.help:
        print(__doc__)
        return

    if args.edit:
        project = load_project(args.edit)
        if args.workers is not None:
            project["workers"] = args.workers
        lines = project_to_lines(project)

        if args.offset is not None:
            lines = lrc_parser.apply_offset(lines, args.offset)
            print(f"  Applied offset: {args.offset:+.2f}s")
        if args.stretch is not None:
            lines = lrc_parser.apply_stretch(lines, args.stretch)
            print(f"  Applied stretch: x{args.stretch}")
        if args.fix_line is not None:
            idx, new_time = int(args.fix_line[0]), float(args.fix_line[1])
            lines = lrc_parser.fix_line(lines, idx, new_time)
            print(f"  Line {idx} start set to {new_time}s")

        project["lines"] = [l.to_dict() for l in lines]
        save_project(project)
        run_render(project, args.watch, args.watch_every, workers=args.workers)
        return

    if args.config:
        project = load_project(args.config) if args.config.endswith(".json") else None
        if project is None:
            print("  Config mode expects a .json project/config file.")
            sys.exit(1)
        run_render(project, args.watch, args.watch_every, workers=args.workers)
        return

    project = interactive_config(workers=args.workers)
    save_project(project)
    run_render(project, args.watch, args.watch_every, workers=args.workers)
    post_render_loop(project, args.watch, args.watch_every)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n  Stopped.")
        sys.exit(130)
