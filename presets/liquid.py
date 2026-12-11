PRESET = {
    "name": "liquid-morph",
    "code": "liquid",
    "category": "chill",
    "order": 170,
    "palettes": [
    {"bg1": "#12002b", "bg2": "#4b1d8f", "text": "#ffffff", "accent": "#ff7ae6"},
    {"bg1": "#001d3d", "bg2": "#006d77", "text": "#e0fbfc", "accent": "#83f5d9"},
    {"bg1": "#2d0b00", "bg2": "#a63d00", "text": "#fff1d6", "accent": "#ffd166"},
],
    "arr": lambda r: r.sample(["blurin", "zoom", "pop", "fade"], 3),
    "paths": ["fly"],
    "bgs": ["floating-orbs", "aurora", "radial-glow"],
    "size": 1.15,
}
