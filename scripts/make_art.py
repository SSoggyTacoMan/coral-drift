#!/usr/bin/env python3
"""Generate Coral Drift's theme images from Docmine17's source artwork.

Needs Pillow and numpy (dev-only; the XPI build in build.py does not):

    python3 -m venv .venv && .venv/bin/pip install pillow numpy
    .venv/bin/python scripts/make_art.py

Why the images look the way they do
-----------------------------------
Firefox 161 paints a theme's images on <body> when ``backgrounds_area`` is
"window". The vertical-tabs sidebar has no background of its own, so the
sidebar and the toolbar sit on the *same* surface. Everything below follows
from keeping that one surface seamless:

* The light art is pre-lightened by the same 66% white that the old toolbar
  overlay used, and the toolbar colour becomes fully transparent. Toolbar and
  sidebar then show identical pixels, so there is no edge between them.
* Each strip fades to transparent at the bottom, over a full-window backdrop,
  instead of ending at a hard 160 px (light) / 130 px (dark) line.
* The light backdrop is the original strip mirrored vertically, stretched and
  blurred, so its top continues the strip's bottom colours.
* Each strip's last columns are ramped into its first column, so the loop
  point never shows as a moving vertical line.
* The drift is linear (continuous) instead of 1 px jumps.
"""
from __future__ import annotations

import base64
import io
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "source"
OUT = ROOT / "src" / "images"

LIGHT_WHITE = 0.66          # same strength as the former 66% toolbar overlay
LIGHT_BASE = 251.0          # the theme's frame/toolbar white
SPEED_PX_PER_S = 43.15      # unchanged drift speed (3840 px / 89 s)


def make_periodic(rgb: np.ndarray, ramp: int) -> np.ndarray:
    """Ramp the last `ramp` columns toward column 0 so the strip tiles cleanly."""
    out = rgb.astype(np.float64).copy()
    width = out.shape[1]
    jump = out[:, :1, :] - out[:, -1:, :]           # per-row colour step at the wrap
    t = np.linspace(0.0, 1.0, ramp + 1)[1:]          # 0 < t <= 1
    t = t * t * (3 - 2 * t)                          # smoothstep
    out[:, width - ramp:, :] += jump * t[None, :, None]
    return out


def bottom_fade(height: int, solid: int) -> np.ndarray:
    """Alpha per row: 1 down to `solid`, then a smoothstep fade to 0 at the bottom."""
    rows = np.arange(height, dtype=np.float64)
    t = np.clip((rows - solid) / max(height - 1 - solid, 1), 0.0, 1.0)
    return 1.0 - t * t * (3 - 2 * t)


def lighten(rgb: np.ndarray) -> np.ndarray:
    return rgb * (1 - LIGHT_WHITE) + LIGHT_BASE * LIGHT_WHITE


def png_data_uri(rgba: np.ndarray) -> str:
    buf = io.BytesIO()
    Image.fromarray(np.clip(rgba + 0.5, 0, 255).astype(np.uint8), "RGBA").save(
        buf, "PNG", optimize=True
    )
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def drift_svg(rgba: np.ndarray, duration_s: float) -> str:
    """One tile drawn twice (via <use>) and slid left by one tile width, forever."""
    height, width = rgba.shape[:2]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <defs>
    <image id="tile" width="{width}" height="{height}" preserveAspectRatio="none" href="{png_data_uri(rgba)}"/>
  </defs>
  <g>
    <use href="#tile" xlink:href="#tile"/>
    <use href="#tile" xlink:href="#tile" x="{width}"/>
    <animateTransform attributeName="transform" type="translate" calcMode="linear" from="0 0" to="-{width} 0" dur="{duration_s:.2f}s" repeatCount="indefinite"/>
  </g>
</svg>
"""


def build_light() -> None:
    art = np.asarray(Image.open(SRC / "light-strip.png").convert("RGB"), dtype=np.float64)
    height, width = art.shape[:2]                     # 3840 x 160

    strip = lighten(make_periodic(art, ramp=240))
    alpha = bottom_fade(height, solid=96)[:, None, None] * 255.0
    rgba = np.concatenate([strip, np.broadcast_to(alpha, (height, width, 1))], axis=2)
    (OUT / "drift.svg").write_text(drift_svg(rgba, width / SPEED_PX_PER_S), encoding="utf-8")

    # Backdrop: mirrored so its top matches the strip's bottom, then stretched
    # to window proportions and blurred into a soft wash. Lightened like the strip.
    mirrored = Image.fromarray(np.clip(art, 0, 255).astype(np.uint8)).transpose(
        Image.Transpose.FLIP_TOP_BOTTOM
    )
    backdrop = mirrored.resize((1600, 1000), Image.Resampling.BICUBIC)
    backdrop = np.asarray(backdrop.filter(ImageFilter.GaussianBlur(28)), dtype=np.float64)
    # Lightened, the art alone turns muddy (its dark-brown bottom rows dominate),
    # and the sidebar only ever sees its teal left edge. So the base is a soft
    # diagonal wash in the art's own pastel tones (peach -> lavender -> mint ->
    # sky, the 1.6 sidebar palette), with 30% of the art mixed in for texture.
    h, w = backdrop.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    angle = np.deg2rad(155 - 90)                     # CSS 155deg, top-left to bottom-right
    pos = xx / w * np.sin(angle) * (w / h) + yy / h * np.cos(angle)
    pos = (pos - pos.min()) / (pos.max() - pos.min())
    stops = [(0.00, (255, 210, 187)), (0.32, (243, 212, 239)),
             (0.68, (201, 245, 239)), (1.00, (196, 237, 252))]
    wash = np.zeros_like(backdrop)
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        t = np.clip((pos - p0) / (p1 - p0), 0.0, 1.0)[..., None]
        inside = ((pos >= p0) & (pos <= p1))[..., None]
        wash = np.where(inside, np.array(c0) * (1 - t) + np.array(c1) * t, wash)
    light = 0.7 * wash + 0.3 * lighten(backdrop)
    Image.fromarray(np.clip(light + 0.5, 0, 255).astype(np.uint8)).save(
        OUT / "backdrop.jpg", "JPEG", quality=90, optimize=True, progressive=True
    )


def build_dark() -> None:
    art = np.asarray(Image.open(SRC / "dark-strip.png").convert("RGB"), dtype=np.float64)
    height, width = art.shape[:2]                     # 1600 x 130
    strip = make_periodic(art, ramp=200)
    alpha = bottom_fade(height, solid=72)[:, None, None] * 255.0
    rgba = np.concatenate([strip, np.broadcast_to(alpha, (height, width, 1))], axis=2)
    (OUT / "dark-drift.svg").write_text(drift_svg(rgba, width / SPEED_PX_PER_S), encoding="utf-8")


def main() -> None:
    build_light()
    build_dark()
    for name in ("drift.svg", "backdrop.jpg", "dark-drift.svg"):
        print(f"{name}: {(OUT / name).stat().st_size // 1024} KiB")


if __name__ == "__main__":
    main()
