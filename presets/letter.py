from presets._shared import ROMANTIC_FONTS

PRESET = {
    "name": "love-letter",
    "code": "letter",
    "category": "romantic",
    "order": 110,
    "palettes": [
    {"bg1": "#f6e9d7", "bg2": "#e8d2b5", "text": "#3b1f2b", "accent": "#b5294e"},
    {"bg1": "#fbeef0", "bg2": "#f1cfd8", "text": "#4a1d33", "accent": "#d6336c"},
    {"bg1": "#efe3d0", "bg2": "#d9c3a0", "text": "#2e1a1a", "accent": "#9d0208"},
],
    "arr": lambda r: ["wipe", "fade", r.choice(["rise", "pop"])],
    "paths": ["curve", "loop", "wave", "spiral"],
    "bgs": ["solid-gradient", "radial-glow"],
    "size": 1.0,
    "fonts": ROMANTIC_FONTS,
    "tint_background": False,
}
