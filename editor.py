"""
editor.py - the logic behind the GUI Editor tab.

A saved render (project .json) keeps its style: a seed plus manual choices.
  new styles   style["options"]      = {key: choice}
  older styles style["fx_overrides"] = {key: value}   (with fx_mode = "manual")
Anything not chosen follows the seed. make_variant() builds a new project from a saved
one with different choices, and preview_html() builds the page for a still-frame preview.
"""

import copy
import json
import os
import re

import library
import lrc_parser
import styles

FX_GROUPS = [
    ("Colour & bursts", [
        ("hue", "Hue shift", ["0", "30", "60", "90", "120", "180", "240", "300"]),
        ("burst", "Burst shape", ["auto", "circle", "heart", "star", "rect", "confetti", "spark", "ring", "pixel", "petal"]),
        ("bn", "Burst count", ["8", "12", "18", "26"]),
        ("bs", "Burst speed", ["0.6", "0.8", "1.0", "1.2", "1.6"]),
        ("bg", "Burst gravity", ["0", "120", "260", "420"]),
        ("ring", "Word ring", ["circle", "double", "square", "diamond", "dashed", "none"]),
        ("ul", "Underline", ["none", "line", "wavy", "double", "dotted", "marker"]),
        ("emph", "Emphasis chance %", ["0", "8", "12", "25", "50"]),
    ]),
    ("Atmosphere", [
        ("pen.dash", "Pen line", ["solid", "dashed", "dotted", "double"]),
        ("pen.head", "Pen head", ["dot", "star", "heart", "ring", "arrow", "none"]),
        ("pen.w", "Pen thickness", ["0.7", "1.0", "1.3", "1.6"]),
        ("pen.glow", "Pen glow", ["0.4", "0.8", "1.2", "1.7"]),
        ("decor.shape", "Floating shapes", ["none", "sparkle", "bubble", "square", "triangle", "plus", "dot", "ring", "line"]),
        ("decor.n", "Shape count", ["8", "14", "20", "28"]),
        ("decor.motion", "Shape motion", ["rise", "fall", "drift", "twinkle", "orbit"]),
        ("decor.size", "Shape size", ["0.7", "1.0", "1.3", "1.6"]),
        ("decor.alpha", "Shape opacity", ["0.2", "0.3", "0.45", "0.6"]),
        ("overlay", "Overlay", ["none", "grain", "scan", "stripes", "light"]),
    ]),
    ("Text", [
        ("text.stroke", "Text outline", ["0", "3", "5"]),
        ("text.shadow", "Text shadow", ["default", "hard", "long", "none"]),
        ("text.skew", "Text slant", ["-8", "0", "8"]),
        ("text.spacing", "Letter spacing", ["-2", "0", "2", "4"]),
        ("text.weight", "Text weight", ["700", "800", "900"]),
        ("text.case", "Letter case", ["auto", "lower"]),
        ("exit", "Word exit", ["fade", "slide-up", "slide-down", "slide-left", "slide-right", "zoom-out", "blur", "spin"]),
    ]),
    ("Timing & camera", [
        ("trans", "Section change", ["flash", "zoom", "none"]),
        ("tempo", "Arrival speed", ["0.75", "0.9", "1.0", "1.2", "1.4"]),
        ("cam.zoom", "Camera zoom", ["0.6", "1.0", "1.3", "1.7"]),
        ("cam.tilt", "Camera tilt", ["-3.5", "-2", "0", "2", "3.5"]),
        ("cam.shake", "Camera shake", ["0", "0.5", "1"]),
    ]),
]
_FX_INT = {"bn", "bg", "emph", "decor.n", "text.stroke", "text.weight"}
_FX_FLOAT = {"hue", "bs", "pen.w", "pen.glow", "decor.size", "decor.alpha", "text.skew",
             "text.spacing", "tempo", "cam.zoom", "cam.tilt", "cam.shake"}


def clean_fx(overrides):
    """Manual FX picks -> typed values; empty / Random / Auto picks are dropped."""
    out = {}
    for key, value in (overrides or {}).items():
        if value in (None, "", "Random", "Auto"):
            continue
        if key in _FX_INT:
            value = int(float(value))
        elif key in _FX_FLOAT:
            value = float(value)
        out[key] = value
    return out


def clean_options(options):
    return {k: v for k, v in (options or {}).items() if v not in (None, "", "Random", "Auto")}


def load_project(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _text_keys():
    from presets._stage import TEXT_OPTIONS
    return set(TEXT_OPTIONS)


def fields_for(style):
    """Controls for this style: [{key, label, choices, group, store}]."""
    code = style.get("edit")
    options = styles.list_options(code) if code else {}
    out = []
    if options:
        text_keys = _text_keys()
        for key, spec in options.items():
            out.append({"key": key, "label": spec["label"], "choices": [str(c) for c in spec["choices"]],
                        "group": "Text & motion" if key in text_keys else "Scene", "store": "option"})
        out.sort(key=lambda f: (f["group"] != "Scene",))
    elif code:
        for group, items in FX_GROUPS:
            for key, label, choices in items:
                out.append({"key": key, "label": label, "choices": choices, "group": group, "store": "fx"})
    return out


def current_values(style):
    vals = {}
    for k, v in (style.get("options") or {}).items():
        vals[k] = str(v)
    if style.get("fx_mode") == "manual":
        for k, v in (style.get("fx_overrides") or {}).items():
            vals[k] = str(v)
    return vals


def project_duration(project):
    lines = project.get("lines") or []
    return max([l.get("end", 0) for l in lines] + [1.0])


def default_time(project):
    lines = [l for l in project.get("lines") or [] if (l.get("text") or "").strip()]
    if not lines:
        return 0.0
    l = lines[min(2, len(lines) - 1)]
    return round(l.get("start", 0) + min(1.2, max(0.3, (l.get("end", 0) - l.get("start", 0)) * .6)), 2)


def describe(path):
    """Everything the Editor tab needs to show a saved render."""
    project = load_project(path)
    style = project.get("style") or {}
    song = library.project_folder(project)
    editable = bool(style.get("edit"))
    return {
        "project": str(path), "title": project.get("title", ""),
        "song": song.title() if song else project.get("base_title", ""),
        "styleName": styles.edit_label(style["edit"]) if editable else "Classic preset",
        "editable": editable, "seed": str(style.get("_seed", "")),
        "fields": fields_for(style) if editable else [],
        "values": current_values(style),
        "duration": project_duration(project), "time": default_time(project),
        "width": project.get("width"), "height": project.get("height"), "fps": project.get("fps"),
    }


def _apply(project, seed, options, fx):
    p = copy.deepcopy(project)
    style = p["style"]
    if seed not in (None, ""):
        style["_seed"] = seed
    opts = clean_options(options)
    if opts:
        style["options"] = opts
    else:
        style.pop("options", None)
    fxv = clean_fx(fx)
    if fxv:
        style["fx_mode"] = "manual"
        style["fx_overrides"] = fxv
    else:
        style.pop("fx_mode", None)
        style.pop("fx_overrides", None)
    return p


def split_values(project, values):
    """The editor keeps one {key: value} map; send each key to options or fx by its field."""
    fields = {f["key"]: f["store"] for f in fields_for(project.get("style") or {})}
    options, fx = {}, {}
    for k, v in (values or {}).items():
        (fx if fields.get(k) == "fx" else options)[k] = v
    return options, fx


def make_variant(base_path, seed, values, workers=None):
    """A new project (not yet saved) from a saved render with the editor's choices."""
    import main as app
    base = load_project(base_path)
    options, fx = split_values(base, values)
    seed = app.parse_seed(str(seed)) if str(seed or "").strip() else base["style"].get("_seed")
    p = _apply(base, seed, options, fx)
    base_title = p.get("base_title") or re.sub(r"_s[A-Za-z0-9_-]+(_v\d+)?$", "", p.get("title", "video"))
    p["base_title"] = base_title
    stem = f"{base_title}_s{re.sub(r'[^A-Za-z0-9_-]+', '_', str(seed))}"
    song = library.project_folder(p)
    n, title = 1, stem
    while True:
        out = library.render_paths(song, title)[1] if song else os.path.join(app.OUTPUT_DIR, f"{title}.mp4")
        proj = library.render_paths(song, title)[0] if song else os.path.join(app.PROJECTS_DIR, f"{title}.json")
        if not os.path.exists(out) and not os.path.exists(proj):
            break
        n += 1
        title = f"{stem}_v{n}"
    p["title"], p["output"] = title, out
    if workers:
        p["workers"] = int(workers)
    return p


def preview_html(base_path, seed, values, max_side=1280):
    """(html, width, height, duration) for a still-frame preview of the edited style."""
    import engine
    import main as app
    base = load_project(base_path)
    options, fx = split_values(base, values)
    seed = app.parse_seed(str(seed)) if str(seed or "").strip() else base["style"].get("_seed")
    p = _apply(base, seed, options, fx)
    lines = [lrc_parser.LyricLine.from_dict(d) for d in p["lines"]]
    scale = min(1.0, max_side / max(p["width"], p["height"]))
    w, h = int(p["width"] * scale) // 2 * 2, int(p["height"] * scale) // 2 * 2
    html, total = engine.build_html(lines, p["style"], w, h)
    return html, w, h, total
