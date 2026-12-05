#!/usr/bin/env python3
"""
lrcvid - Lyric Motion Graphics Video Generator

Usage:
  python main.py                              interactive mode
  python main.py config.json                  config file mode
  python main.py --edit project.json [opts]   re-render / fix sync on an existing project

Sync-fix options (used with --edit):
  --offset SECONDS     shift every timestamp (e.g. --offset 1.2 or --offset -0.8)
  --stretch RATIO      multiply every timestamp (e.g. --stretch 1.03) for tempo drift
  --fix-line N TIME    manually set line N's start time to TIME seconds
"""

import argparse
import json
import os
import sys

import lrc_parser
import styles
import renderer
import fetcher

PROJECTS_DIR = os.path.join(os.path.dirname(__file__), "projects")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")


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


def choose_style_interactive():
    mode = ask_choice(
        "How do you want the visual style picked?",
        ["random", "preset", "template"],
        default="random",
    )
    if mode == "random":
        seed_raw = ask("Seed (blank = different every time)", default="")
        seed = int(seed_raw) if seed_raw.strip().isdigit() else (seed_raw.strip() or None)
        style = styles.random_style(seed=seed)
        print(f"\n  Rolled style: entrance={style['entrance']}, "
              f"font={style['font']}, background={style['background']}, "
              f"layout={style['layout']}\n")
        if ask("Save this as a template for reuse later? (y/n)", default="n").lower() == "y":
            name = ask("Template name")
            path = styles.save_template(name, style)
            print(f"  Saved -> {path}")
        return style
    elif mode == "preset":
        name = ask_choice("Pick a preset", styles.list_presets(), default=styles.list_presets()[0])
        return styles.get_preset(name)
    else:
        existing = styles.list_templates()
        if not existing:
            print("  No saved templates yet — falling back to random.")
            return styles.random_style()
        name = ask_choice("Pick a saved template", existing, default=existing[0])
        return styles.load_template(name)


def interactive_config():
    print(f"\n{'='*60}")
    print("  lrcvid  -  interactive setup")
    print(f"{'='*60}\n")

    source = ask_choice(
        "Lyrics source",
        ["fetch automatically (song name + artist)", "use a local .lrc file"],
        default="fetch automatically (song name + artist)",
    )

    if source.startswith("fetch"):
        song_title = ask("Song title")
        artist = ask("Artist")
        lrc_path, _ = fetcher.fetch_lyrics(song_title, artist)
        if lrc_path is None:
            print("  Couldn't find lyrics automatically for that song/artist. "
                  "Double-check spelling, or supply a local .lrc file instead.")
            sys.exit(1)
    else:
        lrc_path = ask("Path to .lrc file")
        if not os.path.exists(lrc_path):
            print(f"  ! File not found: {lrc_path}")
            sys.exit(1)

    # Re-parse from disk either way - this is the single source of truth for
    # whether word-level timing is actually usable (fetcher's own flag is
    # just a hint for its log messages).
    lines, word_synced = lrc_parser.parse_lrc(lrc_path)
    if word_synced:
        print(f"  Found WORD-LEVEL timing ({len(lines)} lines). Full kinetic word-by-word available.")
    else:
        print(f"  Only LINE-LEVEL timing found ({len(lines)} lines). "
              f"Rendering whole lines at a time — not estimating word timing.")

    title = ask("Project name (used for output filename)", default="lyric_video")
    if title.lower().endswith(".mp4"):
        title = title[:-4]
    width = int(ask("Width", default=1080))
    height = int(ask("Height", default=1920))
    fps = int(ask("FPS", default=30))

    style = choose_style_interactive()

    output_path = os.path.join(OUTPUT_DIR, f"{title}.mp4")

    project = {
        "title": title,
        "lrc_path": os.path.abspath(lrc_path),
        "word_synced": word_synced,
        "lines": [l.to_dict() for l in lines],
        "style": style,
        "width": width,
        "height": height,
        "fps": fps,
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


def run_render(project):
    lines = project_to_lines(project)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    renderer.render_video(
        lines, project["style"], project["output"],
        width=project["width"], height=project["height"], fps=project["fps"],
    )


def main():
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("config", nargs="?")
    parser.add_argument("--edit")
    parser.add_argument("--offset", type=float)
    parser.add_argument("--stretch", type=float)
    parser.add_argument("--fix-line", nargs=2, metavar=("N", "TIME"))
    parser.add_argument("-h", "--help", action="store_true")
    args = parser.parse_args()

    if args.help:
        print(__doc__)
        return

    if args.edit:
        project = load_project(args.edit)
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
        run_render(project)
        return

    if args.config:
        project = load_project(args.config) if args.config.endswith(".json") else None
        if project is None:
            print("  Config mode expects a .json project/config file.")
            sys.exit(1)
    else:
        project = interactive_config()
        save_project(project)

    run_render(project)


if __name__ == "__main__":
    main()
