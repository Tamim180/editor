from presets._shared import ROMANTIC_FONTS

PRESET = {
    "name": "constellation",
    "code": "stars",
    "category": "romantic",
    "order": 130,
    "palettes": [
    {"bg1": "#050816", "bg2": "#0d1b3a", "text": "#e8f0ff", "accent": "#ffd6a5"},
    {"bg1": "#0b0620", "bg2": "#241247", "text": "#f0e6ff", "accent": "#ffb3de"},
    {"bg1": "#02060f", "bg2": "#0a2540", "text": "#e6f7ff", "accent": "#9be7ff"},
],
    "arr": lambda r: r.sample(["fade", "zoom", "pop", "rise"], 3),
    "paths": ["straight", "straight", "curve"],
    "bgs": ["soft-particles", "floating-orbs", "aurora"],
    "size": 1.0,
    "fonts": ROMANTIC_FONTS,
}
