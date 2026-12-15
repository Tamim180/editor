"""Random palette generator for presets: make_palette(r, ...) -> {bg1, bg2, text, accent}."""
import colorsys


def _hex(h, s, l):
    r, g, b = colorsys.hls_to_rgb(h % 1.0, max(0.0, min(1.0, l)), max(0.0, min(1.0, s)))
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def _lum(hexc):
    v = [int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [x / 12.92 if x <= .03928 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def contrast(a, b):
    la, lb = _lum(a), _lum(b)
    return (max(la, lb) + .05) / (min(la, lb) + .05)


def _readable(h, s, l, bgs, minc, lighter):
    """Nudge lightness until the colour has enough contrast against every background colour."""
    c = _hex(h, s, l)
    for _ in range(24):
        if all(contrast(c, b) >= minc for b in bgs):
            return c
        l = max(0.0, min(1.0, l + (.03 if lighter else -.03)))
        c = _hex(h, s, l)
    return c


def make_palette(r, hues=(0.0, 1.0), bg_s=(.3, .8), bg_l=(.04, .1), accent_s=(.6, 1.0),
                 accent_l=(.55, .7), text_l=(.9, .97), text_s=(0.0, .25), light=False,
                 accent_offsets=(0.0, .5, .33, -.33, .08, -.08, .17, -.17)):
    """Dark palette by default (light=True flips to pale background + dark text).
    r is a random.Random; the ranges keep every roll readable."""
    h = r.uniform(*hues)
    bg1 = _hex(h, r.uniform(*bg_s), r.uniform(*bg_l))
    bg2 = _hex(h + r.uniform(-.06, .06), r.uniform(*bg_s),
               r.uniform(*bg_l) + (-1 if light else 1) * r.uniform(.04, .1))
    text = _readable(h + r.uniform(-.05, .05), r.uniform(*text_s), r.uniform(*text_l), (bg1, bg2), 7.0, not light)
    accent = _readable(h + r.choice(accent_offsets), r.uniform(*accent_s), r.uniform(*accent_l), (bg1, bg2), 3.0, not light)
    return {"bg1": bg1, "bg2": bg2, "text": text, "accent": accent}
