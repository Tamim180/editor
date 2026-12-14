# Copy this file to presets/my_style.py (no leading underscore) and edit it.
# Drop the file in the presets/ folder: the menu, random mode and GUI pick it up by themselves.
from presets._color import make_palette      # random palette generator (a fresh palette per seed)
from presets._rand import JS as RJS          # JS helpers: V, pick, between, SV, activity, heldAt, curTok, wrap


def _pal(r):
    # r is a random.Random seeded per video. Ranges keep every roll readable.
    return make_palette(r, hues=(0.0, 1.0), bg_s=(.3, .8), bg_l=(.04, .1), accent_s=(.6, 1.0), accent_l=(.55, .7))


PRESET = {
    "name": "my-style",        # CHANGE: name shown in the menu
    "code": "my-style",        # CHANGE: unique id
    "order": 1000,
    "category": "chill",       # CHANGE: artistic, energetic, chill, romantic, sad or dark
    "palette_fn": _pal,        # random palettes (or use "palettes": [ {...}, ... ] for a fixed list)
    "keep_colors": True,       # True = keep the generated colours (no extra random hue shift)
    "arr": lambda r: r.sample(["fade", "rise", "pop", "slide", "zoom", "blurin"], 3),   # word arrivals, picked at random
    "paths": ["curve", "wave", "fly"],                 # pen-line types, picked at random per section
    "bgs": ["radial-glow", "aurora"],                  # built-in backgrounds, picked at random per section
    "size": (1.0, 1.2),        # word size multiplier: a number, or a (min, max) range rolled per video
    # "fonts": ["Georgia, serif", "'Courier New', monospace"],   # optional font pool (picked per section)
    # Optional custom drawing (JavaScript). Make everything depend on the seed (pick/between/SV) so each video differs.
    # Hooks: HOOKS.background (under words), HOOKS.overWord, HOOKS.word, HOOKS.camera, HOOKS.top (over everything)
    "js": RJS + r"""
HOOKS.background = (ctx, t, pal) => {};
HOOKS.word = (st, word, t) => {};
HOOKS.overWord = (ctx, word, t, pal) => {};
HOOKS.camera = (cam, t, word) => {};
HOOKS.top = (c, t, pal, sectionIndex) => {};
""",
}
