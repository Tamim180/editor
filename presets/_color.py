"""Random palette generator for presets: make_palette(r, ...) -> {bg1, bg2, text, accent}."""
import colorsys


def _hex(h, s, l):
    r, g, b = colorsys.hls_to_rgb(h % 1.0, max(0.0, min(1.0, l)), max(0.0, min(1.0, s)))
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))


def make_palette(r, hues=(0.0, 1.0), bg_s=(.3, .8), bg_l=(.04, .1), accent_s=(.6, 1.0),
                 accent_l=(.55, .7), text_l=(.9, .97), text_s=(0.0, .25), light=False,
                 accent_offsets=(0.0, .5, .33, -.33, .08, -.08, .17, -.17)):
    """Dark palette by default (light=True flips to pale background + dark text).
    r is a random.Random; the ranges keep every roll readable."""
    h = r.uniform(*hues)
    bg1 = _hex(h, r.uniform(*bg_s), r.uniform(*bg_l))
    bg2 = _hex(h + r.uniform(-.06, .06), r.uniform(*bg_s),
               r.uniform(*bg_l) + (-1 if light else 1) * r.uniform(.04, .1))
    text = _hex(h + r.uniform(-.05, .05), r.uniform(*text_s), r.uniform(*text_l))
    accent = _hex(h + r.choice(accent_offsets), r.uniform(*accent_s), r.uniform(*accent_l))
    return {"bg1": bg1, "bg2": bg2, "text": text, "accent": accent}
