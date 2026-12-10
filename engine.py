"""
engine.py - word-by-word "edit styles". First style: PEN TRAIL.

Python = the DIRECTOR: reads the lyric timing, splits the song into
sections, and plans every word (position, size, arrival effect, idle
motion), every pen path between words, and every camera/background mood.
JavaScript (in the page) = the RENDERER: draws that plan for any time t.

Pen Trail rules:
  * one word at a time, each in its own place on screen
  * arrives with an effect, then does a small motion while it is sung
  * held/elongated words (>= 0.9s) shake harder and grow until the note
    ends, then snap + burst
  * in instrumental gaps a glowing pen draws a line (curve, zigzag, spiral,
    loop, wave, lightning, straight, dotted) to where the next word appears;
    some sections use no line (the word flies in instead)
  * every SECTION of the song gets its own placement pattern, line type,
    arrival effects, font, colours, background and camera; repeated
    sections (chorus) get the same look. Seed -> same video.
"""

import colorsys
import json
import math
import os
import random
import re
import zlib

import styles

ARRIVALS = ["slam", "pop", "slide", "spin", "letters", "glitch", "zoom", "drop", "wipe"]
IDLES = ["breathe", "wobble", "drift", "orbit", "pulse"]
PATH_TYPES = ["curve", "zigzag", "spiral", "loop", "wave", "lightning", "straight", "dotted", "fly"]
PATTERNS = ["scatter", "diagonal", "rows", "spiral", "corners"]
CAMERAS = ["push", "follow", "sway", "punch"]

NEON_PALS = [
    {"bg1": "#05010f", "bg2": "#140428", "text": "#ff4fd8", "accent": "#00f0ff"},
    {"bg1": "#020b0a", "bg2": "#06231f", "text": "#fff35c", "accent": "#39ff14"},
    {"bg1": "#0a0214", "bg2": "#1d0733", "text": "#ffb347", "accent": "#ff2e63"},
    {"bg1": "#00060f", "bg2": "#001d3d", "text": "#7df9ff", "accent": "#ff00e5"},
]
INK_PALS = [
    {"bg1": "#f4efe6", "bg2": "#e6dcc8", "text": "#111111", "accent": "#d62828"},
    {"bg1": "#eee9df", "bg2": "#d9d2c3", "text": "#1b1b1b", "accent": "#1d3557"},
    {"bg1": "#101010", "bg2": "#1c1c1c", "text": "#f5f0e6", "accent": "#e63946"},
]
LETTER_PALS = [
    {"bg1": "#f6e9d7", "bg2": "#e8d2b5", "text": "#3b1f2b", "accent": "#b5294e"},
    {"bg1": "#fbeef0", "bg2": "#f1cfd8", "text": "#4a1d33", "accent": "#d6336c"},
    {"bg1": "#efe3d0", "bg2": "#d9c3a0", "text": "#2e1a1a", "accent": "#9d0208"},
]
ROSE_PALS = [
    {"bg1": "#2a0a1a", "bg2": "#5c1a3a", "text": "#ffe4ec", "accent": "#ff6b9d"},
    {"bg1": "#1a0b1e", "bg2": "#3d1654", "text": "#ffd9f0", "accent": "#ff8fcf"},
    {"bg1": "#2b0f12", "bg2": "#6b2230", "text": "#fff0e6", "accent": "#ffb4a2"},
    {"bg1": "#120a1f", "bg2": "#2d1b4e", "text": "#e9d8ff", "accent": "#c77dff"},
    {"bg1": "#1c0f1a", "bg2": "#4a2038", "text": "#fff5e1", "accent": "#ffcf9f"},
]
PASTEL_PALS = [
    {"bg1": "#ffd6e8", "bg2": "#e3c8ff", "text": "#5a2a4a", "accent": "#ff5c9a"},
    {"bg1": "#ffe3d1", "bg2": "#ffc2d4", "text": "#6b2c3e", "accent": "#ff6b6b"},
    {"bg1": "#d9e4ff", "bg2": "#f3d1ff", "text": "#3e2a5e", "accent": "#c34a9c"},
]
NIGHT_PALS = [
    {"bg1": "#050816", "bg2": "#0d1b3a", "text": "#e8f0ff", "accent": "#ffd6a5"},
    {"bg1": "#0b0620", "bg2": "#241247", "text": "#f0e6ff", "accent": "#ffb3de"},
    {"bg1": "#02060f", "bg2": "#0a2540", "text": "#e6f7ff", "accent": "#9be7ff"},
]
ROMANTIC_FONTS = [
    "'Brush Script MT', 'Segoe Script', 'Lucida Handwriting', cursive",
    "Georgia, 'Times New Roman', serif",
    "'Palatino Linotype', Palatino, 'Book Antiqua', serif",
    "'Trebuchet MS', sans-serif",
]
GLITCH_PALS = [
    {"bg1": "#07070c", "bg2": "#14101f", "text": "#ffffff", "accent": "#ff2d95"},
    {"bg1": "#030a0c", "bg2": "#0b1d22", "text": "#e8fffb", "accent": "#00f0ff"},
    {"bg1": "#0c0703", "bg2": "#201208", "text": "#fff3e0", "accent": "#ffe600"},
]
BOUNCE_PALS = [
    {"bg1": "#ffe5ec", "bg2": "#ffc2d1", "text": "#3a0ca3", "accent": "#ff006e"},
    {"bg1": "#fff3b0", "bg2": "#ffd166", "text": "#073b4c", "accent": "#ef476f"},
    {"bg1": "#d8f3dc", "bg2": "#95d5b2", "text": "#1b4332", "accent": "#ff7b00"},
    {"bg1": "#caf0f8", "bg2": "#90e0ef", "text": "#03045e", "accent": "#f72585"},
]
COMIC_PALS = [
    {"bg1": "#ffe14d", "bg2": "#ffc300", "text": "#111111", "accent": "#e63946"},
    {"bg1": "#8ecae6", "bg2": "#4ea8de", "text": "#111111", "accent": "#ffb703"},
    {"bg1": "#ffd6e0", "bg2": "#ffb3c6", "text": "#1d1d1d", "accent": "#3a86ff"},
]
WAVE_PALS = [
    {"bg1": "#03045e", "bg2": "#0077b6", "text": "#ffffff", "accent": "#00f5d4"},
    {"bg1": "#2b0a3d", "bg2": "#ff4d6d", "text": "#fff1e6", "accent": "#ffd166"},
    {"bg1": "#0b132b", "bg2": "#1c2541", "text": "#e0fbfc", "accent": "#5bc0be"},
]
PAPER_PALS = [
    {"bg1": "#c9a77c", "bg2": "#b58a5a", "text": "#2b1d12", "accent": "#e4572e"},
    {"bg1": "#f0ead6", "bg2": "#dcd3b6", "text": "#202020", "accent": "#2a9d8f"},
    {"bg1": "#e8dcc4", "bg2": "#cdb893", "text": "#1f1a17", "accent": "#b5179e"},
]
LIQUID_PALS = [
    {"bg1": "#12002b", "bg2": "#4b1d8f", "text": "#ffffff", "accent": "#ff7ae6"},
    {"bg1": "#001d3d", "bg2": "#006d77", "text": "#e0fbfc", "accent": "#83f5d9"},
    {"bg1": "#2d0b00", "bg2": "#a63d00", "text": "#fff1d6", "accent": "#ffd166"},
]
CHAOS_PALS = [
    {"bg1": "#ff006e", "bg2": "#ffbe0b", "text": "#ffffff", "accent": "#3a86ff"},
    {"bg1": "#06d6a0", "bg2": "#ef476f", "text": "#111111", "accent": "#ffd166"},
    {"bg1": "#7b2cbf", "bg2": "#f72585", "text": "#ffffff", "accent": "#4cc9f0"},
]
COMIC_FONTS = ["Impact, 'Arial Narrow Bold', sans-serif", "'Arial Black', Arial, sans-serif",
               "'Comic Sans MS', 'Chalkboard SE', cursive"]
PAPER_FONTS = ["'Comic Sans MS', 'Marker Felt', 'Segoe Print', cursive", "'Courier New', Courier, monospace",
               "Georgia, 'Times New Roman', serif", "'Trebuchet MS', sans-serif"]
MODE_PALS = {"comic": COMIC_PALS, "wave": WAVE_PALS, "paper": PAPER_PALS, "liquid": LIQUID_PALS,
             "chaos": CHAOS_PALS, "glitch": GLITCH_PALS, "bounce": BOUNCE_PALS, "neon": NEON_PALS, "ink": INK_PALS, "letter": LETTER_PALS, "spot": ROSE_PALS,
             "dream": PASTEL_PALS, "stars": NIGHT_PALS}
MODE_CFG = {
    "comic": dict(arr=lambda r: ["slam", "pop", "zoom"], paths=["fly"], bgs=["solid-gradient"], size=1.15, fonts=COMIC_FONTS),
    "wave": dict(arr=lambda r: r.sample(["rise", "pop", "slide", "fade"], 3), paths=["fly"],
                 bgs=["solid-gradient", "aurora", "floating-orbs"], size=1.0),
    "paper": dict(arr=lambda r: r.sample(["drop", "slide", "spin", "zoom", "pop"], 3),
                  paths=["curve", "loop", "wave", "zigzag"], bgs=["solid-gradient", "subtle-grid"], size=1.05, fonts=PAPER_FONTS),
    "liquid": dict(arr=lambda r: r.sample(["blurin", "zoom", "pop", "fade"], 3), paths=["fly"],
                   bgs=["floating-orbs", "aurora", "radial-glow"], size=1.15),
    "chaos": dict(arr=lambda r: r.sample(ARRIVALS, 5), paths=["zigzag", "lightning", "loop", "spiral"],
                  bgs=["solid-gradient"], size=1.15),
    "glitch": dict(arr=lambda r: ["glitch"] + r.sample(["wipe", "flicker", "zoom"], 2),
                   paths=["zigzag", "circuit", "straight", "fly"],
                   bgs=["solid-gradient", "subtle-grid", "radial-glow"], size=1.0),
    "bounce": dict(arr=lambda r: ["hop"], paths=["fly"],
                   bgs=["soft-particles", "floating-orbs", "solid-gradient"], size=1.1),
    "orbit": dict(arr=lambda r: r.sample(["pop", "zoom", "spin", "fade"], 3), paths=["fly"],
                  bgs=["radial-glow", "floating-orbs", "aurora", "solid-gradient"], size=1.1),
    "wall": dict(arr=lambda r: r.sample(["pop", "slam", "wipe", "slide", "zoom"], 3), paths=["curve", "straight", "wave"],
                 bgs=["subtle-grid", "solid-gradient", "radial-glow"], size=1.0),
    "letter": dict(arr=lambda r: ["wipe", "fade", r.choice(["rise", "pop"])], paths=["curve", "loop", "wave", "spiral"],
                   bgs=["solid-gradient", "radial-glow"], size=1.0, fonts=ROMANTIC_FONTS),
    "spot": dict(arr=lambda r: ["fade", "rise", "pop"], paths=["fly"],
                 bgs=["radial-glow", "solid-gradient"], size=1.15, fonts=ROMANTIC_FONTS),
    "dream": dict(arr=lambda r: ["blurin", "fade", "rise"], paths=["curve", "wave", "spiral", "loop", "dotted"],
                  bgs=["floating-orbs", "aurora", "soft-particles"], size=1.0, fonts=ROMANTIC_FONTS),
    "stars": dict(arr=lambda r: r.sample(["fade", "zoom", "pop", "rise"], 3), paths=["straight", "straight", "curve"],
                  bgs=["soft-particles", "floating-orbs", "aurora"], size=1.0, fonts=ROMANTIC_FONTS),
    "shatter": dict(arr=lambda r: ["slam"], paths=["lightning", "straight", "fly"],
                    bgs=["solid-gradient", "radial-glow", "subtle-grid"], size=1.2),
    "tunnel": dict(arr=lambda r: ["pop"], paths=["fly"],
                   bgs=["radial-glow", "floating-orbs", "solid-gradient"], size=1.1),
    "ink": dict(arr=lambda r: ["wipe"] + r.sample(["drop", "slide", "spin", "pop"], 2),
                paths=["curve", "wave", "straight", "loop", "spiral"],
                bgs=["solid-gradient", "subtle-grid"], size=1.0),
    "neon": dict(arr=lambda r: ["flicker"] + r.sample(["zoom", "glitch", "pop"], 2),
                 paths=["circuit", "zigzag", "straight", "circuit"],
                 bgs=["subtle-grid", "radial-glow", "solid-gradient", "floating-orbs"], size=1.0),
}


def _shift_hex(h, deg):
    r, g, b = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    hh, s, v = colorsys.rgb_to_hsv(r, g, b)
    r, g, b = colorsys.hsv_to_rgb((hh + deg / 360.0) % 1.0, s, v)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def _hue_palette(p, deg, shift_bg=True):
    q = dict(p)
    q["accent"] = _shift_hex(p["accent"], deg)
    if shift_bg:
        q["bg1"], q["bg2"] = _shift_hex(p["bg1"], deg), _shift_hex(p["bg2"], deg)
    return q


def _roll_fx(r, mode):
    """Per-section 'extras' layer, rolled independently of the edit style so every run differs."""
    fx = {
        "burst": r.choice(["auto", "auto", "circle", "heart", "star", "rect", "confetti", "spark", "ring", "pixel", "petal"]),
        "bn": r.randint(8, 26), "bs": round(r.uniform(.6, 1.6), 2), "bg": r.choice([0, 0, 120, 260, 420]),
        "ring": r.choice(["circle", "circle", "double", "square", "diamond", "dashed", "none"]),
        "ul": r.choice(["line", "wavy", "double", "dotted", "marker"]),
        "pen": {"dash": r.choice(["solid", "solid", "dashed", "dotted", "double"]),
                "head": r.choice(["dot", "star", "heart", "ring", "arrow", "none"]),
                "w": round(r.uniform(.7, 1.6), 2), "glow": round(r.uniform(.4, 1.7), 2)},
        "decor": {"shape": r.choice(["none", "sparkle", "bubble", "square", "triangle", "plus", "dot", "ring", "line"]),
                  "n": r.randint(8, 28), "motion": r.choice(["rise", "fall", "drift", "twinkle", "orbit"]),
                  "size": round(r.uniform(.7, 1.6), 2), "alpha": round(r.uniform(.2, .6), 2)},
        "overlay": r.choice(["none", "none", "grain", "scan", "stripes", "light"]),
        "text": {"stroke": r.choice([0, 0, 3, 5]), "shadow": r.choice(["default", "hard", "long", "none"]),
                 "skew": r.choice([0, 0, -8, 8]), "spacing": r.choice([-2, 0, 0, 2, 4]),
                 "weight": r.choice([700, 800, 900]), "case": r.choice(["auto", "auto", "auto", "lower"])},
        "exit": r.choice(["fade", "slide-up", "slide-down", "slide-left", "slide-right", "zoom-out", "blur", "spin"]),
        "trans": r.choice(["flash", "zoom", "none", "none"]),
        "tempo": round(r.uniform(.75, 1.4), 2),
        "emph": 12,
        "cam": {"zoom": round(r.uniform(.6, 1.7), 2), "tilt": r.choice([0, 0, -2, 2, -3.5, 3.5]),
                "shake": r.choice([0, 0, .5, 1])},
    }
    if mode == "glitch":
        fx["overlay"] = "none"
    return fx


def _apply_fx_overrides(fx, overrides):
    """Apply only explicit manual picks; omitted/Random values keep their roll."""
    for key, value in (overrides or {}).items():
        if value in (None, "Random", ""):
            continue
        if "." in key:
            parent, child = key.split(".", 1)
            if isinstance(fx.get(parent), dict):
                fx[parent][child] = value
        elif key in fx:
            fx[key] = value


def _crc(s):
    return zlib.crc32(str(s).encode())


def _norm(t):
    return re.sub(r"[^a-z0-9 ]", "", t.lower()).strip()


def _seed_int(v):
    if v in (None, ""):
        return 1
    try:
        return int(v)
    except (TypeError, ValueError):
        return _crc(v)


# ───────────────────────── tokens ─────────────────────────

def _line_tokens(l):
    out = []
    if l.words:
        ends = getattr(l, "ends", None) or [None] * len(l.words)
        for j, (s, t) in enumerate(l.words):
            nxt = l.words[j + 1][0] if j + 1 < len(l.words) else None
            e = ends[j] if j < len(ends) and ends[j] is not None else None
            if e is None:
                e = nxt if nxt is not None else min(l.end, s + 1.2)
            if nxt is not None and e > nxt:
                e = nxt
            out.append({"text": t, "start": s, "end": max(e, s + 0.12), "kind": "word"})
    else:
        dur = max(l.end - l.start, 0.5)
        est = min(dur, max(1.8, len(l.text) * 0.09))   # estimated sung length; rest = instrumental
        out.append({"text": l.text, "start": l.start, "end": l.start + est, "kind": "line"})
    return out


# ───────────────────────── placement ─────────────────────────

def _pos(pattern, k, rng, prev, order, W, H):
    if pattern == "scatter":
        c = (0.5, 0.5)
        for _ in range(14):
            c = (rng.uniform(.18, .82), rng.uniform(.2, .8))
            if prev is None or math.hypot(c[0] - prev[0], (c[1] - prev[1]) * H / W) > .32:
                break
        return c
    if pattern == "diagonal":
        q = (k % 7) / 6
        y = .22 + .56 * q if (k // 7) % 2 == 0 else .78 - .56 * q
        return (.2 + .6 * q + rng.uniform(-.04, .04), y + rng.uniform(-.04, .04))
    if pattern == "rows":
        return (.25 + .5 * (k % 2) + rng.uniform(-.08, .08), .18 + .64 * ((k % 6) / 5))
    if pattern == "spiral":
        a = k * .95
        r = .14 + .26 * ((k % 12) / 11)
        return (.5 + r * math.cos(a) * .9, .5 + r * math.sin(a) * .65)
    if pattern == "corners":
        pts = [(.25, .25), (.75, .25), (.75, .75), (.25, .75), (.5, .5)]
        c = pts[order[k % 5]]
        return (c[0] + rng.uniform(-.04, .04), c[1] + rng.uniform(-.04, .04))
    return (.5 + rng.uniform(-.06, .06), .5 + rng.uniform(-.08, .08))


def _wall_layout(rows, W, H, caps):
    """Pack a section's lines into a poster: one row per lyric line, rows stacked and centred."""
    wf = .68 if caps else .6
    sizes, heights = [], []
    for row in rows:
        if row[0]["kind"] == "line":
            s = 64
        else:
            nch = sum(len(t["text"]) for t in row) + .5 * (len(row) - 1)
            s = max(60, min(190, W * .86 / (wf * max(nch, 1))))
        sizes.append(s)
        heights.append(s * 1.15)
    f = min(1.0, H * .78 / max(sum(heights), 1))
    sizes = [s * f for s in sizes]
    heights = [h * f for h in heights]
    out, y = [], (H - sum(heights)) / 2
    for row, s, h in zip(rows, sizes, heights):
        cy = y + h / 2
        if row[0]["kind"] == "line":
            out.append((W / 2, cy, s))
        else:
            widths = [wf * s * len(t["text"]) for t in row]
            gap = s * .35
            x = (W - (sum(widths) + gap * (len(row) - 1))) / 2
            for w in widths:
                out.append((x + w / 2, cy, s))
                x += w + gap
        y += h
    return [(round(a, 1), round(b, 1), int(c)) for a, b, c in out]


def _size(tok, rng, W, caps, mul=1):
    if tok["kind"] == "line":
        return 56
    n = max(len(tok["text"]), 1)
    s = (150 - 9 * n) * rng.uniform(.85, 1.25) * mul
    s = max(70, min(s, 190))
    s = min(s, (W * .84) / ((0.68 if caps else 0.6) * n))
    return int(max(s, 52))


# ───────────────────────── director ─────────────────────────

def build_plan(lines, style, W, H):
    seed = _seed_int(style.get("_seed"))
    rng = random.Random(seed)
    mode = style.get("edit") or "pen-trail"
    if mode not in MODE_CFG:
        mode = "pen-trail"
    pool = MODE_PALS.get(mode, styles.PALETTES)
    video_pals = rng.sample(pool, min(3, len(pool)))
    manual_fx = style.get("fx_mode") == "manual"
    fx_overrides = style.get("fx_overrides", {}) if manual_fx else {}
    rfx = random.Random(seed * 65537 + 11)          # separate stream: extras never disturb the layout dice
    hue_override = fx_overrides.get("hue")
    hue = float(hue_override) if hue_override not in (None, "Random", "") else (
        rfx.uniform(0, 360) if rfx.random() < .85 else 0.0)
    video_pals = [_hue_palette(p, hue + (0 if hue_override not in (None, "Random", "") else rfx.uniform(-25, 25)),
                               mode not in ("ink", "paper", "letter"))
                  for p in video_pals]
    size_mul = MODE_CFG[mode]["size"] if mode in MODE_CFG else 1
    fonts = styles.available_fonts()
    if mode in MODE_CFG and "fonts" in MODE_CFG[mode]:   # romantic styles: script/serif fonts + your fonts/ folder
        fonts = MODE_CFG[mode]["fonts"] + [f for f in fonts if f.startswith("file:")]

    ls = [l for l in lines if l.text and l.text.strip()]
    ltoks = [_line_tokens(l) for l in ls]

    # ---- group lines into sections ----
    groups = []
    for li, l in enumerate(ls):
        key = _norm(l.text) or f"l{li}"
        gap = ltoks[li][0]["start"] - ltoks[li - 1][-1]["end"] if li else 99
        if (not groups or len(groups[-1]["lines"]) >= groups[-1]["target"]
                or (gap > 3.0 and len(groups[-1]["lines"]) >= 2)):
            groups.append({"key": key, "lines": [], "target": 3 + (_crc(key) % 4)})
        groups[-1]["lines"].append(li)

    sections, tokens, line_of = [], [], []
    font_files = {}
    for si, g in enumerate(groups):
        r2 = random.Random(seed * 7919 + _crc(g["key"]))
        font = r2.choice(fonts)
        if font.startswith("file:"):
            fam = f"LVF{_crc(font) % 10000}"
            font_files[fam] = os.path.abspath(os.path.join(styles.FONT_DIR, font[5:]))
            font_css = f"'{fam}', sans-serif"
        else:
            font_css = font
        if mode == "pen-trail":
            sec = {
                "pal": r2.choice(video_pals), "font": font_css, "bg": r2.choice(styles.BACKGROUND_TYPES),
                "path": r2.choice(PATH_TYPES), "pattern": r2.choice(PATTERNS),
                "arrivals": r2.sample(ARRIVALS, 3), "idles": r2.sample(IDLES, 2),
                "camera": r2.choice(CAMERAS), "caps": r2.random() < .5,
            }
        else:
            cfg = MODE_CFG[mode]
            sec = {
                "pal": r2.choice(video_pals), "font": font_css, "bg": r2.choice(cfg["bgs"]),
                "path": r2.choice(cfg["paths"]), "pattern": r2.choice(PATTERNS),
                "arrivals": cfg["arr"](r2), "idles": r2.sample(IDLES, 2),
                "camera": r2.choice(CAMERAS), "caps": (r2.random() < .5) or mode in ("wall", "comic"),
            }
        sec["fx"] = _roll_fx(random.Random(seed * 104729 + _crc(g["key"]) + 7), mode)
        if manual_fx:
            _apply_fx_overrides(sec["fx"], fx_overrides)
        rp = random.Random(seed * 31 + _crc(g["key"]))
        order = list(range(5))
        rp.shuffle(order)
        toks = [t for li in g["lines"] for t in ltoks[li]]
        for li in g["lines"]:
            pass
        prev = None
        wall = _wall_layout([ltoks[li] for li in g["lines"]], W, H, sec["caps"]) if mode == "wall" else None
        wave_pos = []
        if mode == "wave":   # each line = one row along the wave
            for li in g["lines"]:
                wave_pos += [(x, y, min(s, 130)) for x, y, s in _wall_layout([ltoks[li]], W, H, sec["caps"])]
        placed = []   # (x, y, w, h) of recent words in this section, for overlap avoidance
        k = 0
        for li in g["lines"]:
            for t in ltoks[li]:
                size = _size(t, rp, W, sec["caps"], size_mul)
                n = max(len(t["text"]), 1)
                is_line = t["kind"] == "line"
                bw = W * .8 if is_line else (0.68 if sec["caps"] else 0.6) * size * n
                bh = size * 1.3
                halfw = bw / 2
                best = None
                for attempt in range(30):
                    if attempt == 0:
                        fx, fy = _pos(sec["pattern"], k, rp, prev, order, W, H)
                    else:   # pattern spot was crowded: try other spots
                        fx, fy = rp.uniform(.15, .85), rp.uniform(.17, .83)
                    px = W / 2 if halfw * 2 + 40 > W else min(max(fx * W, halfw + 20), W - halfw - 20)
                    py = min(max(fy * H, 170), H - 170)
                    if mode == "orbit":
                        px, py = W / 2, H / 2
                    if is_line or not placed or mode == "tunnel":
                        best = (px, py, fx, fy)
                        break
                    clear = min(max(abs(px - q[0]) - (bw + q[2]) / 2, abs(py - q[1]) - (bh + q[3]) / 2)
                                for q in placed[-(8 if mode == "stars" else 4):])
                    if best is None or clear > best[4] if len(best or ()) > 4 else True:
                        best = (px, py, fx, fy, clear)
                    if clear >= 40:
                        break
                px, py, fx, fy = best[0], best[1], best[2], best[3]
                if mode == "wall":
                    px, py, size = wall[k]
                if mode == "wave":
                    px, py, size = wave_pos[k]
                prev = (fx, fy)
                placed.append((px, py, bw, bh))
                d = t["end"] - t["start"]
                arrival = rp.choice(sec["arrivals"])
                held = t["kind"] == "word" and d >= .9
                tok = dict(t)
                tok.update({
                    "x": round(px, 1), "y": round(py, 1), "size": size,
                    "rot": round(rp.uniform(-6, 6), 1) if rp.random() < .5 else 0,
                    "arrival": arrival, "idle": rp.choice(sec["idles"]), "sec": si,
                    "seed": rp.randrange(1, 9999), "ang": round(rp.uniform(0, math.tau), 3),
                    "held": held, "mild": t["kind"] == "word" and .5 <= d < .9,
                    "underline": t["kind"] == "word" and (
                        (fx_overrides.get("ul") != "none") if manual_fx and "ul" in fx_overrides
                        else rp.random() < (.85 if mode == "ink" else (.5 if mode == "letter" else .2))),
                    "ring": (arrival in ("slam", "pop") and mode not in ("ink", "tunnel", "letter")) or mode == "bounce",
                    "burstT": (None if mode in ("shatter", "tunnel") and not manual_fx else
                               (round(t["end"], 3) if held else (round(t["start"] + .12, 3) if arrival == "slam" else None))),
                    "shatterT": round(t["end"], 3) if mode == "shatter" else None,
                    "fly": None,
                })
                tok["emph"] = t["kind"] == "word" and (_crc(f"{seed}-{k}-{g['key']}") % 100) < sec["fx"].get("emph", 12)
                if tok["emph"]:   # a few random words get an extra punch
                    tok["ring"] = True
                    if tok["burstT"] is None and (mode not in ("shatter", "tunnel") or manual_fx):
                        tok["burstT"] = round(t["start"] + .12, 3)
                if manual_fx and "ring" in fx_overrides:
                    tok["ring"] = fx_overrides["ring"] != "none"
                if mode == "chaos":   # every word gets its own font + a wilder tilt
                    f_ = rp.choice(fonts)
                    if f_.startswith("file:"):
                        fam_ = f"LVF{_crc(f_) % 10000}"
                        font_files[fam_] = os.path.abspath(os.path.join(styles.FONT_DIR, f_[5:]))
                        f_ = f"'{fam_}', sans-serif"
                    tok["font"] = f_
                    tok["rot"] = round(rp.uniform(-22, 22), 1)
                tokens.append(tok)
                line_of.append(li)
                k += 1
        sections.append(sec)
        sec["first"] = len(tokens) - k

    # ---- vanish times (per line) ----
    by_line = {}
    for tok, li in zip(tokens, line_of):
        by_line.setdefault(li, []).append(tok)
    order_l = sorted(by_line)
    for idx, li in enumerate(order_l):
        toks = by_line[li]
        last_end = max(t["end"] for t in toks)
        nxt = by_line[order_l[idx + 1]][0]["start"] if idx + 1 < len(order_l) else None
        v = last_end + .8 if nxt is None else (last_end + .7 if nxt - last_end > 1.2 else nxt)
        v = max(v, last_end + .2)
        for j, t in enumerate(toks):
            vv = v
            look = 5 if mode == "stars" else (99 if mode == "wave" else 3)   # keep only the last few words of a line on screen
            if j + look < len(toks):
                vv = min(v, toks[j + look]["start"] + .1)
            t["vanish"] = round(max(vv, t["end"] + .2), 3)

    if mode == "shatter":      # each word shatters right after it is sung
        for t in tokens:
            t["vanish"] = round(t["end"] + .6, 3)
    elif mode == "tunnel":     # words fly past the camera
        for t in tokens:
            t["vanish"] = round(max(t["start"] + 3.2, t["end"] + .2), 3)
    elif mode == "orbit":      # ~5 older words keep orbiting the current one
        for i, t in enumerate(tokens):
            v = tokens[i + 6]["start"] if i + 6 < len(tokens) else t["end"] + 1.5
            if i + 1 < len(tokens) and tokens[i + 1]["start"] - t["end"] > 2.5:
                v = min(v, t["end"] + 1.2)
            t["vanish"] = round(max(v, t["end"] + .2), 3)
    elif mode == "wall":       # the whole poster stays until its section ends
        by_sec = {}
        for t in tokens:
            by_sec.setdefault(t["sec"], []).append(t)
        keys = sorted(by_sec)
        for n_, si_ in enumerate(keys):
            toks_ = by_sec[si_]
            last_end = max(t["end"] for t in toks_)
            nxt = by_sec[keys[n_ + 1]][0]["start"] if n_ + 1 < len(keys) else None
            v = last_end + 1.2 if (nxt is None or nxt - last_end > 2.5) else nxt - .05
            for t in toks_:
                t["vanish"] = round(max(v, t["end"] + .2), 3)

    # ---- pen paths + fly-in between consecutive tokens ----
    paths = []
    for i in range(1, len(tokens)):
        a, b = tokens[i - 1], tokens[i]
        sec = sections[b["sec"]]
        gap = b["start"] - a["end"]
        if mode == "bounce":   # every word hops from the previous word's spot
            b["fly"] = [a["x"], a["y"]]
            continue
        if mode == "stars":   # constellation: connect every word of a line to the next
            if line_of[i] != line_of[i - 1] or math.hypot(b["x"] - a["x"], b["y"] - a["y"]) < 60:
                continue
            pr = random.Random(seed * 13 + i)
            t0 = a["end"] - .05 if gap < .45 else a["end"] + .05
            paths.append({"t0": t0, "t1": max(b["start"] + .25, t0 + .2), "p0": [a["x"], a["y"] - a["size"] * .62],
                          "p1": [b["x"], b["y"] - b["size"] * .62], "type": sec["path"], "dotted": False,
                          "seed": pr.randrange(1, 9999), "sec": b["sec"], "tv": min(a["vanish"], b["vanish"])})
            continue
        if gap < .12:
            continue
        dist = math.hypot(b["x"] - a["x"], b["y"] - a["y"])
        if sec["path"] == "fly":
            b["fly"] = [a["x"], a["y"]]
            continue
        if dist < 120:
            continue
        pr = random.Random(seed * 13 + i)
        ptype = sec["path"] if gap >= .45 else "straight"
        dotted = ptype == "dotted"
        if dotted:
            ptype = "curve"
        t0, t1 = a["end"] + .05, b["start"]
        if gap > 3.5:   # long instrumental: pen goes via a waypoint
            wp = [pr.uniform(.2, .8) * W, pr.uniform(.2, .8) * H]
            mid = (t0 + t1) / 2
            other = pr.choice([p for p in PATH_TYPES if p not in ("fly", "dotted")])
            paths.append({"t0": t0, "t1": mid, "p0": [a["x"], a["y"]], "p1": wp, "type": ptype,
                          "dotted": dotted, "seed": pr.randrange(1, 9999), "sec": b["sec"]})
            paths.append({"t0": mid, "t1": t1, "p0": wp, "p1": [b["x"], b["y"]], "type": other,
                          "dotted": False, "seed": pr.randrange(1, 9999), "sec": b["sec"]})
        elif t1 - t0 >= .15:
            paths.append({"t0": t0, "t1": t1, "p0": [a["x"], a["y"]], "p1": [b["x"], b["y"]],
                          "type": ptype, "dotted": dotted, "seed": pr.randrange(1, 9999), "sec": b["sec"]})
    if mode == "bounce" and tokens:
        tokens[0]["fly"] = [tokens[0]["x"], tokens[0]["y"] - 700]
    for i, p in enumerate(paths):
        p["id"] = i

    total = max((t["vanish"] for t in tokens), default=5.0) + .5
    # section time ranges
    for si, sec in enumerate(sections):
        sec["start"] = 0.0 if si == 0 else round(tokens[sec["first"]]["start"], 3)
    for si, sec in enumerate(sections):
        sec["end"] = sections[si + 1]["start"] if si + 1 < len(sections) else total
        del sec["first"]

    return {"mode": mode, "manualFx": manual_fx, "W": W, "H": H, "tokens": tokens, "paths": paths, "sections": sections,
            "fontFiles": font_files, "total": total}


# ───────────────────────── page (renderer) ─────────────────────────

PAGE = r"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
__FONTFACE__
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:__W__px;height:__H__px;overflow:hidden;background:#000}
#bg,#fx,#vig,#world,#flash{position:absolute;inset:0}
#fx{overflow:hidden}
#vig{background:radial-gradient(ellipse at center,transparent 55%,rgba(0,0,0,.55) 100%)}
#flash{opacity:0;mix-blend-mode:screen}
.orb{position:absolute;border-radius:50%;filter:blur(90px);opacity:.38}
.pt{position:absolute;border-radius:50%}
.tok{position:absolute;left:0;top:0;display:none;font-weight:800;line-height:1.2;text-align:center;will-change:transform}
.ch{display:inline-block}
.wd{display:inline-block;white-space:nowrap}
#ghost{position:absolute;left:0;top:0;display:none;font-weight:900;white-space:pre;color:transparent;line-height:1}
#cv{position:absolute;left:0;top:0}
#cv2{position:absolute;left:0;top:0;pointer-events:none}
</style></head>
<body>
<svg width="0" height="0" style="position:absolute"><defs>
<filter id="goo" x="-10%" y="-10%" width="120%" height="120%" color-interpolation-filters="sRGB">
<feGaussianBlur id="gb" in="SourceGraphic" stdDeviation="2" result="b"/>
<feColorMatrix in="b" mode="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 20 -8" result="g"/>
<feTurbulence id="gt" type="fractalNoise" baseFrequency="0.006 0.012" numOctaves="2" seed="4" result="n"/>
<feDisplacementMap id="gd" in="g" in2="n" scale="0" xChannelSelector="R" yChannelSelector="G"/>
</filter></defs></svg>
<div id="bg"></div><div id="fx"></div><div id="vig"></div>
<div id="world"><div id="ghost"></div><canvas id="cv"></canvas></div>
<canvas id="cv2"></canvas>
<div id="flash"></div>
<script>
const D=__PLAN__;
const W=D.W,H=D.H,T=D.tokens,PA=D.paths,SE=D.sections;
const TAU=Math.PI*2;
const MODE=D.mode||'pen-trail';
const MANUAL_FX=!!D.manualFx;
const SOFTM=['letter','dream','stars','spot'].includes(MODE);
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const eOut=p=>1-Math.pow(1-p,3);
const eio=q=>q<.5?2*q*q:1-2*(1-q)*(1-q);
const eBack=p=>{const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(p-1,3)+c1*Math.pow(p-1,2);};
const eBounce=p=>{const n=7.5625,d=2.75;if(p<1/d)return n*p*p;if(p<2/d){p-=1.5/d;return n*p*p+.75;}
  if(p<2.5/d){p-=2.25/d;return n*p*p+.9375;}p-=2.625/d;return n*p*p+.984375;};
const rnd=i=>{const x=Math.sin(i*12.9898+78.233)*43758.5453;return x-Math.floor(x);};
const hx=h=>[parseInt(h.slice(1,3),16),parseInt(h.slice(3,5),16),parseInt(h.slice(5,7),16)];
function mix(a,b,f){const A=hx(a),B=hx(b);return `rgb(${Math.round(A[0]+(B[0]-A[0])*f)},${Math.round(A[1]+(B[1]-A[1])*f)},${Math.round(A[2]+(B[2]-A[2])*f)})`;}

window.__fontPromises=Object.keys(D.fontFiles).map(n=>document.fonts.load('40px "'+n+'"'));

const bg=document.getElementById('bg'),fx=document.getElementById('fx'),world=document.getElementById('world');
const cv=document.getElementById('cv'),ctx=cv.getContext('2d'),flashEl=document.getElementById('flash');
const ghost=document.getElementById('ghost');
const gbE=document.getElementById('gb'),gdE=document.getElementById('gd'),gtE=document.getElementById('gt');
if(MODE==='liquid') world.style.filter='url(#goo)';
cv.width=W;cv.height=H;
const cv2=document.getElementById('cv2'),c2=cv2.getContext('2d'); cv2.width=W; cv2.height=H;

/* ---------- tokens ---------- */
T.forEach((k,ix)=>{
  k.i=ix; const s=SE[k.sec], el=document.createElement('div'); el.className='tok';
  el.style.fontFamily=k.font||s.font; el.style.fontSize=k.size+'px';
  if(s.caps) el.style.textTransform='uppercase';
  el.style.fontWeight=s.fx.text.weight; el.style.letterSpacing=s.fx.text.spacing+'px';
  if(s.fx.text.case==='lower') el.style.textTransform='lowercase';
  k.chars=[];
  if(k.kind==='line'){
    el.style.width=(W*.8)+'px'; el.style.whiteSpace='normal';
    k.text.split(' ').forEach((w,i,arr)=>{
      const wd=document.createElement('span'); wd.className='wd';
      [...w].forEach(c=>{const sp=document.createElement('span');sp.className='ch';sp.textContent=c;wd.appendChild(sp);k.chars.push(sp);});
      el.appendChild(wd); if(i<arr.length-1) el.appendChild(document.createTextNode(' '));
    });
  } else {
    el.style.whiteSpace='pre';
    [...k.text].forEach(c=>{const sp=document.createElement('span');sp.className='ch';sp.textContent=c;el.appendChild(sp);k.chars.push(sp);});
  }
  world.appendChild(el); k.el=el; k.w=0; k.h=0; k.shown=false; k.lettersDirty=false;
  if(MODE==='glitch'){
    k.slices=[0,1,2,3].map(i=>{const c=el.cloneNode(true); c.style.clipPath=`inset(${i*25}% 0 ${75-i*25}% 0)`; c.style.display='none'; world.appendChild(c); return c;});
  }
  if(MODE==='shatter'){
    const cxp=35+30*rnd(k.seed), cyp=35+30*rnd(k.seed+3);
    const per=[[0,0],[50,0],[100,0],[100,50],[100,100],[50,100],[0,100],[0,50]];
    k.shards=[]; k.pa=[];
    for(let i=0;i<8;i++){
      const a=per[i],b=per[(i+1)%8],c=el.cloneNode(true);
      c.style.clipPath=`polygon(${cxp}% ${cyp}%, ${a[0]}% ${a[1]}%, ${b[0]}% ${b[1]}%)`;
      c.style.display='none'; world.appendChild(c); k.shards.push(c);
      k.pa.push(Math.atan2((cyp+a[1]+b[1])/3-50,(cxp+a[0]+b[0])/3-50));
    }
  }
});
const rgba=(h,a)=>{const c=hx(h);return `rgba(${c[0]},${c[1]},${c[2]},${a})`;};
function heart(c,x,y,s){c.beginPath();c.moveTo(x,y+s);c.bezierCurveTo(x-1.4*s,y-.2*s,x-.6*s,y-1.1*s,x,y-.45*s);
  c.bezierCurveTo(x+.6*s,y-1.1*s,x+1.4*s,y-.2*s,x,y+s);c.closePath();}
function star(c,x,y,R){const r=R*.28;c.beginPath();for(let i=0;i<8;i++){const a=i*Math.PI/4-Math.PI/2,rr=i%2?r:R;c.lineTo(x+Math.cos(a)*rr,y+Math.sin(a)*rr);}c.closePath();}
const lum=h=>{const c=hx(h);return (.299*c[0]+.587*c[1]+.114*c[2])/255;};
const PFILL=(k,P)=>['#fffdf5',P.accent,'#ffe66d','#a8dadc','#f4acb7'][k.seed%5];
const CUTS=P=>[P.bg1,P.bg2,P.accent,'#111111','#ffffff'];
const chaosSticker=k=>CUTS(SE[k.sec].pal)[(k.i+2+k.seed%2)%5];
let WAMP=150;
const waveY=(x,t)=>H*.5+WAMP*Math.sin(x*.0075-t*1.5)+WAMP*.35*Math.sin(x*.0185-t*2.3);
const waveAng=(x,t)=>Math.atan(WAMP*.0075*Math.cos(x*.0075-t*1.5)+WAMP*.35*.0185*Math.cos(x*.0185-t*2.3))*57.3*.8;
function burstPath(c,x,y,rx,ry,n,seed){c.beginPath();for(let i=0;i<n*2;i++){const a=i/(n*2)*TAU,r=(i%2?.78:1)*(1+.08*(rnd(seed+i)-.5));c.lineTo(x+Math.cos(a)*rx*r,y+Math.sin(a)*ry*r);}c.closePath();}
function chaosBg(t){
  let ci=-1; for(let i=0;i<T.length;i++){ if(T[i].start<=t) ci=i; else break; }
  const P=SE[ci>=0?T[ci].sec:0].pal; let idx=ci>=0?ci:Math.floor(t*4);
  if(ci>=0&&T[ci].held&&t<=T[ci].end&&Math.floor(t*11)%2) idx++;
  return CUTS(P)[((idx%5)+5)%5];
}
function pstyle(p,pal){
  switch(MODE){
    case 'ink': return {col:pal.text,sh:0,lw:22,head:false,a:1};
    case 'neon': return {col:pal.accent,sh:34,lw:5,head:true,a:1};
    case 'letter': return {col:pal.accent,sh:0,lw:3.5,head:false,a:1};
    case 'glitch': return {col:pal.accent,sh:8,lw:3,head:true,a:1};
    case 'paper': return {col:pal.text,sh:0,lw:4,head:false,a:.85};
    case 'chaos': return {col:pal.text,sh:0,lw:9,head:false,a:1};
    case 'dream': return {col:pal.accent,sh:22,lw:12,head:true,a:.6};
    case 'stars': return {col:pal.text,sh:12,lw:2.5,head:false,a:.8};
    default: return {col:pal.accent,sh:26,lw:p.dotted?9:6,head:true,a:1};
  }
}
function drawShards(k,t){
  if(!k.sst) k.sst=tokState(k,k.shatterT-.001);
  const st=k.sst,r=clamp((t-k.shatterT)/.55),e=eOut(r);
  k.shards.forEach((c,i)=>{
    const a=k.pa[i],dist=(380+380*rnd(k.seed+i*5))*e,rot=(rnd(k.seed+i*9)*2-1)*160*e;
    c.style.display='block'; c.style.opacity=clamp(1-r*r)*clamp(st.op);
    c.style.transform=`translate(${st.x+Math.cos(a)*dist}px,${st.y+Math.sin(a)*dist+220*r*r}px) translate(-50%,-50%) rotate(${st.rot+rot}deg) scale(${st.sc})`;
    c.style.color=st.col; c.style.textShadow=st.shadow;
  });
}
function drawSlices(k,t){
  const st=tokState(k,t),hp=clamp((t-k.start)/Math.max(k.end-k.start,.1));
  k.slices.forEach((c,i)=>{
    const off=hp*46*(rnd(Math.floor(t*14)+k.seed+i*7)*2-1);
    c.style.display='block'; c.style.opacity=clamp(st.op);
    c.style.transform=`translate(${st.x+off}px,${st.y}px) translate(-50%,-50%) rotate(${st.rot}deg) scale(${st.sc})`;
    c.style.color=st.col; c.style.textShadow=st.shadow;
  });
}
function hideSlices(k){ if(k.slices) k.slices.forEach(c=>c.style.display='none'); }
function hideShards(k){ if(k.shards) k.shards.forEach(c=>c.style.display='none'); }

/* ---------- background (per section) ---------- */
let bgIdx=-1, orbs=[], pts=[];
function bgSetup(si){
  fx.innerHTML=''; orbs=[]; pts=[];
  const s=SE[si], t=s.bg, P=s.pal;
  if(t==='floating-orbs'||t==='aurora'){
    const n=t==='aurora'?3:5;
    for(let i=0;i<n;i++){
      const d=document.createElement('div'); d.className='orb'; d.style.background=(i%2===0)?P.accent:P.bg2;
      if(t==='aurora'){d.style.width='1500px';d.style.height='380px';d.style.opacity='.45';}
      else{const z=520+110*i;d.style.width=z+'px';d.style.height=z+'px';}
      fx.appendChild(d); orbs.push(d);
    }
  }
  if(t==='soft-particles'){
    for(let i=0;i<26;i++){
      const d=document.createElement('div'); d.className='pt'; const z=4+10*rnd(i+1);
      d.style.width=z+'px'; d.style.height=z+'px'; d.style.background=P.accent; d.style.boxShadow='0 0 12px '+P.accent;
      fx.appendChild(d); pts.push(d);
    }
  }
  flashEl.style.background=P.accent;
}
function bgUpdate(t,si){
  const s=SE[si], P=s.pal, ang=160+30*Math.sin(t*.25), t2=(t*20)%48;
  if(s.bg==='radial-glow'){
    const cx=50+15*Math.sin(t*.4),cy=30+10*Math.cos(t*.3),r=65+10*Math.sin(t*.8);
    bg.style.background=`radial-gradient(circle at ${cx}% ${cy}%, ${P.bg2} 0%, ${P.bg1} ${r}%)`;
  } else if(s.bg==='subtle-grid'){
    bg.style.background=`repeating-linear-gradient(0deg,rgba(255,255,255,.05) 0 1px,transparent 1px 48px),`+
      `repeating-linear-gradient(90deg,rgba(255,255,255,.05) 0 1px,transparent 1px 48px),linear-gradient(${ang}deg,${P.bg1},${P.bg2})`;
    bg.style.backgroundPosition=`0 ${t2}px, ${t2}px 0, 0 0`;
  } else bg.style.background=`linear-gradient(${ang}deg,${P.bg1},${P.bg2})`;
  orbs.forEach((d,i)=>{
    const x=50+38*Math.sin(t*(.15+.07*i)+i*2), y=50+38*Math.cos(t*(.12+.05*i)+i*1.3);
    d.style.left=x+'%'; d.style.top=y+'%';
    d.style.transform=`translate(-50%,-50%) rotate(${s.bg==='aurora'?(t*8+i*60):0}deg)`;
  });
  pts.forEach((d,i)=>{
    d.style.left=(rnd(i)*100+3*Math.sin(t+i))+'%';
    d.style.top=(100-((t*(3+6*rnd(i+50))+rnd(i+9)*110)%110))+'%';
    d.style.opacity=.15+.35*rnd(i+3);
  });
  if(MODE==='chaos') bg.style.background=chaosBg(t);
}

/* ---------- pen paths ---------- */
function resample(poly,n){
  const m=poly.length, out=[];
  for(let j=0;j<n;j++){
    const f=j/(n-1)*(m-1), i=Math.min(Math.floor(f),m-2), fr=f-i;
    out.push([poly[i][0]+(poly[i+1][0]-poly[i][0])*fr, poly[i][1]+(poly[i+1][1]-poly[i][1])*fr]);
  }
  return out;
}
function genPts(p,v){
  const n=90,[x0,y0]=p.p0,[x1,y1]=p.p1,dx=x1-x0,dy=y1-y0,L=Math.hypot(dx,dy)||1;
  const tx=dx/L,ty=dy/L,nx=-ty,ny=tx,A=clamp(L*.25,60,260),sd=p.seed;
  const lerp=q=>[x0+dx*q,y0+dy*q];
  const off=(q,a,b)=>{const c=lerp(q);return [c[0]+tx*a+nx*b,c[1]+ty*a+ny*b];};
  let out=[];
  switch(p.type){
    case 'curve': {
      const s1=(rnd(sd)>.5?1:-1)*(.6+.6*rnd(sd+1)), s2=(rnd(sd+2)>.5?1:-1)*(.6+.6*rnd(sd+3));
      const c1=[x0+tx*L*.33+nx*A*s1,y0+ty*L*.33+ny*A*s1], c2=[x0+tx*L*.66+nx*A*s2,y0+ty*L*.66+ny*A*s2];
      for(let j=0;j<n;j++){const q=j/(n-1),a=(1-q)**3,b=3*q*(1-q)**2,c=3*q*q*(1-q),d=q**3;
        out.push([a*x0+b*c1[0]+c*c2[0]+d*x1, a*y0+b*c1[1]+c*c2[1]+d*y1]);}
      break;}
    case 'zigzag': {
      const segs=5+Math.floor(rnd(sd)*3), poly=[];
      for(let i=0;i<=segs;i++){const q=i/segs, edge=(i===0||i===segs)?0:1; poly.push(off(q,0,(i%2?1:-1)*A*.6*edge));}
      out=resample(poly,n); break;}
    case 'lightning': {
      const m=12, poly=[];
      for(let i=0;i<m;i++){const q=i/(m-1), edge=(i===0||i===m-1)?0:1;
        poly.push(off(q,0,(rnd(sd+i*3+v*41)-.5)*A*1.1*edge));}
      out=resample(poly,n); break;}
    case 'wave': {
      const cyc=2+Math.floor(rnd(sd)*2);
      for(let j=0;j<n;j++){const q=j/(n-1); out.push(off(q,0,A*.7*Math.sin(q*TAU*cyc)*Math.sin(Math.PI*q)));}
      break;}
    case 'spiral': {
      for(let j=0;j<n;j++){const q=j/(n-1),th=q*TAU*2.5,e=A*.6*Math.sin(Math.PI*q);
        out.push(off(q,Math.sin(th)*e,Math.cos(th)*e));}
      break;}
    case 'loop': {
      const loops=1+Math.floor(rnd(sd)*2), R=Math.max(60,L*.2), sg=rnd(sd+5)>.5?1:-1;
      for(let j=0;j<n;j++){const q=j/(n-1),th=q*TAU*loops; out.push(off(q,R*Math.sin(th),sg*R*(1-Math.cos(th))));}
      break;}
    case 'circuit': {const mx=(x0+x1)/2; out=resample([[x0,y0],[mx,y0],[mx,y1],[x1,y1]],n); break;}
    default: for(let j=0;j<n;j++) out.push(lerp(j/(n-1)));
  }
  return out.map(a=>[clamp(a[0],20,W-20),clamp(a[1],20,H-20)]);
}
const ptCache={};
function getPts(p,t){
  const v=p.type==='lightning'?Math.floor(t*18)%3:0, key=p.id+'_'+v;
  return ptCache[key]||(ptCache[key]=genPts(p,v));
}

/* ---------- word state ---------- */
const ARR_D={hop:.45,fade:.5,rise:.55,blurin:.7,flicker:.5,slam:.28,pop:.35,slide:.35,spin:.45,letters:.8,glitch:.4,zoom:.4,drop:.6,wipe:.35};
let CI=-1;
const HOLDS=T.filter(k=>k.held);
function ophase(t){let x=0;for(const h of HOLDS){x+=2.5*clamp(t-h.start,0,Math.max(h.end-h.start,.1));}return t*.6+x;}
function orbitState(k,t,rank){
  const P=SE[k.sec].pal,nx=T[k.i+1],f=eOut(clamp((t-nx.start)/.5));
  const th=k.seed+ophase(t)*(1+.18*rank)*(rank%2?1:-1), rx=200+75*rank, ry=rx*.55;
  const tsc=Math.max(.2,.62-.07*rank), vf=clamp((k.vanish-t)/.3);
  return {x:W/2+Math.cos(th)*rx*f,y:H/2+Math.sin(th)*ry*f,sc:1+(tsc-1)*f,rot:0,op:clamp(1-.13*rank)*vf,blur:0,skew:0,clip:0,
    col:mix(P.accent,P.text,f),shadow:`0 0 10px ${P.accent}, 0 4px 20px rgba(0,0,0,.5)`};
}
function tunnelState(k,t){
  const P=SE[k.sec].pal,u=t-k.start,d=Math.max(k.end-k.start,.1);
  const sc=.28*Math.exp(u*1.1);
  const st={x:W/2+(k.x-W/2)*sc*.55,y:H/2+(k.y-H/2)*sc*.55,sc:sc,rot:k.rot*.6,op:clamp(u/.15)*clamp((6-sc)/3),
    blur:sc>1.6?(sc-1.6)*3:0,skew:0,clip:0,col:P.accent,shadow:''};
  let glow=24;
  if(k.held&&t<=k.end){const hp=clamp(u/d); st.sc*=1+.3*eio(hp); const amp=2+8*hp*hp;
    st.x+=amp*Math.sin(u*83); st.y+=amp*.7*Math.sin(u*97); glow+=24*hp;}
  if(t>k.end){st.col=mix(P.accent,P.text,clamp((t-k.end)/.3));}
  st.shadow=`0 0 ${glow}px ${P.accent}, 0 4px 20px rgba(0,0,0,.5)`;
  return st;
}
function tokState(k,t){
  if(MODE==='tunnel') return tunnelState(k,t);
  if(MODE==='orbit'&&CI-k.i>=1) return orbitState(k,t,CI-k.i);
  const s=SE[k.sec],P=s.pal,u=t-k.start,d=Math.max(k.end-k.start,.1);
  const st={x:k.x,y:k.y,sc:1,rot:k.rot,op:1,blur:0,skew:0,clip:0,col:P.accent,shadow:''};
  const ad=(ARR_D[k.arrival]||.35)*s.fx.tempo,p=clamp(u/ad),e=eOut(p);
  switch(k.arrival){
    case 'slam': st.sc=1+(MODE==='shatter'?2.4:1.4)*(1-e); st.op=clamp(p*8); st.y+=Math.sin(u*70)*(1-p)*14; break;
    case 'pop': st.sc=eBack(p); st.op=clamp(p*4); break;
    case 'slide': st.x+=Math.cos(k.ang)*420*(1-e); st.y+=Math.sin(k.ang)*420*(1-e); st.op=clamp(p*3); break;
    case 'spin': st.rot+=(1-e)*-220; st.sc=.2+.8*e; st.op=clamp(p*4); break;
    case 'glitch': {const o=(1-p)*16*Math.sin(u*90); st.shadow=`${o}px 0 #ff2d55, ${-o}px 0 #00e5ff`;
      st.x+=(1-p)*Math.sin(u*130)*22; st.skew=(1-p)*Math.sin(u*70)*18; st.op=(Math.floor(u*28)%2&&p<.8)?.5:1; break;}
    case 'zoom': st.sc=1+3*(1-e); st.blur=(1-e)*22; st.op=clamp(p*3); break;
    case 'drop': st.y-=(1-eBounce(p))*520; st.op=clamp(p*6); break;
    case 'wipe': st.clip=1-p; break;
    case 'hop': {const f=k.fly||[k.x,k.y-600],pp=clamp(u/.45),a=Math.sin(Math.PI*pp);
      st.x=f[0]+(k.x-f[0])*eio(pp); st.y=f[1]+(k.y-f[1])*pp-240*a; st.scx=1-.15*a; st.scy=1+.25*a; st.op=clamp(u/.1);
      if(u>.45){const v=u-.45,w=.22*Math.exp(-v*6)*Math.sin(v*28); st.scx=1+w; st.scy=1-w;} break;}
    case 'fade': st.op=e; break;
    case 'rise': st.y+=(1-e)*50; st.op=e; break;
    case 'blurin': st.blur=(1-e)*18; st.y+=(1-e)*30; st.op=e; break;
    case 'flicker': st.op=u<.5?(rnd(Math.floor(u*28)+k.seed)>.4?1:.12):1; break;
  }
  if(k.fly&&k.arrival!=='hop'){const fp=clamp(u/.4),f=1-eOut(fp); st.x+=(k.fly[0]-k.x)*f; st.y+=(k.fly[1]-k.y)*f; st.op=Math.max(st.op,clamp(fp*4));}
  const sung=clamp(u,0,d); let glow=26;
  switch(k.idle){
    case 'breathe': st.sc*=1+.04*Math.sin(sung*5); break;
    case 'wobble': st.rot+=3*Math.sin(sung*6); break;
    case 'drift': st.x+=Math.cos(k.ang)*Math.min(u,2.5)*30; st.y+=Math.sin(k.ang)*Math.min(u,2.5)*30; break;
    case 'orbit': st.x+=14*(Math.cos(sung*4)-1); st.y+=14*Math.sin(sung*4); break;
    case 'pulse': glow+=14*Math.abs(Math.sin(sung*7)); break;
  }
  if(k.kind==='word'&&k.held){
    const hp=clamp(u/d);
    if(t<=k.end){
      st.sc*=1+.45*eio(hp); const amp=3+15*hp*hp;
      st.x+=amp*(Math.sin(u*83)+.6*Math.sin(u*37+1)); st.y+=amp*.7*Math.sin(u*97+2); st.rot+=amp*.25*Math.sin(u*61);
      glow+=30*hp;
    } else st.sc*=1+.45*(1-eOut(clamp((t-k.end)/.25)));
  } else if(k.mild){
    const hp=clamp(u/d);
    if(t<=k.end){st.sc*=1+.15*eio(hp); st.rot+=2*Math.sin(u*40)*hp;}
    else st.sc*=1+.15*(1-eOut(clamp((t-k.end)/.2)));
  }
  if(MODE==='bounce'&&k.held&&t<=k.end){const hp=clamp(u/d); st.scx=(st.scx||1)*(1+.12*Math.sin(u*15)*hp); st.scy=(st.scy||1)*(1-.12*Math.sin(u*15)*hp);}
  if(t>k.end){const sf=clamp((t-k.end)/.3); st.col=mix(P.accent,P.text,sf); st.op*=1-.5*sf; glow*=(1-sf);}
  const vf=clamp((k.vanish-t)/.3),xo=1-vf; st.op*=vf;
  switch(s.fx.exit){
    case 'slide-up': st.y-=xo*90; break; case 'slide-down': st.y+=xo*90; break;
    case 'slide-left': st.x-=xo*110; break; case 'slide-right': st.x+=xo*110; break;
    case 'zoom-out': st.sc*=1+xo*.5; break; case 'blur': st.blur+=xo*14; break;
    case 'spin': st.rot+=xo*35; st.sc*=1-.3*xo; break;
    default: st.sc*=.9+.1*vf;
  }
  st.skew+=s.fx.text.skew; if(k.emph) st.sc*=1.22;
  if(MODE==='wave'){ st.y+=waveY(k.x,t)-H*.5; st.rot+=waveAng(k.x,t); if(k.held&&t<=k.end) st.scx=(st.scx||1)*(1+.5*clamp(u/d)); }
  if(MODE==='ink'){
    const hp=k.held?clamp(u/d):0;
    st.col=P.text; st.shadow=(k.held&&t<=k.end)?`0 0 ${4+16*hp}px ${P.text}`:'';
    if(t>k.end) st.op=Math.max(st.op,0)*1.3;
  } else if(MODE==='comic'){
    st.col=(k.seed%2===0)?'#ffffff':P.text; st.shadow=(k.seed%2===0)?'2px 2px 0 #000, -2px -2px 0 #000, 2px -2px 0 #000, -2px 2px 0 #000':'';
  } else if(MODE==='paper'){
    st.col=PFILL(k,P)===P.accent?'#ffffff':'#1f1a17'; st.shadow='';
  } else if(MODE==='wave'){
    st.col=P.text; st.shadow=`0 0 ${glow*.6}px ${P.accent}, 0 4px 20px rgba(0,0,0,.4)`;
  } else if(MODE==='liquid'){
    st.col=P.text; st.shadow='';
  } else if(MODE==='chaos'){
    st.col=lum(chaosSticker(k))>.55?'#111111':'#ffffff'; st.shadow='';
  } else if(MODE==='glitch'){
    const o=3+10*Math.exp(-u*8)+(rnd(Math.floor(t*12)+k.seed)>.9?12:0);
    st.col=P.text; st.shadow=`${o}px 0 #ff2d55, ${-o}px 0 #00e5ff, 0 0 ${glow*.5}px ${P.accent}`;
  } else if(MODE==='letter'){
    st.col=(k.held&&t<=k.end)?mix(P.text,P.accent,clamp(u/d)):P.text; st.shadow='';
  } else if(MODE==='spot'){
    st.col=mix(P.text,'#ffffff',.4); st.shadow=`0 0 ${glow}px ${P.accent}, 0 0 ${glow*2}px ${P.accent}`;
  } else if(MODE==='dream'){
    st.col=P.text; st.shadow=`0 0 ${glow*.7}px ${P.accent}, 0 0 ${glow*1.4}px ${P.accent}`;
  } else if(MODE==='stars'){
    st.col=P.text; st.shadow=`0 0 ${glow*.6}px ${P.accent}, 0 0 ${glow*1.5}px ${P.accent}`;
  } else if(MODE==='neon'){
    const tone=(k.seed%2)?P.text:P.accent, gl=glow+8;
    st.col=mix(tone,'#ffffff',.7);
    st.shadow=`0 0 4px #fff, 0 0 ${gl*.5}px ${tone}, 0 0 ${gl}px ${tone}, 0 0 ${gl*2.2}px ${tone}`;
    if(k.held&&t<=k.end&&u>0) st.op*=(rnd(Math.floor(u*40)+k.seed)>.12?1:.55);
    if(t>k.end) st.op=Math.max(st.op,.35*vf);
  } else {
    const tsh=s.fx.text.shadow;
    const base=tsh==='hard'?'5px 5px 0 rgba(0,0,0,.65)':(tsh==='long'?[...Array(12)].map((_,i)=>`${i+1}px ${i+1}px 0 rgba(0,0,0,.35)`).join(', '):(tsh==='none'?'0 0 0 transparent':'0 4px 20px rgba(0,0,0,.5)'));
    st.shadow=(st.shadow?st.shadow+', ':'')+(glow>1?`0 0 ${glow}px ${P.accent}, 0 0 ${glow*2}px ${P.accent}, `:'')+base;
  }
  if(MANUAL_FX&&s.fx.text.shadow!=='default'){
    const tsh=s.fx.text.shadow;
    st.shadow=tsh==='hard'?'5px 5px 0 rgba(0,0,0,.65)':(tsh==='long'?[...Array(12)].map((_,i)=>`${i+1}px ${i+1}px 0 rgba(0,0,0,.35)`).join(', '):'0 0 0 transparent');
  }
  return st;
}
function applyTok(k,st,t){
  const el=k.el; el.style.display='block'; k.shown=true;
  el.style.opacity=clamp(st.op);
  el.style.transform=`translate(${st.x}px,${st.y}px) translate(-50%,-50%) rotate(${st.rot}deg) scale(${Math.max(st.sc*(st.scx||1),.001)},${Math.max(st.sc*(st.scy||1),.001)}) skewX(${st.skew}deg)`;
  el.style.color=st.col; el.style.textShadow=st.shadow;
  { const sx=SE[k.sec].fx.text.stroke; el.style.webkitTextStroke=sx?(sx+'px '+SE[k.sec].pal.bg1):'0'; el.style.paintOrder='stroke fill'; }
  el.style.filter=st.blur>.1?`blur(${st.blur}px)`:'none';
  el.style.clipPath=st.clip>.001?`inset(0 ${st.clip*100}% 0 0)`:'none';
  if(!k.w){k.w=el.offsetWidth; k.h=el.offsetHeight;}
  const u=t-k.start;
  if(k.arrival==='letters'&&u<.8+k.chars.length*.04+.4){
    k.lettersDirty=true;
    k.chars.forEach((c,i)=>{
      const lp=clamp((u-i*.04)/.35),le=eOut(lp);
      c.style.transform=`translate(${(rnd(k.seed+i)*2-1)*500*(1-le)}px,${(rnd(k.seed+i+50)*2-1)*500*(1-le)}px) rotate(${(rnd(k.seed+i+90)*2-1)*270*(1-le)}deg)`;
      c.style.opacity=lp;
    });
  } else if(k.lettersDirty){k.chars.forEach(c=>{c.style.transform='none';c.style.opacity=1;}); k.lettersDirty=false;}
}

/* ---------- canvas fx: pen paths, rings, bursts, underlines ---------- */
function drawIntro(t,P){
  const I=T[0].start,q=clamp(t/I),rem=I-t,k0=T[0];
  ctx.save(); ctx.lineCap='round'; ctx.lineJoin='round';
  switch(MODE){
    case 'pen-trail': {
      const wander=x=>[W/2+W*.34*Math.sin(x*.9+1)+W*.1*Math.sin(x*2.3),H/2+H*.3*Math.sin(x*.65)+H*.06*Math.sin(x*3.1)];
      const lead=Math.min(1.4,I*.5),tl=I-lead,b=wander(tl);
      const pos=x=>{if(x<=tl) return wander(x); const f=eio(clamp((x-tl)/lead)); return [b[0]+(k0.x-b[0])*f,b[1]+(k0.y-b[1])*f];};
      const n=60,s0=Math.max(0,t-1.8);
      ctx.strokeStyle=P.accent; ctx.shadowColor=P.accent; ctx.shadowBlur=24; ctx.lineWidth=6;
      for(let i=0;i<n;i++){const p0=pos(s0+(t-s0)*i/n),p1=pos(s0+(t-s0)*(i+1)/n);
        ctx.globalAlpha=i/n; ctx.beginPath(); ctx.moveTo(p0[0],p0[1]); ctx.lineTo(p1[0],p1[1]); ctx.stroke();}
      const h=pos(t); ctx.globalAlpha=1; ctx.fillStyle='#fff'; ctx.beginPath(); ctx.arc(h[0],h[1],10,0,TAU); ctx.fill();
      break;}
    case 'shatter': {
      const beat=1.1,ph=(t%beat)/beat;
      ctx.strokeStyle=P.text; ctx.lineWidth=8*(1-ph)+1; ctx.globalAlpha=.7*(1-ph);
      ctx.beginPath(); ctx.arc(W/2,H/2,60+ph*Math.hypot(W,H)*.45,0,TAU); ctx.stroke();
      ctx.globalAlpha=.8; ctx.strokeStyle='#fff'; ctx.lineWidth=3;
      const grow=eOut(clamp(t/(I*.9)));
      for(let i=0;i<9;i++){const an=rnd(i*5+3)*TAU,len=Math.hypot(W,H)*.5*grow*(.5+.5*rnd(i+40));
        ctx.beginPath(); ctx.moveTo(W/2,H/2);
        for(let s=1;s<=7;s++){const f=s/7,j=(rnd(i*7+s)-.5)*80*f;
          ctx.lineTo(W/2+Math.cos(an)*len*f-Math.sin(an)*j,H/2+Math.sin(an)*len*f+Math.cos(an)*j);}
        ctx.stroke();}
      break;}
    case 'tunnel': {
      const R=Math.hypot(W,H)*.6; ctx.strokeStyle=P.accent; ctx.shadowColor=P.accent; ctx.shadowBlur=16;
      for(let i=0;i<7;i++){const r0=((t*(.35+.5*q)+i/7)%1); ctx.globalAlpha=.6*(1-r0)*clamp(r0*6); ctx.lineWidth=2+10*r0;
        ctx.beginPath(); ctx.arc(W/2,H/2,R*r0*r0,0,TAU); ctx.stroke();}
      break;}
    case 'ink': {
      const n=Math.min(6,Math.max(2,Math.floor(I/1.6))),per=I/(n+1);
      for(let i=0;i<n;i++){
        const t0=i*per*.9,d=Math.min(1.6,per*1.4),p=clamp((t-t0)/d); if(p<=0) continue;
        const y0=H*(.18+.64*rnd(i*3+1)),y1=H*(.18+.64*rnd(i*3+2)),cy=H*(.1+.8*rnd(i*3+3)),x0=-80,x1=W+80;
        ctx.strokeStyle=(i%3===0)?P.accent:P.text; ctx.globalAlpha=.85*clamp(rem/.6); ctx.lineWidth=40+40*rnd(i+9);
        ctx.beginPath(); ctx.moveTo(x0,y0);
        const steps=Math.floor(60*p);
        for(let s=1;s<=steps;s++){const f=s/60; ctx.lineTo(x0+(x1-x0)*f,(1-f)*(1-f)*y0+2*f*(1-f)*cy+f*f*y1);}
        ctx.stroke();}
      break;}
    case 'neon': {
      const m=70,prog=clamp(t/Math.max(I*.6,1.5)),perim=2*((W-2*m)+(H-2*m));
      const flick=(t<I*.6)?(rnd(Math.floor(t*20))>.25?1:.3):1;
      ctx.strokeStyle=P.accent; ctx.shadowColor=P.accent; ctx.shadowBlur=30; ctx.lineWidth=6; ctx.globalAlpha=flick*clamp(rem/.5);
      const pts=[[m,m],[W-m,m],[W-m,H-m],[m,H-m],[m,m]]; let left=prog*perim;
      ctx.beginPath(); ctx.moveTo(pts[0][0],pts[0][1]);
      for(let i=0;i<4&&left>0;i++){const a=pts[i],b=pts[i+1],L2=Math.hypot(b[0]-a[0],b[1]-a[1]),f=Math.min(1,left/L2);
        ctx.lineTo(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f); left-=L2;}
      ctx.stroke(); ctx.shadowBlur=0; ctx.strokeStyle='#fff'; ctx.lineWidth=2; ctx.stroke();
      break;}
    case 'letter': {
      const d=Math.max(I*.8,2),p=clamp(t/d),n=70,steps=Math.floor(n*p);
      ctx.strokeStyle=P.accent; ctx.lineWidth=4; ctx.globalAlpha=clamp(rem/.5); ctx.beginPath();
      for(let s=0;s<=steps;s++){const f=s/n,x=W*.12+W*.76*f,y=H*.5+H*.12*Math.sin(f*TAU*2.2)+H*.05*Math.sin(f*TAU*6)*(1-f);
        if(s===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);}
      ctx.stroke(); ctx.fillStyle=P.accent;
      for(let i=0;i<6;i++){const ti=(i+1)/7*d; if(t>ti){const ap=clamp((t-ti)/.4);
        heart(ctx,W*(.15+.7*rnd(i+5)),H*(.25+.5*rnd(i+15)),16*eBack(ap)); ctx.fill();}}
      break;}
    case 'dream': {
      const s=Math.min(W,H)*.22*(1+.06*Math.sin(t*3.2))*eOut(clamp(t/1.2));
      ctx.fillStyle=P.accent; ctx.shadowColor=P.accent; ctx.shadowBlur=60; ctx.globalAlpha=.35*clamp(rem/.5);
      heart(ctx,W/2,H/2,s); ctx.fill();
      ctx.strokeStyle=P.text; ctx.lineWidth=4; ctx.globalAlpha=.5*clamp(rem/.5); heart(ctx,W/2,H/2,s); ctx.stroke();
      break;}
    case 'stars': {
      const np=7,pts=[...Array(np)].map((_,i)=>[W*(.2+.6*rnd(i*4+1)),H*(.25+.5*rnd(i*4+2))]);
      const tot=Math.max(I*.8,2),pr=clamp(t/tot)*(np-1),fi=Math.floor(pr);
      ctx.strokeStyle=P.text; ctx.lineWidth=2.5; ctx.shadowColor=P.accent; ctx.shadowBlur=12; ctx.globalAlpha=.8*clamp(rem/.5);
      ctx.beginPath(); ctx.moveTo(pts[0][0],pts[0][1]);
      for(let i=1;i<=fi&&i<np;i++) ctx.lineTo(pts[i][0],pts[i][1]);
      if(fi<np-1){const f=pr-fi; ctx.lineTo(pts[fi][0]+(pts[fi+1][0]-pts[fi][0])*f,pts[fi][1]+(pts[fi+1][1]-pts[fi][1])*f);}
      ctx.stroke(); ctx.fillStyle=P.text;
      for(let i=0;i<=Math.min(fi,np-1);i++){star(ctx,pts[i][0],pts[i][1],12+4*Math.sin(t*4+i)); ctx.fill();}
      const per=1.7,si=Math.floor(t/per),sp=(t%per)/per;
      if(sp<.45){const r=sp/.45,x0=W*(.1+.8*rnd(si*3+1)),y0=H*.05+H*.3*rnd(si*3+2),tr=Math.max(0,r-.25);
        ctx.globalAlpha=1-r; ctx.strokeStyle='#fff'; ctx.lineWidth=4; ctx.beginPath();
        ctx.moveTo(x0-420*tr,y0+260*tr); ctx.lineTo(x0-420*r,y0+260*r); ctx.stroke();}
      break;}
    case 'glitch': {
      if(t<1.4){const cols=['#c0c0c0','#c0c000','#00c0c0','#00c000','#c000c0','#c00000','#0000c0'];
        ctx.globalAlpha=(rnd(Math.floor(t*25))>.3?.9:.2)*(1-t/1.4); cols.forEach((c,i)=>{ctx.fillStyle=c;ctx.fillRect(i*W/7,0,W/7+1,H);});}
      ctx.globalAlpha=1; ctx.fillStyle='#fff'; ctx.shadowColor=P.accent; ctx.shadowBlur=8; ctx.font='bold 54px monospace'; ctx.textAlign='left';
      ctx.fillText('PLAY \u25B6',70,120);
      const s=Math.floor(t),tc='00:'+String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0');
      ctx.textAlign='right'; ctx.fillText(tc,W-70,120);
      if(Math.floor(t*2)%2===0){ctx.fillStyle='#ff2d55'; ctx.beginPath(); ctx.arc(80,H-110,14,0,TAU); ctx.fill();
        ctx.fillStyle='#fff'; ctx.textAlign='left'; ctx.fillText('REC',110,H-92);}
      break;}
    case 'bounce': {
      const N=Math.max(2,Math.round(I/.6)),per=I/N,n=Math.min(N-1,Math.floor(t/per)),f=clamp((t-n*per)/per);
      const pt=i=>[W*(.2+.6*rnd(i*3+1)),H*(.45+.35*rnd(i*3+2))], pos=i=>i>=N?[k0.x,k0.y]:pt(i);
      const a=pos(n),b=pos(n+1),gx=a[0]+(b[0]-a[0])*f,gy=a[1]+(b[1]-a[1])*f,y=gy-260*Math.sin(Math.PI*f);
      const sq=Math.pow(Math.abs(Math.cos(Math.PI*f)),6),sx=1+.25*sq,sy=1-.25*sq;
      ctx.globalAlpha=.25; ctx.fillStyle='#000'; ctx.beginPath(); ctx.ellipse(gx,gy+60,40*(1-.4*Math.sin(Math.PI*f)),10,0,0,TAU); ctx.fill();
      ctx.globalAlpha=clamp(rem/.2); ctx.fillStyle=P.accent; ctx.shadowColor=P.accent; ctx.shadowBlur=20;
      ctx.save(); ctx.translate(gx,y+(1-sy)*38); ctx.scale(sx,sy); ctx.beginPath(); ctx.arc(0,0,38,0,TAU); ctx.fill(); ctx.restore();
      break;}
    case 'orbit': {
      ctx.strokeStyle=P.accent; ctx.shadowColor=P.accent; ctx.shadowBlur=14; ctx.lineWidth=2;
      for(let r=1;r<=5;r++){const rx=200+75*r; ctx.globalAlpha=.2*clamp(t/(.3*r+.5)); ctx.beginPath(); ctx.ellipse(W/2,H/2,rx,rx*.55,0,0,TAU); ctx.stroke();}
      const ph=.6*t+.3*I*q*q*q; ctx.fillStyle=P.text;
      for(let r=1;r<=5;r++){const rx=200+75*r,th=r*1.7+ph*(1+.18*r)*(r%2?1:-1);
        ctx.globalAlpha=clamp(t/.8)*clamp(rem/.4); ctx.beginPath(); ctx.arc(W/2+Math.cos(th)*rx,H/2+Math.sin(th)*rx*.55,12-r,0,TAU); ctx.fill();}
      ctx.globalAlpha=.5*clamp(rem/.4); ctx.fillStyle=P.accent; ctx.beginPath(); ctx.arc(W/2,H/2,22+10*Math.sin(t*4)+30*q,0,TAU); ctx.fill();
      break;}
    case 'comic': {
      const beat=.9,ph=(t%beat)/beat,s=1+.15*Math.pow(1-ph,2);
      burstPath(ctx,W/2,H/2,320*s,250*s,16,7); ctx.fillStyle=P.accent; ctx.strokeStyle='#111'; ctx.lineWidth=12; ctx.lineJoin='round';
      ctx.globalAlpha=clamp(rem/.3); ctx.fill(); ctx.stroke();
      ctx.fillStyle='#111'; ctx.font='900 230px Impact, sans-serif'; ctx.textAlign='center'; ctx.textBaseline='middle'; ctx.fillText('\u266a',W/2,H/2+10);
      break;}
    case 'wave': {
      const x=((t*140)%(W+200))-100,y=waveY(x,t)-30;
      ctx.fillStyle=P.accent; ctx.shadowColor=P.accent; ctx.shadowBlur=30; ctx.globalAlpha=clamp(rem/.3);
      ctx.beginPath(); ctx.arc(x,y,22,0,TAU); ctx.fill();
      break;}
    case 'paper': {
      ctx.strokeStyle=P.accent; ctx.globalAlpha=.4*clamp(rem/.4); ctx.lineWidth=2;
      const n=Math.floor(H/70);
      for(let i=0;i<n;i++){const p=clamp((t-i*.12)/.6); if(p<=0) continue; const y=100+i*70;
        ctx.beginPath(); ctx.moveTo(60,y); ctx.lineTo(60+(W-120)*eOut(p),y); ctx.stroke();}
      ctx.strokeStyle='#d62828'; ctx.globalAlpha=.5*clamp(rem/.4); ctx.beginPath(); ctx.moveTo(150,0); ctx.lineTo(150,H*eOut(clamp(t/1.2))); ctx.stroke();
      break;}
    case 'wall': {
      const rows={}; T.filter(k=>k.sec===0).forEach(k=>{ if(!(k.y in rows)) rows[k.y]=k.size; });
      ctx.strokeStyle=P.text; ctx.globalAlpha=.35*clamp(rem/.4); ctx.lineWidth=2;
      Object.keys(rows).forEach((ys,i)=>{const y=+ys,h=rows[ys]*.55,p=clamp((t-i*.3)/.8); if(p<=0) return;
        ctx.beginPath(); ctx.moveTo(W*.06,y-h); ctx.lineTo(W*.06+W*.88*eOut(p),y-h); ctx.moveTo(W*.06,y+h); ctx.lineTo(W*.06+W*.88*eOut(p),y+h); ctx.stroke();});
      const L2=50; [[40,40],[W-40,40],[40,H-40],[W-40,H-40]].forEach(c=>{const x=c[0],y=c[1];
        ctx.beginPath(); ctx.moveTo(x-(x<W/2?0:L2),y); ctx.lineTo(x+(x<W/2?L2:0),y); ctx.moveTo(x,y-(y<H/2?0:L2)); ctx.lineTo(x,y+(y<H/2?L2:0)); ctx.stroke();});
      break;}
  }
  ctx.restore();
}
function drawDecor(t){
  const s=SE[Math.max(bgIdx,0)],d=s.fx.decor,P=s.pal;
  if(d.shape==='none'||(!MANUAL_FX&&['ink','paper','comic','tunnel','wall'].includes(MODE))) return;
  ctx.save(); ctx.lineWidth=2;
  for(let i=0;i<d.n;i++){
    const sz=(6+16*rnd(i+7))*d.size,sp=20+40*rnd(i+3); let x=rnd(i)*W,y=rnd(i+100)*H,a=d.alpha;
    switch(d.motion){
      case 'rise': y=((y-t*sp)%(H+120)+(H+120))%(H+120)-60; break;
      case 'fall': y=((y+t*sp)%(H+120))-60; break;
      case 'drift': x+=50*Math.sin(t*.5+i); y+=40*Math.cos(t*.4+i); break;
      case 'twinkle': a*=.5+.5*Math.sin(t*3+i*1.7); break;
      case 'orbit': {const an=t*.2*(.4+rnd(i+5))+rnd(i+9)*TAU,r=200+500*rnd(i+11); x=W/2+Math.cos(an)*r; y=H/2+Math.sin(an)*r*.7; break;}
    }
    ctx.globalAlpha=a; ctx.fillStyle=(i%2)?P.accent:P.text; ctx.strokeStyle=ctx.fillStyle;
    switch(d.shape){
      case 'sparkle': star(ctx,x,y,sz*1.3); ctx.fill(); break;
      case 'bubble': ctx.beginPath(); ctx.arc(x,y,sz,0,TAU); ctx.stroke(); break;
      case 'ring': ctx.beginPath(); ctx.arc(x,y,sz*1.2,0,TAU); ctx.stroke(); break;
      case 'dot': ctx.beginPath(); ctx.arc(x,y,sz*.35,0,TAU); ctx.fill(); break;
      case 'square': ctx.save(); ctx.translate(x,y); ctx.rotate(t*.4+i); ctx.fillRect(-sz*.5,-sz*.5,sz,sz); ctx.restore(); break;
      case 'triangle': ctx.save(); ctx.translate(x,y); ctx.rotate(t*.3+i); ctx.beginPath(); ctx.moveTo(0,-sz); ctx.lineTo(sz*.9,sz*.7); ctx.lineTo(-sz*.9,sz*.7); ctx.closePath(); ctx.fill(); ctx.restore(); break;
      case 'plus': ctx.beginPath(); ctx.moveTo(x-sz,y); ctx.lineTo(x+sz,y); ctx.moveTo(x,y-sz); ctx.lineTo(x,y+sz); ctx.stroke(); break;
      case 'line': ctx.beginPath(); ctx.moveTo(x-sz,y+sz); ctx.lineTo(x+sz,y-sz); ctx.stroke(); break;
    }
  }
  ctx.restore();
}
function drawTop(t){
  c2.clearRect(0,0,W,H);
  let si=0; for(let i=0;i<SE.length;i++) if(SE[i].start<=t) si=i;
  const s=SE[si],P=s.pal,f=s.fx,ts=t-s.start;
  c2.save();
  switch(f.overlay){
    case 'grain': {const fr=Math.floor(t*24); c2.fillStyle='#fff';
      for(let i=0;i<280;i++){c2.globalAlpha=.04+.1*rnd(i*3+fr); c2.fillRect(rnd(i*7+fr*13)*W,rnd(i*11+fr*7)*H,2,2);} break;}
    case 'scan': c2.fillStyle='#000'; c2.globalAlpha=.07; for(let y=0;y<H;y+=4) c2.fillRect(0,y,W,1.5); break;
    case 'stripes': c2.fillStyle=P.accent; c2.globalAlpha=.06; c2.translate(W/2,H/2); c2.rotate(-.35);
      for(let x=-W*1.2;x<W*1.2;x+=90) c2.fillRect(x+((t*30)%90),-H,36,H*2); break;
    case 'light': {c2.globalCompositeOperation='screen';
      for(let i=0;i<2;i++){const lx=W*(.5+.5*Math.sin(t*.25+i*3)),ly=H*(.4+.35*Math.cos(t*.2+i*2)),g=c2.createRadialGradient(lx,ly,0,lx,ly,W*.7);
        g.addColorStop(0,rgba(P.accent,.28)); g.addColorStop(1,rgba(P.accent,0)); c2.fillStyle=g; c2.fillRect(0,0,W,H);} break;}
  }
  c2.restore();
}
function drawHead(kind,x,y,pv,pal){
  ctx.fillStyle='#fff'; ctx.strokeStyle='#fff'; ctx.shadowBlur=30; ctx.lineWidth=3;
  const ang=Math.atan2(y-pv[1],x-pv[0]);
  if(kind==='star'){star(ctx,x,y,16); ctx.fill();}
  else if(kind==='heart'){heart(ctx,x,y,11); ctx.fill();}
  else if(kind==='ring'){ctx.beginPath(); ctx.arc(x,y,13,0,TAU); ctx.stroke();}
  else if(kind==='arrow'){ctx.beginPath(); ctx.moveTo(x+Math.cos(ang)*16,y+Math.sin(ang)*16); ctx.lineTo(x+Math.cos(ang+2.5)*14,y+Math.sin(ang+2.5)*14); ctx.lineTo(x+Math.cos(ang-2.5)*14,y+Math.sin(ang-2.5)*14); ctx.closePath(); ctx.fill();}
  else{ctx.beginPath(); ctx.arc(x,y,10,0,TAU); ctx.fill();}
}
function burstShape(sh,x,y,s,i,ub,pal,a){
  switch(sh){
    case 'heart': heart(ctx,x,y,s*1.8); ctx.fill(); break;
    case 'star': star(ctx,x,y,s*2.4); ctx.fill(); break;
    case 'rect': ctx.save(); ctx.fillStyle=(i%2)?pal.text:pal.accent; ctx.translate(x,y); ctx.rotate(i+ub*8); ctx.fillRect(-s*1.2,-s*.6,s*2.4,s*1.2); ctx.restore(); break;
    case 'confetti': ctx.save(); ctx.fillStyle=(i%3===0)?pal.text:pal.accent; ctx.translate(x,y); ctx.rotate(i*2.4+ub*10); ctx.fillRect(-s*.55,-s*1.8,s*1.1,s*3.6); ctx.restore(); break;
    case 'spark': ctx.save(); ctx.strokeStyle=(i%2)?pal.text:pal.accent; ctx.lineWidth=3; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(x-Math.cos(a)*s*4,y-Math.sin(a)*s*4); ctx.stroke(); ctx.restore(); break;
    case 'ring': case 'bubble': ctx.save(); ctx.strokeStyle=pal.accent; ctx.lineWidth=2.5; ctx.beginPath(); ctx.arc(x,y,s*2,0,TAU); ctx.stroke(); ctx.restore(); break;
    case 'pixel': ctx.fillRect(x-s,y-s,s*2,s*2); break;
    case 'petal': ctx.save(); ctx.translate(x,y); ctx.rotate(a+ub*5); ctx.beginPath(); ctx.ellipse(0,0,s*2,s*.9,0,0,TAU); ctx.fill(); ctx.restore(); break;
    default: ctx.beginPath(); ctx.arc(x,y,s,0,TAU); ctx.fill();
  }
}
function drawFX(t){
  ctx.clearRect(0,0,W,H);
  drawDecor(t);
  let ci_=-1; for(let i=0;i<T.length;i++){ if(T[i].start<=t) ci_=i; else break; }
  const pal0=SE[Math.max(bgIdx,0)].pal;
  if(MODE==='comic'){
    ctx.save(); ctx.fillStyle=pal0.accent; ctx.globalAlpha=.16;
    for(let gx=0;gx<=W;gx+=46) for(let gy=0;gy<=H;gy+=46){
      const d=Math.hypot(gx-W*.15,gy-H*.9)/Math.hypot(W,H),r=2+11*Math.max(0,1-d*1.3); if(r<2.5) continue;
      ctx.beginPath(); ctx.arc(gx+((gy/46)%2)*23,gy,r,0,TAU); ctx.fill();}
    ctx.restore();
    ctx.save(); ctx.strokeStyle='#111'; ctx.lineWidth=16; ctx.strokeRect(24,24,W-48,H-48); ctx.restore();
  }
  if(MODE==='paper'){
    ctx.save(); ctx.fillStyle='rgba(0,0,0,.07)';
    for(let i=0;i<140;i++){ctx.beginPath(); ctx.arc(rnd(i)*W,rnd(i+300)*H,1+2*rnd(i+600),0,TAU); ctx.fill();}
    ctx.restore();
  }
  if(MODE==='wave'){
    ctx.save(); ctx.beginPath(); ctx.moveTo(0,H);
    for(let x=0;x<=W;x+=12) ctx.lineTo(x,waveY(x,t));
    ctx.lineTo(W,H); ctx.closePath();
    const g=ctx.createLinearGradient(0,H*.3,0,H); g.addColorStop(0,rgba(pal0.accent,.18)); g.addColorStop(1,rgba(pal0.accent,0));
    ctx.fillStyle=g; ctx.fill();
    for(let L=0;L<3;L++){
      ctx.beginPath();
      for(let x=0;x<=W;x+=12){const y=waveY(x,t+L*.35)+L*34; if(x===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);}
      ctx.strokeStyle=L===0?pal0.accent:pal0.text; ctx.globalAlpha=L===0?.9:.3; ctx.lineWidth=L===0?7:3;
      ctx.shadowColor=pal0.accent; ctx.shadowBlur=L===0?24:0; ctx.stroke();
    }
    ctx.restore();
  }
  if(MODE==='liquid'&&T.length){
    const cs=ci_>=0?T[ci_]:null,nx=cs?T[ci_+1]:T[0];
    let f=0; if(nx&&(!cs||t>cs.end+.2)){const t0=cs?cs.end+.2:0; f=eio(clamp((t-t0)/Math.max(nx.start-t0,.2)));}
    const fb=cs?1-eio(clamp((t-cs.start)/.8)):0;
    ctx.save(); ctx.fillStyle=pal0.accent; ctx.globalAlpha=.9;
    for(let i=0;i<6;i++){
      const bx=W*(.5+.38*Math.sin(t*(.3+.11*i)+i*2)),by=H*(.5+.34*Math.cos(t*(.25+.09*i)+i*1.7)),r=50+45*rnd(i+3);
      let x=bx,y=by,rr=r;
      if(fb>0&&cs){x=bx+(cs.x+(rnd(i+20)-.5)*80-bx)*fb; y=by+(cs.y+(rnd(i+30)-.5)*80-by)*fb; rr=r*(1-.55*fb);}
      else if(f>0&&nx){x=bx+(nx.x+(rnd(i+20)-.5)*80-bx)*f; y=by+(nx.y+(rnd(i+30)-.5)*80-by)*f; rr=r*(1-.55*f);}
      ctx.beginPath(); ctx.arc(x,y,rr,0,TAU); ctx.fill();
    }
    ctx.restore();
  }
  if(ci_<0&&T.length&&T[0].start>1.2&&t<T[0].start&&MODE!=='spot') drawIntro(t,pal0);
  if(MODE==='orbit'&&ci_>=0){const cs_=T[ci_], gapN=t>cs_.end+.3;
    ctx.save(); ctx.strokeStyle=pal0.accent; ctx.shadowColor=pal0.accent; ctx.shadowBlur=14; ctx.lineWidth=2;
    for(let r=1;r<=5;r++){const rx=200+75*r; ctx.globalAlpha=(gapN?.35:.12)*(1-.12*r); ctx.beginPath(); ctx.ellipse(W/2,H/2,rx,rx*.55,0,0,TAU); ctx.stroke();}
    ctx.restore();}
  if(MODE==='glitch'){
    ctx.save(); ctx.fillStyle='rgba(0,0,0,.18)'; for(let y=0;y<H;y+=6) ctx.fillRect(0,y,W,2);
    const by=(t*260)%(H+300)-150; ctx.fillStyle='rgba(255,255,255,.06)'; ctx.fillRect(0,by,W,90);
    const cg=ci_>=0?T[ci_]:null, gapNow=!cg||t>cg.end+.25, nz=gapNow?70:(rnd(Math.floor(t*15))>.85?30:0), f30=Math.floor(t*30);
    ctx.fillStyle='#fff';
    for(let i=0;i<nz;i++){ctx.globalAlpha=.12+.3*rnd(i+f30*3); ctx.fillRect(rnd(i*5+f30)*W*.8,rnd(i*3+f30)*H,60+240*rnd(i+9),2+8*rnd(i+17));}
    ctx.restore();}
  if(MODE==='dream'){
    ctx.save();
    for(let i=0;i<24;i++){
      const x=(rnd(i)*W+40*Math.sin(t*.6+i)+W)%W, y=((t*(40+50*rnd(i+9))+rnd(i+3)*H*1.2)%(H*1.2))-H*.1, s=10+14*rnd(i+5);
      ctx.save(); ctx.translate(x,y); ctx.rotate(t*(.5+rnd(i+7))+i); ctx.globalAlpha=.3+.3*rnd(i+11); ctx.fillStyle=pal0.accent;
      if(i%3===0){heart(ctx,0,0,s*.8);ctx.fill();} else {ctx.beginPath();ctx.ellipse(0,0,s*.45,s*.9,0,0,TAU);ctx.fill();}
      ctx.restore();
    }
    ctx.restore();
  }
  if(MODE==='stars'){
    ctx.save(); ctx.fillStyle=pal0.text;
    for(let i=0;i<90;i++){
      ctx.globalAlpha=.3+.7*(.5+.5*Math.sin(t*(1+2*rnd(i+3))+i));
      ctx.beginPath(); ctx.arc(rnd(i)*W,rnd(i+400)*H,1+2.5*rnd(i+800),0,TAU); ctx.fill();
    }
    ctx.restore();
  }
  if(MODE==='spot'&&T.length){
    const cs=ci_>=0?T[ci_]:null,nx=cs?T[ci_+1]:T[0],pv=ci_>0?T[ci_-1]:null;
    let sx,sy,hp=0;
    if(!cs){
      const I=T[0].start,lead=Math.min(1.2,I*.5),tl=I-lead,wx=x=>W/2+W*.3*Math.sin(x*.8),wy=x=>H*.5+H*.15*Math.sin(x*.5);
      if(t<=tl||I<=1.2){sx=wx(Math.min(t,tl));sy=wy(Math.min(t,tl));}
      else{const f=eio(clamp((t-tl)/lead)); sx=wx(tl)+(T[0].x-wx(tl))*f; sy=wy(tl)+(T[0].y-wy(tl))*f;}
    } else {
      sx=cs.x; sy=cs.y;
      if(pv&&t-cs.start<.35&&cs.start-pv.end<.5){const f=eio(clamp((t-cs.start)/.35)); sx=pv.x+(cs.x-pv.x)*f; sy=pv.y+(cs.y-pv.y)*f;}
      else if(nx&&t>cs.end){const f=eio(clamp((t-cs.end)/Math.max(nx.start-cs.end,.1))); sx=cs.x+(nx.x-cs.x)*f; sy=cs.y+(nx.y-cs.y)*f;}
      hp=(cs.held&&t<=cs.end)?clamp((t-cs.start)/Math.max(cs.end-cs.start,.1)):0;
    }
    const R=300-130*hp, br=.32+.26*hp;
    ctx.save();
    let g=ctx.createLinearGradient(W/2,0,sx,sy); g.addColorStop(0,rgba(pal0.text,br*.5)); g.addColorStop(1,rgba(pal0.text,br*.12));
    ctx.fillStyle=g; ctx.beginPath(); ctx.moveTo(W/2-40,0); ctx.lineTo(W/2+40,0); ctx.lineTo(sx+R*.85,sy); ctx.lineTo(sx-R*.85,sy); ctx.closePath(); ctx.fill();
    g=ctx.createRadialGradient(sx,sy,0,sx,sy,R); g.addColorStop(0,rgba(pal0.text,br)); g.addColorStop(1,rgba(pal0.text,0));
    ctx.fillStyle=g; ctx.beginPath(); ctx.arc(sx,sy,R,0,TAU); ctx.fill();
    ctx.fillStyle=pal0.text;
    for(let i=0;i<40;i++){
      const dx=sx+(rnd(i)*2-1)*R*.9+14*Math.sin(t*.7+i), dy=sy+(rnd(i+90)*2-1)*R*.9-((t*18*(.4+rnd(i+30)))%R)*.4;
      ctx.globalAlpha=.25+.45*rnd(i+60)*(.6+.4*Math.sin(t*2+i)); ctx.beginPath(); ctx.arc(dx,dy,1+2.2*rnd(i+120),0,TAU); ctx.fill();
    }
    ctx.restore();
  }
  if(MODE==='tunnel'){
    let c=null; for(const k of T){ if(k.start<=t) c=k; else break; }
    const kick=c?Math.exp(-(t-c.start)*5):0, pal=SE[Math.max(bgIdx,0)].pal, R=Math.hypot(W,H)*.6;
    ctx.save(); ctx.lineCap='round'; ctx.strokeStyle=pal.accent; ctx.lineWidth=3;
    for(let i=0;i<70;i++){
      const a=rnd(i)*TAU,sp=.45+.5*rnd(i+300),ph=rnd(i+700),r0=(t*sp+ph)%1,d1=R*r0*r0,d2=d1+R*(.14+.12*kick)*r0;
      ctx.globalAlpha=.55*r0; ctx.beginPath();
      ctx.moveTo(W/2+Math.cos(a)*d1,H/2+Math.sin(a)*d1); ctx.lineTo(W/2+Math.cos(a)*d2,H/2+Math.sin(a)*d2); ctx.stroke();
    }
    ctx.restore();
  }
  for(const p of PA){
    if(t<p.t0||t>(MODE==='stars'?p.tv:p.t1+.6)) continue;
    const pal=SE[p.sec].pal,q=clamp((t-p.t0)/(p.t1-p.t0)),qq=p.type==='lightning'?q:eio(q);
    const pts=getPts(p,t),n=pts.length,upto=qq*(n-1),i1=Math.floor(upto);
    const ps=pstyle(p,pal),pf=SE[p.sec].fx.pen,noFx=!MANUAL_FX&&(MODE==='ink'||MODE==='paper'||MODE==='letter');
    if(!noFx){ps.lw*=pf.w; ps.sh*=pf.glow;}
    ctx.save(); ctx.globalAlpha=(MODE==='stars'?clamp((p.tv-t)/.3):(t>p.t1?1-clamp((t-p.t1)/.6):1))*ps.a; ctx.lineCap='round'; ctx.lineJoin='round';
    ctx.strokeStyle=ps.col; ctx.shadowColor=pal.accent;
    ctx.shadowBlur=ps.sh; ctx.lineWidth=ps.lw;
    if(p.dotted) ctx.setLineDash([1,24]);
    else if(!noFx&&pf.dash==='dashed') ctx.setLineDash([28,20]);
    else if(!noFx&&pf.dash==='dotted'){ctx.setLineDash([1,22]); ctx.lineWidth=Math.max(ps.lw,8);}
    ctx.beginPath(); ctx.moveTo(pts[0][0],pts[0][1]);
    for(let i=1;i<=i1;i++) ctx.lineTo(pts[i][0],pts[i][1]);
    let hx_=pts[i1][0],hy_=pts[i1][1];
    if(i1<n-1){const f=upto-i1; hx_+=(pts[i1+1][0]-hx_)*f; hy_+=(pts[i1+1][1]-hy_)*f; ctx.lineTo(hx_,hy_);}
    ctx.stroke();
    if(!noFx&&pf.dash==='double'){ctx.translate(0,9); ctx.stroke(); ctx.translate(0,-18); ctx.stroke(); ctx.translate(0,9);}
    ctx.setLineDash([]);
    if(MODE==='neon'){ctx.shadowBlur=0;ctx.strokeStyle='#fff';ctx.lineWidth=1.8;ctx.stroke();}
    if(MODE==='paper'){ // hand-drawn feel: a second, slightly shifted stroke + an arrow head
      ctx.translate(2.5,-2); ctx.stroke(); ctx.translate(-2.5,2);
      if(i1>3){const a=pts[i1-3],ang=Math.atan2(hy_-a[1],hx_-a[0]); ctx.beginPath();
        ctx.moveTo(hx_-Math.cos(ang-.5)*26,hy_-Math.sin(ang-.5)*26); ctx.lineTo(hx_,hy_); ctx.lineTo(hx_-Math.cos(ang+.5)*26,hy_-Math.sin(ang+.5)*26); ctx.stroke();}
    }
    if(MODE==='letter'&&t>=p.t1){ctx.fillStyle=pal.accent;ctx.shadowBlur=0;heart(ctx,p.p1[0],p.p1[1]-95,13);ctx.fill();}
    if(t<=p.t1&&ps.head&&(noFx||pf.head!=='none')) drawHead(noFx?'dot':pf.head,hx_,hy_,pts[Math.max(0,i1-2)],pal);
    ctx.restore();
  }
  for(const k of T){
    const u=t-k.start, pal=SE[k.sec].pal;
    if(t>k.vanish+.1||u<-.01) { if(!(k.burstT!==null&&t-k.burstT>=0&&t-k.burstT<.6)) continue; }
    if(MODE==='comic'&&u>=0&&t<k.vanish){
      const st=tokState(k,t),w=(k.w||k.size*k.text.length*.6)+k.size*.9,h=(k.h||k.size*1.2)+k.size*.7,burst=(k.seed%2===0);
      if(u<.35){ctx.save(); ctx.translate(st.x,st.y); ctx.strokeStyle='#111'; ctx.lineWidth=6; ctx.lineCap='round'; ctx.globalAlpha=1-u/.35;
        for(let i=0;i<22;i++){const a=i/22*TAU+rnd(k.seed+i)*.2,r0=Math.max(w,h)*.55,r1=r0+130*eOut(u/.35);
          ctx.beginPath(); ctx.moveTo(Math.cos(a)*r0,Math.sin(a)*r0); ctx.lineTo(Math.cos(a)*r1,Math.sin(a)*r1); ctx.stroke();}
        ctx.restore();}
      ctx.save(); ctx.translate(st.x,st.y); ctx.rotate(st.rot*Math.PI/180); ctx.scale(st.sc,st.sc); ctx.globalAlpha=clamp(st.op);
      ctx.fillStyle=burst?pal.accent:'#ffffff'; ctx.strokeStyle='#111'; ctx.lineWidth=9; ctx.lineJoin='round';
      if(burst) burstPath(ctx,0,0,w*.62,h*.8,14,k.seed); else {ctx.beginPath(); ctx.ellipse(0,0,w*.58,h*.72,0,0,TAU);}
      ctx.shadowColor='rgba(0,0,0,.35)'; ctx.shadowOffsetX=8; ctx.shadowOffsetY=8; ctx.fill(); ctx.shadowColor='transparent'; ctx.stroke();
      if(!burst){ctx.beginPath(); ctx.moveTo(-w*.18,h*.62); ctx.lineTo(-w*.36,h*.98); ctx.lineTo(w*.02,h*.66); ctx.closePath(); ctx.fillStyle='#fff'; ctx.fill(); ctx.stroke();}
      ctx.restore();
    }
    if(MODE==='comic'&&k.held&&t>=k.end&&t<k.end+.6){
      const r=(t-k.end)/.6,WD=['POW!','BAM!','ZAP!','WOW!','BOOM!'],s=150*eBack(clamp(r*4));
      ctx.save(); ctx.translate(k.x,k.y-k.size*1.7); ctx.rotate(-.2); ctx.globalAlpha=1-clamp((r-.6)/.4);
      ctx.font='900 '+s+'px Impact, sans-serif'; ctx.textAlign='center'; ctx.textBaseline='middle';
      ctx.lineWidth=16; ctx.lineJoin='round'; ctx.strokeStyle='#111'; ctx.strokeText(WD[k.seed%5],0,0);
      ctx.fillStyle=pal.accent; ctx.fillText(WD[k.seed%5],0,0); ctx.restore();
    }
    if(MODE==='paper'&&u>=0&&t<k.vanish){
      const st=tokState(k,t),w=(k.w||k.size*k.text.length*.6)+k.size*.7,h=(k.h||k.size*1.2)+k.size*.45;
      ctx.save(); ctx.translate(st.x,st.y); ctx.rotate(st.rot*Math.PI/180); ctx.scale(st.sc,st.sc); ctx.globalAlpha=clamp(st.op);
      ctx.shadowColor='rgba(0,0,0,.45)'; ctx.shadowBlur=14; ctx.shadowOffsetX=6; ctx.shadowOffsetY=8; ctx.fillStyle=PFILL(k,pal);
      ctx.beginPath(); const n=22,per=2*(w+h);
      for(let i=0;i<n;i++){
        const d=i/n*per; let x,y;
        if(d<w){x=-w/2+d;y=-h/2;} else if(d<w+h){x=w/2;y=-h/2+(d-w);} else if(d<2*w+h){x=w/2-(d-w-h);y=h/2;} else {x=-w/2;y=h/2-(d-2*w-h);}
        ctx.lineTo(x+(rnd(k.seed+i*3)-.5)*k.size*.12,y+(rnd(k.seed+i*5)-.5)*k.size*.18);
      }
      ctx.closePath(); ctx.fill(); ctx.shadowColor='transparent';
      ctx.fillStyle='rgba(255,230,150,.65)'; ctx.save(); ctx.translate(0,-h/2); ctx.rotate((rnd(k.seed)-.5)*.5); ctx.fillRect(-w*.12,-14,w*.24,28); ctx.restore();
      ctx.restore();
    }
    if(MODE==='chaos'&&u>=0&&t<k.vanish){
      const st=tokState(k,t),w=(k.w||k.size*k.text.length*.6)+k.size*.8,h=(k.h||k.size*1.2)+k.size*.5,shape=k.seed%4;
      ctx.save(); ctx.translate(st.x,st.y); ctx.rotate(st.rot*Math.PI/180+(rnd(k.seed)-.5)*.5); ctx.scale(st.sc,st.sc); ctx.globalAlpha=clamp(st.op);
      ctx.fillStyle=chaosSticker(k); ctx.strokeStyle='#111'; ctx.lineWidth=7; ctx.lineJoin='round';
      ctx.shadowColor='rgba(0,0,0,.4)'; ctx.shadowOffsetX=8; ctx.shadowOffsetY=8;
      if(shape===0){ctx.beginPath(); ctx.rect(-w/2,-h/2,w,h);}
      else if(shape===1){ctx.beginPath(); ctx.ellipse(0,0,w*.6,h*.75,0,0,TAU);}
      else if(shape===2){burstPath(ctx,0,0,w*.62,h*.8,14,k.seed);}
      else{ctx.beginPath(); ctx.moveTo(-w/2,h/2); ctx.lineTo(-w/2+w*.1,-h/2); ctx.lineTo(w/2,-h/2+h*.1); ctx.lineTo(w/2-w*.1,h/2); ctx.closePath();}
      ctx.fill(); ctx.shadowColor='transparent'; ctx.stroke(); ctx.restore();
    }
    const ru=MODE==='bounce'?u-.4:u;
    const rs=SE[k.sec].fx.ring;
    if(k.ring&&rs!=='none'&&ru>=0&&ru<.55){const q=ru/.55,R=k.size*(.4+1.1*eOut(q));
      ctx.save(); ctx.globalAlpha=1-q; ctx.strokeStyle=pal.accent; ctx.lineWidth=6*(1-q)+1;
      if(rs==='dashed') ctx.setLineDash([18,14]);
      ctx.translate(k.x,k.y);
      const ringAt=r=>{ if(rs==='square'||rs==='diamond'){ctx.save(); ctx.rotate(rs==='diamond'?Math.PI/4+q:q*.6); ctx.strokeRect(-r,-r,2*r,2*r); ctx.restore();}
        else{ctx.beginPath(); ctx.arc(0,0,r,0,TAU); ctx.stroke();} };
      ringAt(R); if(rs==='double') ringAt(R*.7);
      ctx.restore();}
    if(k.burstT!==null){const ub=t-k.burstT,fx=SE[k.sec].fx;
      if(ub>=0&&ub<.6){const r=ub/.6; ctx.save(); ctx.globalAlpha=1-r; ctx.fillStyle=pal.accent; ctx.shadowColor=pal.accent; ctx.shadowBlur=14;
        const mshape=(MODE==='letter'||MODE==='dream'||MODE==='spot')?'heart':(MODE==='stars'?'star':((MODE==='bounce'||MODE==='paper'||MODE==='chaos'||MODE==='comic')?'rect':'circle'));
        const sh=fx.burst==='auto'?mshape:fx.burst;
        for(let i=0;i<fx.bn;i++){const an=rnd(k.seed+i*3)*TAU,sp=(260+420*rnd(k.seed+i*7))*fx.bs,dd=sp*ub*(1-.4*r);
          burstShape(sh,k.x+Math.cos(an)*dd,k.y+Math.sin(an)*dd+fx.bg*ub*ub,7*(1-r)+1,i,ub,pal,an);}
        ctx.restore();}}
    if(MODE==='stars'&&u>=0&&t<k.vanish){
      const hp=(k.held&&t<=k.end)?clamp(u/Math.max(k.end-k.start,.1)):0, R=11+5*Math.sin(t*4+k.seed)+10*hp;
      ctx.save(); ctx.globalAlpha=clamp(u/.2)*clamp((k.vanish-t)/.3); ctx.fillStyle=pal.text; ctx.shadowColor=pal.accent; ctx.shadowBlur=16;
      star(ctx,k.x,k.y-k.size*.62,R); ctx.fill(); ctx.restore();}
    if(k.underline&&SE[k.sec].fx.ul!=='none'&&u>=.12&&t<k.vanish&&k.w){const q=clamp((u-.12)/.3), ink=MODE==='ink';
      ctx.save(); ctx.globalAlpha=clamp((k.vanish-t)/.3)*(ink?.55:1); ctx.strokeStyle=pal.accent; ctx.lineCap='round';
      ctx.lineWidth=ink?k.h*.38:(MODE==='letter'?4:7); ctx.shadowColor=pal.accent; ctx.shadowBlur=(ink||MODE==='letter')?0:16;
      const y=ink?k.y+k.h*.18:k.y+k.h*.5+6,x0=k.x-k.w/2;
      const wl=k.w*eOut(q),uls=(!MANUAL_FX&&(ink||MODE==='letter'||MODE==='paper'))?'line':SE[k.sec].fx.ul;
      if(uls==='wavy'){ctx.beginPath(); for(let xx=0;xx<=wl;xx+=8){const yy=y+Math.sin(xx*.09+t*6)*6; if(xx===0) ctx.moveTo(x0,yy); else ctx.lineTo(x0+xx,yy);} ctx.stroke();}
      else if(uls==='double'){ctx.beginPath(); ctx.moveTo(x0,y); ctx.lineTo(x0+wl,y); ctx.moveTo(x0,y+14); ctx.lineTo(x0+wl*.8,y+14); ctx.stroke();}
      else if(uls==='dotted'){ctx.setLineDash([1,16]); ctx.lineWidth=9; ctx.beginPath(); ctx.moveTo(x0,y); ctx.lineTo(x0+wl,y); ctx.stroke();}
      else if(uls==='marker'){ctx.globalAlpha*=.45; ctx.lineWidth=k.h*.3; ctx.beginPath(); ctx.moveTo(x0,y-k.h*.22); ctx.lineTo(x0+wl,y-k.h*.22); ctx.stroke();}
      else{ctx.beginPath(); ctx.moveTo(x0,y); ctx.lineTo(x0+wl,y); ctx.stroke();}
      ctx.restore();}
    if(MODE==='ink'&&k.kind==='word'&&u>=.05&&t<k.vanish){
      const a=clamp(u/.15)*clamp((k.vanish-t)/.3);
      ctx.save(); ctx.globalAlpha=a*.9; ctx.fillStyle=(k.seed%3===0)?pal.accent:pal.text;
      for(let i=0;i<8;i++){const an=rnd(k.seed+i*11)*TAU,rr=k.size*(.55+.9*rnd(k.seed+i*13)),r0=2+9*rnd(k.seed+i*17)*a;
        ctx.beginPath(); ctx.arc(k.x+Math.cos(an)*rr*1.3,k.y+Math.sin(an)*rr*.8,r0,0,TAU); ctx.fill();}
      ctx.restore();}
    if(MODE==='shatter'&&k.held&&u>=0&&t<=k.end){const hp=clamp(u/Math.max(k.end-k.start,.1));
      ctx.save(); ctx.strokeStyle='#fff'; ctx.globalAlpha=.85*hp; ctx.lineWidth=3; ctx.lineCap='round';
      for(let i=0;i<7;i++){const an=rnd(k.seed+i*5)*TAU,len=(k.size*.5+k.size*1.1*hp);
        ctx.beginPath(); ctx.moveTo(k.x,k.y);
        for(let s=1;s<=5;s++){const f=s/5,j=(rnd(k.seed+i*7+s)-.5)*k.size*.25;
          ctx.lineTo(k.x+Math.cos(an)*len*f-Math.sin(an)*j,k.y+Math.sin(an)*len*f+Math.cos(an)*j);}
        ctx.stroke();}
      ctx.restore();}
  }
}

/* ---------- main ---------- */
window.__setTime=function(t){
  let si=0; for(let i=0;i<SE.length;i++) if(SE[i].start<=t) si=i;
  if(si!==bgIdx){bgIdx=si; bgSetup(si);}
  bgUpdate(t,si);
  const sec=SE[si];
  let ci=-1; for(let i=0;i<T.length;i++){ if(T[i].start<=t) ci=i; else break; }
  const cs=ci>=0?T[ci]:null;
  CI=ci;
  /* flash on section change + slam hits */
  let fl=(si>0&&sec.fx.trans==='flash')?(SOFTM?.12:.35)*Math.exp(-(t-sec.start)*9):0;
  if(cs&&cs.arrival==='slam') fl=Math.max(fl,(MODE==='shatter'?.3:.12)*Math.exp(-(t-cs.start)*12));
  flashEl.style.opacity=clamp(fl);
  /* camera */
  let cx=0,cy=0,cz=1,cr=0;
  if(cs){
    const prev=ci>0?T[ci-1]:cs,f=eio(clamp((t-cs.start)/.5));
    const tx=(W/2-cs.x)*.16,ty=(H/2-cs.y)*.16,px=(W/2-prev.x)*.16,py=(H/2-prev.y)*.16;
    if(sec.camera==='follow'){cx=px+(tx-px)*f; cy=py+(ty-py)*f; cz=1.06;}
    else if(sec.camera==='push') cz=1+.07*clamp((t-sec.start)/Math.max(sec.end-sec.start,1));
    else if(sec.camera==='sway'){cr=1.8*Math.sin(t*.4); cx=24*Math.sin(t*.3); cz=1.04;}
    else cz=1.02;
    cz+=.035*Math.exp(-(t-cs.start)*8);
    if(cs.held&&t<=cs.end){const hp=clamp((t-cs.start)/Math.max(cs.end-cs.start,.1)),sh=7*hp*hp; cx+=sh*Math.sin(t*90); cy+=sh*Math.cos(t*110);}
  }
  if(MODE==='wall'&&cs){
    const prev=ci>0?T[ci-1]:cs,f=eio(clamp((t-cs.start)/.5));
    const hp=(cs.held&&t<=cs.end)?clamp((t-cs.start)/Math.max(cs.end-cs.start,.1)):0;
    cz=1.3+.9*eio(hp); const px=prev.x+(cs.x-prev.x)*f, py=prev.y+(cs.y-prev.y)*f;
    cx=-cz*(px-W/2); cy=-cz*(py-H/2); cr=0;
  }
  { // wave height follows how actively someone is singing
    let act=0,hpw=0; if(cs){ if(t<=cs.end){act=1; hpw=cs.held?clamp((t-cs.start)/Math.max(cs.end-cs.start,.1)):0;} else act=Math.exp(-(t-cs.end)*1.5); }
    const ramp=(ci<0&&T.length)?(.4+.6*clamp(t/Math.max(T[0].start,1))):1;
    WAMP=150*(.55+.45*act)*(1+.7*hpw)*ramp;
  }
  if(MODE==='comic'&&cs){const sh=9*Math.exp(-(t-cs.start)*11); cx+=sh*Math.sin(t*130); cy+=sh*Math.cos(t*110); cz+=.03*Math.exp(-(t-cs.start)*9);}
  if(MODE==='chaos'&&cs){cz=1+.12*rnd(cs.seed+3); cr=(rnd(cs.seed+5)-.5)*7; cx=(rnd(cs.seed+7)-.5)*50; cy=(rnd(cs.seed+9)-.5)*50;}
  if(MODE==='liquid'){
    let env=0,ds=0;
    for(const k of T){
      if(t<k.start-.05||t>k.vanish+.05) continue;
      const u=t-k.start; env=Math.max(env,1-clamp(u/.4),1-clamp((k.vanish-t)/.35));
      if(k.held&&t>=k.start&&t<=k.end) ds=Math.max(ds,30*clamp(u/Math.max(k.end-k.start,.1)));
      ds=Math.max(ds,26*(1-clamp(u/.5)));
    }
    gbE.setAttribute('stdDeviation',(2+12*env).toFixed(2)); gdE.setAttribute('scale',ds.toFixed(1));
    gtE.setAttribute('baseFrequency','0.006 '+(0.012+0.004*Math.sin(t*.7)).toFixed(4));
  }
  if(MODE==='glitch'&&rnd(Math.floor(t*8)+3)>.9) cx+=22*(rnd(Math.floor(t*60))*2-1);
  if(MODE==='tunnel'){cr=3*Math.sin(t*.5); cz=1+.02*Math.sin(t*.7); cx=0; cy=0;}
  if(MODE==='shatter'&&!cs&&T.length&&T[0].start>1.2){const sh=10*Math.exp(-(t%1.1)*8); cx+=sh*Math.sin(t*120); cy+=sh*Math.cos(t*95);}
  if(MODE==='shatter'&&cs){const sh=14*Math.exp(-(t-cs.start)*10); cx+=sh*Math.sin(t*120); cy+=sh*Math.cos(t*95); cz+=.03*Math.exp(-(t-cs.start)*8);}
  { const cf=sec.fx.cam; cr+=cf.tilt; cz*=1+.02*(cf.zoom-1); cx+=cf.shake*4*Math.sin(t*37); cy+=cf.shake*4*Math.cos(t*41);
    if(sec.fx.trans==='zoom'&&si>0&&t-sec.start<.5) cz+=.16*Math.exp(-(t-sec.start)*9); }
  world.style.transform=`translate(${cx}px,${cy}px) rotate(${cr}deg) scale(${cz})`;
  fx.style.transform=`translate(${-cx*.5}px,${-cy*.5}px) scale(${1+(cz-1)*.4+.05})`;
  /* giant ghost word behind a held word */
  let gk=null; for(const k of T) if(k.held&&t>=k.start&&t<=k.end){gk=k;break;}
  if(gk){
    const s=SE[gk.sec],hp=clamp((t-gk.start)/Math.max(gk.end-gk.start,.1));
    ghost.style.display='block'; ghost.textContent=gk.text; ghost.style.fontFamily=s.font;
    ghost.style.textTransform=s.caps?'uppercase':'none';
    ghost.style.fontSize=Math.min(gk.size*2.8,W*.95/Math.max(gk.text.length*.6,1))+'px';
    ghost.style.webkitTextStroke='3px '+s.pal.accent;
    ghost.style.transform=`translate(${gk.x}px,${gk.y}px) translate(-50%,-50%)`;
    ghost.style.opacity=.14*clamp(hp*3);
  } else ghost.style.display='none';
  /* words */
  for(const k of T){
    if(t>=k.start&&t<=k.vanish){
      if(MODE==='shatter'&&t>=k.shatterT){k.el.style.display='none'; k.shown=true; drawShards(k,t);}
      else if(MODE==='glitch'&&k.held&&t>=k.start+.35&&t<=k.end){k.el.style.display='none'; k.shown=true; drawSlices(k,t);}
      else{hideShards(k); hideSlices(k); applyTok(k,tokState(k,t),t);}
    } else if(k.shown){k.el.style.display='none'; hideShards(k); hideSlices(k); k.shown=false;}
  }
  drawFX(t);
  drawTop(t);
};
</script></body></html>
"""


def build_html(lines, style, width, height):
    plan = build_plan(lines, style, width, height)
    fontface = "".join(
        f"@font-face{{font-family:'{fam}';src:url('file://{path}');font-weight:100 900;}}"
        for fam, path in plan["fontFiles"].items()
    )
    html = (PAGE.replace("__FONTFACE__", fontface)
            .replace("__W__", str(width)).replace("__H__", str(height))
            .replace("__PLAN__", json.dumps(plan).replace("</", "<\\/")))
    return html, plan["total"]
