PRESET = {
    "name": "typo-wall",
    "code": "wall",
    "category": "artistic",
    "order": 90,
    "arr": lambda r: r.sample(["pop", "slam", "wipe", "slide", "zoom"], 3),
    "paths": ["curve", "straight", "wave"],
    "bgs": ["subtle-grid", "solid-gradient", "radial-glow"],
    "size": 1.0,
}
