PRESET = {
    "name": "neon-sign",
    "code": "neon",
    "category": "chill",
    "order": 50,
    "palettes": [
    {"bg1": "#05010f", "bg2": "#140428", "text": "#ff4fd8", "accent": "#00f0ff"},
    {"bg1": "#020b0a", "bg2": "#06231f", "text": "#fff35c", "accent": "#39ff14"},
    {"bg1": "#0a0214", "bg2": "#1d0733", "text": "#ffb347", "accent": "#ff2e63"},
    {"bg1": "#00060f", "bg2": "#001d3d", "text": "#7df9ff", "accent": "#ff00e5"},
],
    "arr": lambda r: ["flicker"] + r.sample(["zoom", "glitch", "pop"], 2),
    "paths": ["circuit", "zigzag", "straight", "circuit"],
    "bgs": ["subtle-grid", "radial-glow", "solid-gradient", "floating-orbs"],
    "size": 1.0,
}
