# Copy this file to presets/my_style.py (no leading underscore) and edit it.
from presets._shared import ARRIVALS

PRESET = {
    "name": "my-style",     # CHANGE: name shown in the menu
    "code": "my-style",     # CHANGE: unique id
    "order": 1000,
    "category": "sad",     # CHANGE: artistic, energetic, chill, romantic, sad or dark
    "palettes": [{"bg1": "#05010f", "bg2": "#140428", "text": "#ffffff", "accent": "#00f0ff"}],
    "arr": lambda r: r.sample(ARRIVALS, 3),
    "paths": ["curve", "wave"],
    "bgs": ["radial-glow", "aurora"],
    "size": 1.0,
    # Optional custom drawing (JavaScript). Available hooks:
    # HOOKS.background, HOOKS.word, HOOKS.overWord, HOOKS.camera
    "js": r"""
HOOKS.background = (ctx, t, pal) => {};
HOOKS.word = (st, word, t) => {};
HOOKS.overWord = (ctx, word, t, pal) => {};
HOOKS.camera = (cam, t, word) => {};
""",
}
