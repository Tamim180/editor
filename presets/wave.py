PRESET = {
    "name": "wave-rider",
    "code": "wave",
    "category": "chill",
    "order": 150,
    "palettes": [
    {"bg1": "#03045e", "bg2": "#0077b6", "text": "#ffffff", "accent": "#00f5d4"},
    {"bg1": "#2b0a3d", "bg2": "#ff4d6d", "text": "#fff1e6", "accent": "#ffd166"},
    {"bg1": "#0b132b", "bg2": "#1c2541", "text": "#e0fbfc", "accent": "#5bc0be"},
],
    "arr": lambda r: r.sample(["rise", "pop", "slide", "fade"], 3),
    "paths": ["fly"],
    "bgs": ["solid-gradient", "aurora", "floating-orbs"],
    "size": 1.0,
}
