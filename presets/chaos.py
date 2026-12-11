from presets._shared import ARRIVALS

PRESET = {
    "name": "chaos-collage",
    "code": "chaos",
    "category": "energetic",
    "order": 180,
    "palettes": [
    {"bg1": "#ff006e", "bg2": "#ffbe0b", "text": "#ffffff", "accent": "#3a86ff"},
    {"bg1": "#06d6a0", "bg2": "#ef476f", "text": "#111111", "accent": "#ffd166"},
    {"bg1": "#7b2cbf", "bg2": "#f72585", "text": "#ffffff", "accent": "#4cc9f0"},
],
    "arr": lambda r: r.sample(ARRIVALS, 5),
    "paths": ["zigzag", "lightning", "loop", "spiral"],
    "bgs": ["solid-gradient"],
    "size": 1.15,
}
