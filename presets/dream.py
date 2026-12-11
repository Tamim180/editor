from presets._shared import ROMANTIC_FONTS

PRESET = {
    "name": "dream-petals",
    "code": "dream",
    "category": "romantic",
    "order": 120,
    "palettes": [
    {"bg1": "#ffd6e8", "bg2": "#e3c8ff", "text": "#5a2a4a", "accent": "#ff5c9a"},
    {"bg1": "#ffe3d1", "bg2": "#ffc2d4", "text": "#6b2c3e", "accent": "#ff6b6b"},
    {"bg1": "#d9e4ff", "bg2": "#f3d1ff", "text": "#3e2a5e", "accent": "#c34a9c"},
],
    "arr": lambda r: ["blurin", "fade", "rise"],
    "paths": ["curve", "wave", "spiral", "loop", "dotted"],
    "bgs": ["floating-orbs", "aurora", "soft-particles"],
    "size": 1.0,
    "fonts": ROMANTIC_FONTS,
}
