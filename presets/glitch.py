PRESET = {
    "name": "glitch-tape",
    "code": "glitch",
    "category": "energetic",
    "order": 60,
    "palettes": [
    {"bg1": "#07070c", "bg2": "#14101f", "text": "#ffffff", "accent": "#ff2d95"},
    {"bg1": "#030a0c", "bg2": "#0b1d22", "text": "#e8fffb", "accent": "#00f0ff"},
    {"bg1": "#0c0703", "bg2": "#201208", "text": "#fff3e0", "accent": "#ffe600"},
],
    "arr": lambda r: ["glitch"] + r.sample(["wipe", "flicker", "zoom"], 2),
    "paths": ["zigzag", "circuit", "straight", "fly"],
    "bgs": ["solid-gradient", "subtle-grid", "radial-glow"],
    "size": 1.0,
}
