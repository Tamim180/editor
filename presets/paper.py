PRESET = {
    "name": "paper-cutout",
    "code": "paper",
    "category": "artistic",
    "order": 160,
    "palettes": [
    {"bg1": "#c9a77c", "bg2": "#b58a5a", "text": "#2b1d12", "accent": "#e4572e"},
    {"bg1": "#f0ead6", "bg2": "#dcd3b6", "text": "#202020", "accent": "#2a9d8f"},
    {"bg1": "#e8dcc4", "bg2": "#cdb893", "text": "#1f1a17", "accent": "#b5179e"},
],
    "arr": lambda r: r.sample(["drop", "slide", "spin", "zoom", "pop"], 3),
    "paths": ["curve", "loop", "wave", "zigzag"],
    "bgs": ["solid-gradient", "subtle-grid"],
    "size": 1.05,
    "fonts": ["'Comic Sans MS', 'Marker Felt', 'Segoe Print', cursive", "'Courier New', Courier, monospace",
               "Georgia, 'Times New Roman', serif", "'Trebuchet MS', sans-serif"],
    "tint_background": False,
}
