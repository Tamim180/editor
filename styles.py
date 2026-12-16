"""
styles.py - Visual style system for lyric videos (v2: layered motion).

A style is a plain dict. Every video rolls MANY independent layers:
  entrance  - how a line arrives
  idle      - continuous motion while the line is on screen (float/breathe/grow...)
  glow      - glow behaviour (pulse / neon flicker / steady / soft)
  exit      - how a line leaves
  wordfx    - what the active word does (word-synced lyrics only)
  background- animated background
  flash     - soft colour flash on each new line (True/False)
  font, palette, layout, size, caps

Presets = hand-picked combos. Random = every layer rolled independently
(deterministic with --seed). Any roll can be saved as a template.
Old templates (without the new keys) still work: missing keys get defaults.

Custom fonts: drop .ttf/.otf files into a "fonts" folder next to this file
and they join the random font pool automatically.
"""

import json
import os
import random

from presets import PRESETS as EDIT_PRESETS
from presets.mix import components as _mix_components

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(HERE, "templates")
FONT_DIR = os.path.join(HERE, "fonts")

ENTRANCE_ANIMATIONS = [
    "pop-zoom", "slide-up", "typewriter", "glitch-in", "flip-3d",
    "bounce-drop", "slide-side", "blur-focus", "spin-in", "elastic-zoom",
    "letter-spread",
]
IDLE_MOTIONS = ["float", "breathe", "grow", "sway", "combo"]
GLOW_MODES = ["pulse", "strong", "flicker", "soft"]
EXIT_ANIMATIONS = ["fade", "slide-up-out", "zoom-out", "blur-out", "drop-out", "shrink-spin"]
PATHS = ["static", "drift-lr", "drift-diag", "orbit", "scatter-travel", "zigzag", "rise"]
CAMERAS = ["none", "zoom", "pan", "sway", "punch", "combo"]
WORD_FX = ["pop-glow", "color-fill", "lift"]

FONT_STACKS = [
    "'Arial Black', Arial, sans-serif",
    "Georgia, 'Times New Roman', serif",
    "'Courier New', Courier, monospace",
    "Verdana, Geneva, sans-serif",
    "'Trebuchet MS', sans-serif",
    "Impact, 'Arial Narrow Bold', sans-serif",
]

PALETTES = [
    {"bg1": "#0f0f1a", "bg2": "#1a1a2e", "text": "#ffffff", "accent": "#ff4d6d"},
    {"bg1": "#1a0b2e", "bg2": "#3d1a5c", "text": "#f5f5f5", "accent": "#00e5ff"},
    {"bg1": "#0d1b2a", "bg2": "#1b263b", "text": "#e0e1dd", "accent": "#ffd60a"},
    {"bg1": "#2b2d42", "bg2": "#1a1a2e", "text": "#edf2f4", "accent": "#ef233c"},
    {"bg1": "#000000", "bg2": "#1a1a1a", "text": "#ffffff", "accent": "#39ff14"},
    {"bg1": "#3a0ca3", "bg2": "#7209b7", "text": "#ffffff", "accent": "#f72585"},
    {"bg1": "#102a43", "bg2": "#243b53", "text": "#f0f4f8", "accent": "#ff8906"},
    {"bg1": "#1b1b2f", "bg2": "#162447", "text": "#f5f5f5", "accent": "#e43f5a"},
    {"bg1": "#071a12", "bg2": "#0b3d2e", "text": "#f1fff8", "accent": "#7CFFCB"},
    {"bg1": "#2a0a0a", "bg2": "#5c1a1a", "text": "#fff5f0", "accent": "#ffb703"},
]

BACKGROUND_TYPES = [
    "solid-gradient", "subtle-grid", "soft-particles",
    "radial-glow", "floating-orbs", "aurora",
]
LAYOUTS = ["center-single", "center-stacked-dim", "bottom-third", "karaoke-bar"]

DEFAULTS = {
    "entrance": "pop-zoom", "idle": "combo", "glow": "pulse", "exit": "fade",
    "wordfx": "pop-glow", "background": "solid-gradient", "flash": False,
    "font": FONT_STACKS[0], "palette": PALETTES[0], "layout": "center-single",
    "size": 68, "caps": False,
    "path": "static", "camera": "none", "ghost": False, "echo": False,
}


def available_fonts():
    fonts = list(FONT_STACKS)
    if os.path.isdir(FONT_DIR):
        for f in sorted(os.listdir(FONT_DIR)):
            if f.lower().endswith((".ttf", ".otf")):
                fonts.append(f"file:{f}")
    return fonts


def normalize(style):
    """Fill any missing keys (e.g. from old templates) with defaults."""
    out = dict(DEFAULTS)
    out.update(style or {})
    if out.get("edit") and out.get("_seed") in (None, ""):
        out["_seed"] = random.randrange(1, 10**6)   # fixed once, saved with the project
    return out


PRESETS = {
    "pen-trail": {"edit": "pen-trail"},
    "shatter-cut": {"edit": "shatter"},
    "ink-brush": {"edit": "ink"},
    "neon-sign": {"edit": "neon"},
    "love-letter": {"edit": "letter"},
    "spotlight": {"edit": "spot"},
    "dream-petals": {"edit": "dream"},
    "constellation": {"edit": "stars"},
    "glitch-tape": {"edit": "glitch"},
    "comic-pop": {"edit": "comic"},
    "paper-cutout": {"edit": "paper"},
    "elastic-bounce": {"edit": "bounce"},
    "orbit-words": {"edit": "orbit"},
    "typo-wall": {"edit": "wall"},
    "pop-neon": {
        "entrance": "pop-zoom", "idle": "combo", "glow": "pulse", "exit": "zoom-out",
        "wordfx": "pop-glow", "background": "floating-orbs", "flash": True,
        "font": FONT_STACKS[0], "palette": PALETTES[5], "layout": "center-single",
        "size": 74, "caps": True,
    },
    "slide-stack": {
        "entrance": "slide-up", "idle": "float", "glow": "soft", "exit": "slide-up-out",
        "wordfx": "color-fill", "background": "subtle-grid", "flash": False,
        "font": FONT_STACKS[3], "palette": PALETTES[0], "layout": "center-stacked-dim",
        "size": 62, "caps": False,
    },
    "typewriter": {
        "entrance": "typewriter", "idle": "breathe", "glow": "flicker", "exit": "fade",
        "wordfx": "lift", "background": "solid-gradient", "flash": False,
        "font": FONT_STACKS[2], "palette": PALETTES[4], "layout": "bottom-third",
        "size": 60, "caps": False,
    },
    "glitch": {
        "entrance": "glitch-in", "idle": "sway", "glow": "flicker", "exit": "blur-out",
        "wordfx": "pop-glow", "background": "radial-glow", "flash": True,
        "font": FONT_STACKS[5], "palette": PALETTES[7], "layout": "center-single",
        "size": 80, "caps": True,
    },
    "flip-elegant": {
        "entrance": "flip-3d", "idle": "grow", "glow": "soft", "exit": "drop-out",
        "wordfx": "lift", "background": "aurora", "flash": False,
        "font": FONT_STACKS[1], "palette": PALETTES[8], "layout": "center-stacked-dim",
        "size": 66, "caps": False,
    },
    "bounce-warm": {
        "entrance": "bounce-drop", "idle": "float", "glow": "pulse", "exit": "shrink-spin",
        "wordfx": "pop-glow", "background": "soft-particles", "flash": True,
        "font": FONT_STACKS[4], "palette": PALETTES[9], "layout": "karaoke-bar",
        "size": 70, "caps": False,
    },
}

PRESETS["pop-neon"].update(path="scatter-travel", camera="punch", ghost=True, echo=True)
PRESETS["slide-stack"].update(path="rise", camera="zoom", ghost=False, echo=False)
PRESETS["typewriter"].update(path="drift-lr", camera="pan", ghost=True, echo=False)
PRESETS["glitch"].update(path="zigzag", camera="combo", ghost=True, echo=True)
PRESETS["flip-elegant"].update(path="orbit", camera="sway", ghost=True, echo=False)
PRESETS["bounce-warm"].update(path="drift-diag", camera="punch", ghost=False, echo=True)


def list_presets():
    return list(PRESETS.keys())


def get_preset(name):
    if name not in PRESETS:
        raise KeyError(f"No preset called '{name}'. Options: {list_presets()}")
    return normalize(PRESETS[name])


def random_style(seed=None):
    """Full randomness: every layer rolled independently."""
    rng = random.Random(seed)
    return {
        "edit": "pen-trail",   # new word-by-word engine (more edits coming)
        "entrance": rng.choice(ENTRANCE_ANIMATIONS),
        "idle": rng.choice(IDLE_MOTIONS),
        "glow": rng.choice(GLOW_MODES),
        "exit": rng.choice(EXIT_ANIMATIONS),
        "wordfx": rng.choice(WORD_FX),
        "background": rng.choice(BACKGROUND_TYPES),
        "flash": rng.random() < 0.5,
        "font": rng.choice(available_fonts()),
        "palette": rng.choice(PALETTES),
        "layout": rng.choice(LAYOUTS),
        "size": rng.choice([60, 66, 72, 78]),
        "caps": rng.random() < 0.4,
        "path": rng.choice(PATHS),
        "camera": rng.choice(CAMERAS),
        "ghost": rng.random() < 0.5,
        "echo": rng.random() < 0.4,
        "_seed": seed if seed not in (None, "") else random.randrange(1, 10**6),
    }


def save_template(name, style):
    os.makedirs(TEMPLATES_DIR, exist_ok=True)
    path = os.path.join(TEMPLATES_DIR, f"{name}.json")
    with open(path, "w") as f:
        json.dump(style, f, indent=2)
    return path


def load_template(name):
    path = os.path.join(TEMPLATES_DIR, f"{name}.json")
    if not os.path.exists(path):
        raise FileNotFoundError(f"No saved template '{name}' at {path}")
    with open(path) as f:
        return normalize(json.load(f))


def list_templates():
    if not os.path.exists(TEMPLATES_DIR):
        return []
    return [f[:-5] for f in os.listdir(TEMPLATES_DIR) if f.endswith(".json")]


# ─── Edit styles (the word-by-word engine) ───────────────────────────────────

EDIT_STYLES = {p["name"]: c for c, p in EDIT_PRESETS.items()
               if c != "mix" or len(_mix_components()) >= 2}


CATEGORIES = ["artistic", "energetic", "chill", "romantic", "sad", "dark", "playful"]


def edit_menu():
    """'category / name' entries, grouped by category."""
    def rank(item):
        cat = EDIT_PRESETS[item[1]].get("category", "other")
        return CATEGORIES.index(cat) if cat in CATEGORIES else len(CATEGORIES)
    return [f"{EDIT_PRESETS[c].get('category', 'other')} / {n}" for n, c in sorted(EDIT_STYLES.items(), key=rank)]


def edit_label(code):
    for name, c in EDIT_STYLES.items():
        if c == code:
            return name
    return code


def edit_style(code, seed=None):
    """A style for one engine edit; seed None -> a fresh random seed."""
    if seed in (None, ""):
        seed = random.randrange(1, 10**6)
    return normalize({"edit": code, "_seed": seed})


def list_options(code):
    """Manual options of a style, for a GUI: {key: {"label": str, "choices": [str]}}.
    Chosen values go in style["options"] = {key: choice}; anything left out follows the seed."""
    return EDIT_PRESETS.get(code, {}).get("options", {})


def pick_edit_for_seed(seed):
    """'Random (any style)': the seed also decides which edit style is used."""
    return random.Random(f"edit-{seed}").choice(list(EDIT_STYLES.values()))


def list_legacy_presets():
    return [n for n, p in PRESETS.items() if not p.get("edit")]
