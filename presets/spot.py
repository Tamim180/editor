from presets._shared import ROMANTIC_FONTS

PRESET = {
    "name": "spotlight",
    "code": "spot",
    "category": "romantic",
    "order": 100,
    "palettes": [
    {"bg1": "#2a0a1a", "bg2": "#5c1a3a", "text": "#ffe4ec", "accent": "#ff6b9d"},
    {"bg1": "#1a0b1e", "bg2": "#3d1654", "text": "#ffd9f0", "accent": "#ff8fcf"},
    {"bg1": "#2b0f12", "bg2": "#6b2230", "text": "#fff0e6", "accent": "#ffb4a2"},
    {"bg1": "#120a1f", "bg2": "#2d1b4e", "text": "#e9d8ff", "accent": "#c77dff"},
    {"bg1": "#1c0f1a", "bg2": "#4a2038", "text": "#fff5e1", "accent": "#ffcf9f"},
],
    "arr": lambda r: ["fade", "rise", "pop"],
    "paths": ["fly"],
    "bgs": ["radial-glow", "solid-gradient"],
    "size": 1.15,
    "fonts": ROMANTIC_FONTS,
}
