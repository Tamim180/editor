PRESET = {
    "name": "ink-brush",
    "code": "ink",
    "category": "artistic",
    "order": 40,
    "palettes": [
    {"bg1": "#f4efe6", "bg2": "#e6dcc8", "text": "#111111", "accent": "#d62828"},
    {"bg1": "#eee9df", "bg2": "#d9d2c3", "text": "#1b1b1b", "accent": "#1d3557"},
    {"bg1": "#101010", "bg2": "#1c1c1c", "text": "#f5f0e6", "accent": "#e63946"},
],
    "arr": lambda r: ["wipe"] + r.sample(["drop", "slide", "spin", "pop"], 2),
    "paths": ["curve", "wave", "straight", "loop", "spiral"],
    "bgs": ["solid-gradient", "subtle-grid"],
    "size": 1.0,
    "tint_background": False,
}
