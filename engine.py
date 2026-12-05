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
MODE_PALS = {"glitch": GLITCH_PALS, "bounce": BOUNCE_PALS, "neon": NEON_PALS, "ink": INK_PALS, "letter": LETTER_PALS, "spot": ROSE_PALS,
             "dream": PASTEL_PALS, "stars": NIGHT_PALS}
MODE_CFG = {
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
    "stars": dict(arr=lambda r: r.sample(["fade", "zoom", "pop", "rise"], 3), paths=["straight", "curve"],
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
                "camera": r2.choice(CAMERAS), "caps": (r2.random() < .5) or mode == "wall",
            }
        rp = random.Random(seed * 31 + _crc(g["key"]))
        order = list(range(5))
        rp.shuffle(order)
        toks = [t for li in g["lines"] for t in ltoks[li]]
        for li in g["lines"]:
            pass
        prev = None
        wall = _wall_layout([ltoks[li] for li in g["lines"]], W, H, sec["caps"]) if mode == "wall" else None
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
                    "underline": t["kind"] == "word" and rp.random() < (.85 if mode == "ink" else (.5 if mode == "letter" else .2)),
                    "ring": (arrival in ("slam", "pop") and mode not in ("ink", "tunnel", "letter")) or mode == "bounce",
                    "burstT": (None if mode in ("shatter", "tunnel") else
                               (round(t["end"], 3) if held else (round(t["start"] + .12, 3) if arrival == "slam" else None))),
                    "shatterT": round(t["end"], 3) if mode == "shatter" else None,
                    "fly": None,
                })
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
            if mode != "stars" and j + 3 < len(toks):   # keep at most ~3 words of a line on screen
                vv = min(v, toks[j + 3]["start"] + .1)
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
            paths.append({"t0": t0, "t1": max(b["start"] + .25, t0 + .2), "p0": [a["x"], a["y"] - a["size"] * .0],
                          "p1": [b["x"], b["y"]], "type": sec["path"], "dotted": False,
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

    return {"mode": mode, "W": W, "H": H, "tokens": tokens, "paths": paths, "sections": sections,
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
</style></head>
<body>
<div id="bg"></div><div id="fx"></div><div id="vig"></div>
<div id="world"><div id="ghost"></div><canvas id="cv"></canvas></div>
<div id="flash"></div>
<script>
const D=__PLAN__;
const W=D.W,H=D.H,T=D.tokens,PA=D.paths,SE=D.sections;
const TAU=Math.PI*2;
const MODE=D.mode||'pen-trail';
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
cv.width=W;cv.height=H;

/* ---------- tokens ---------- */
T.forEach((k,ix)=>{
  k.i=ix; const s=SE[k.sec], el=document.createElement('div'); el.className='tok';
  el.style.fontFamily=s.font; el.style.fontSize=k.size+'px';
  if(s.caps) el.style.textTransform='uppercase';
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
function pstyle(p,pal){
  switch(MODE){
    case 'ink': return {col:pal.text,sh:0,lw:22,head:false,a:1};
    case 'neon': return {col:pal.accent,sh:34,lw:5,head:true,a:1};
    case 'letter': return {col:pal.accent,sh:0,lw:3.5,head:false,a:1};
    case 'glitch': return {col:pal.accent,sh:8,lw:3,head:true,a:1};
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
  const ad=ARR_D[k.arrival]||.35,p=clamp(u/ad),e=eOut(p);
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
  const vf=clamp((k.vanish-t)/.3); st.op*=vf; st.sc*=.9+.1*vf;
  if(MODE==='ink'){
    const hp=k.held?clamp(u/d):0;
    st.col=P.text; st.shadow=(k.held&&t<=k.end)?`0 0 ${4+16*hp}px ${P.text}`:'';
    if(t>k.end) st.op=Math.max(st.op,0)*1.3;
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
    st.shadow=(st.shadow?st.shadow+', ':'')+(glow>1?`0 0 ${glow}px ${P.accent}, 0 0 ${glow*2}px ${P.accent}, `:'')+'0 4px 20px rgba(0,0,0,.5)';
  }
  return st;
}
function applyTok(k,st,t){
  const el=k.el; el.style.display='block'; k.shown=true;
  el.style.opacity=clamp(st.op);
  el.style.transform=`translate(${st.x}px,${st.y}px) translate(-50%,-50%) rotate(${st.rot}deg) scale(${Math.max(st.sc*(st.scx||1),.001)},${Math.max(st.sc*(st.scy||1),.001)}) skewX(${st.skew}deg)`;
  el.style.color=st.col; el.style.textShadow=st.shadow;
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
function drawFX(t){
  ctx.clearRect(0,0,W,H);
  let ci_=-1; for(let i=0;i<T.length;i++){ if(T[i].start<=t) ci_=i; else break; }
  const pal0=SE[Math.max(bgIdx,0)].pal;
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
  if(MODE==='spot'&&ci_>=0){
    const cs=T[ci_],nx=T[ci_+1],pv=ci_>0?T[ci_-1]:null;
    let sx=cs.x,sy=cs.y;
    if(pv&&t-cs.start<.35&&cs.start-pv.end<.5){const f=eio(clamp((t-cs.start)/.35)); sx=pv.x+(cs.x-pv.x)*f; sy=pv.y+(cs.y-pv.y)*f;}
    else if(nx&&t>cs.end){const f=eio(clamp((t-cs.end)/Math.max(nx.start-cs.end,.1))); sx=cs.x+(nx.x-cs.x)*f; sy=cs.y+(nx.y-cs.y)*f;}
    const hp=(cs.held&&t<=cs.end)?clamp((t-cs.start)/Math.max(cs.end-cs.start,.1)):0;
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
    const ps=pstyle(p,pal);
    ctx.save(); ctx.globalAlpha=(MODE==='stars'?clamp((p.tv-t)/.3):(t>p.t1?1-clamp((t-p.t1)/.6):1))*ps.a; ctx.lineCap='round'; ctx.lineJoin='round';
    ctx.strokeStyle=ps.col; ctx.shadowColor=pal.accent;
    ctx.shadowBlur=ps.sh; ctx.lineWidth=ps.lw;
    if(p.dotted) ctx.setLineDash([1,24]);
    ctx.beginPath(); ctx.moveTo(pts[0][0],pts[0][1]);
    for(let i=1;i<=i1;i++) ctx.lineTo(pts[i][0],pts[i][1]);
    let hx_=pts[i1][0],hy_=pts[i1][1];
    if(i1<n-1){const f=upto-i1; hx_+=(pts[i1+1][0]-hx_)*f; hy_+=(pts[i1+1][1]-hy_)*f; ctx.lineTo(hx_,hy_);}
    ctx.stroke(); ctx.setLineDash([]);
    if(MODE==='neon'){ctx.shadowBlur=0;ctx.strokeStyle='#fff';ctx.lineWidth=1.8;ctx.stroke();}
    if(MODE==='letter'&&t>=p.t1){ctx.fillStyle=pal.accent;ctx.shadowBlur=0;heart(ctx,p.p1[0],p.p1[1]-95,13);ctx.fill();}
    if(t<=p.t1&&ps.head){ctx.fillStyle='#fff';ctx.shadowBlur=30;ctx.beginPath();ctx.arc(hx_,hy_,10,0,TAU);ctx.fill();}
    ctx.restore();
  }
  for(const k of T){
    const u=t-k.start, pal=SE[k.sec].pal;
    if(t>k.vanish+.1||u<-.01) { if(!(k.burstT!==null&&t-k.burstT>=0&&t-k.burstT<.6)) continue; }
    const ru=MODE==='bounce'?u-.4:u;
    if(k.ring&&ru>=0&&ru<.55){const q=ru/.55; ctx.save(); ctx.globalAlpha=1-q; ctx.strokeStyle=pal.accent; ctx.lineWidth=6*(1-q)+1;
      ctx.beginPath(); ctx.arc(k.x,k.y,k.size*(.4+1.1*eOut(q)),0,TAU); ctx.stroke(); ctx.restore();}
    if(k.burstT!==null){const ub=t-k.burstT;
      if(ub>=0&&ub<.6){const r=ub/.6; ctx.save(); ctx.globalAlpha=1-r; ctx.fillStyle=pal.accent; ctx.shadowColor=pal.accent; ctx.shadowBlur=14;
        for(let i=0;i<16;i++){const a=rnd(k.seed+i*3)*TAU,sp=260+420*rnd(k.seed+i*7),dd=sp*ub*(1-.4*r);
          const bx=k.x+Math.cos(a)*dd,by=k.y+Math.sin(a)*dd,bs=7*(1-r)+1;
          if(MODE==='letter'||MODE==='dream'||MODE==='spot'){heart(ctx,bx,by,bs*1.8);ctx.fill();}
          else if(MODE==='stars'){star(ctx,bx,by,bs*2.4);ctx.fill();}
          else if(MODE==='bounce'){ctx.save();ctx.fillStyle=(i%2)?pal.text:pal.accent;ctx.translate(bx,by);ctx.rotate(i+ub*8);ctx.fillRect(-bs*1.2,-bs*.6,bs*2.4,bs*1.2);ctx.restore();}
          else{ctx.beginPath(); ctx.arc(bx,by,bs,0,TAU); ctx.fill();}}
        ctx.restore();}}
    if(MODE==='stars'&&u>=0&&t<k.vanish){
      const hp=(k.held&&t<=k.end)?clamp(u/Math.max(k.end-k.start,.1)):0, R=11+5*Math.sin(t*4+k.seed)+10*hp;
      ctx.save(); ctx.globalAlpha=clamp(u/.2)*clamp((k.vanish-t)/.3); ctx.fillStyle=pal.text; ctx.shadowColor=pal.accent; ctx.shadowBlur=16;
      star(ctx,k.x,k.y-k.size*.62,R); ctx.fill(); ctx.restore();}
    if(k.underline&&u>=.12&&t<k.vanish&&k.w){const q=clamp((u-.12)/.3), ink=MODE==='ink';
      ctx.save(); ctx.globalAlpha=clamp((k.vanish-t)/.3)*(ink?.55:1); ctx.strokeStyle=pal.accent; ctx.lineCap='round';
      ctx.lineWidth=ink?k.h*.38:(MODE==='letter'?4:7); ctx.shadowColor=pal.accent; ctx.shadowBlur=(ink||MODE==='letter')?0:16;
      const y=ink?k.y+k.h*.18:k.y+k.h*.5+6,x0=k.x-k.w/2;
      ctx.beginPath(); ctx.moveTo(x0,y); ctx.lineTo(x0+k.w*eOut(q),y); ctx.stroke(); ctx.restore();}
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
  let fl=si>0?(SOFTM?.12:.35)*Math.exp(-(t-sec.start)*9):0;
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
  if(MODE==='glitch'&&rnd(Math.floor(t*8)+3)>.9) cx+=22*(rnd(Math.floor(t*60))*2-1);
  if(MODE==='tunnel'){cr=3*Math.sin(t*.5); cz=1+.02*Math.sin(t*.7); cx=0; cy=0;}
  if(MODE==='shatter'&&cs){const sh=14*Math.exp(-(t-cs.start)*10); cx+=sh*Math.sin(t*120); cy+=sh*Math.cos(t*95); cz+=.03*Math.exp(-(t-cs.start)*8);}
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
