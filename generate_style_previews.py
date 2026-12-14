#!/usr/bin/env python3
"""Render one representative still for every built-in LRCVID style."""

from __future__ import annotations

import re
import importlib
import sys
import tempfile
import types
from pathlib import Path

from playwright.sync_api import sync_playwright

import styles
from lrc_parser import LyricLine

try:
    importlib.import_module("presets._variety")
except ModuleNotFoundError as error:
    if error.name != "presets._variety":
        raise
    # The current workspace's engine imports this removed shared-effects module.
    # Keep preview generation usable and visible about the missing shared hooks;
    # each preset's own JS effects are still loaded normally.
    variety_stub = types.ModuleType("presets._variety")
    variety_stub.JS = (
        "VAR.word=(st,k,t)=>{}; VAR.background=(ctx,t)=>{}; "
        "VAR.camera=(camera,t)=>camera;"
    )
    sys.modules["presets._variety"] = variety_stub
    print("WARNING: presets/_variety.py is missing; preview frames omit its shared variation effects.",
          file=sys.stderr)

import engine
import renderer


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "previews" / "styles"
WIDTH, HEIGHT = 960, 540
PREVIEW_TIME = 2.65


def sample_lines():
    first = LyricLine(
        0.8,
        "Stay a little longer",
        words=[(0.85, "Stay"), (1.28, "a"), (1.48, "little"), (2.08, "longer")],
        ends=[1.24, 1.43, 2.03, 2.85],
    )
    first.end = 3.25
    second = LyricLine(
        3.5,
        "Under the same sky",
        words=[(3.55, "Under"), (4.0, "the"), (4.25, "same"), (4.8, "sky")],
        ends=[3.96, 4.2, 4.75, 5.6],
    )
    second.end = 6.0
    return [first, second]


def safe_key(value: str) -> str:
    return re.sub(r"[^a-z0-9_-]+", "-", value.lower()).strip("-")


def generate():
    OUT.mkdir(parents=True, exist_ok=True)
    lines = sample_lines()
    items = []
    for name, code in styles.EDIT_STYLES.items():
        html, _ = engine.build_html(lines, styles.edit_style(code, seed=710344), WIDTH, HEIGHT)
        items.append(("edit", name, html))
    for name in styles.list_legacy_presets():
        html = renderer._build_html(lines, styles.get_preset(name), WIDTH, HEIGHT)
        items.append(("classic", name, html))

    expected_images = {f"{kind}_{safe_key(name)}.png" for kind, name, _ in items}
    for old_image in OUT.glob("*.png"):
        if old_image.name not in expected_images:
            old_image.unlink()

    with tempfile.TemporaryDirectory(prefix="lrcvid_style_previews_") as temp:
        temp_path = Path(temp)
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            page = browser.new_page(viewport={"width": WIDTH, "height": HEIGHT}, device_scale_factor=1)
            for kind, name, html in items:
                html_path = temp_path / f"{kind}_{safe_key(name)}.html"
                html_path.write_text(html, encoding="utf-8")
                page.goto(html_path.as_uri(), wait_until="load")
                page.evaluate("document.fonts.ready")
                page.evaluate(f"window.__setTime({PREVIEW_TIME})")
                page.wait_for_timeout(80)
                image_path = OUT / f"{kind}_{safe_key(name)}.png"
                page.screenshot(path=str(image_path), animations="disabled")
                print(f"{kind}: {name} -> {image_path.relative_to(ROOT)}")
            browser.close()


if __name__ == "__main__":
    generate()
