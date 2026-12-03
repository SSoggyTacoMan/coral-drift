#!/usr/bin/env python3
"""Generate Coral Drift's theme images from Docmine17's source artwork.

Needs Pillow and numpy (dev-only; the XPI build in build.py does not):

    python3 -m venv .venv && .venv/bin/pip install pillow numpy
    .venv/bin/python scripts/make_art.py

How it works (Sunset Ambience's setup)
-------------------------------------
Firefox 161 paints a theme's images on <body> when ``backgrounds_area`` is
"window", so the toolbar and the vertical-tabs sidebar share one surface.

* Each mode has one seamlessly tiling tile of softly blurred hexagons
  (``backdrop.jpg`` / ``dark-backdrop.jpg``), repeated over the window.
* The drifting strip (``drift.svg`` / ``dark-drift.svg``) is that same tile's
  top 130 rows, fading out at the bottom into the static tile, slid left by
  exactly one tile width with a linear animation. Because the strip is the tile
  itself, there is no seam, no colour jump between top and sidebar, and the
  loop point never shows.
* Light: Docmine17's light orange and cyan, about a third of hexagons warm.
  Dark: Sunset Ambience's teal, purple and pink, evenly mixed.
"""
from __future__ import annotations

import base64
import io
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src" / "images"

SPEED_PX_PER_S = 43.15      # unchanged drift speed (3840 px / 89 s)


def bottom_fade(height: int, solid: int) -> np.ndarray:
    """Alpha per row: 1 down to `solid`, then a smoothstep fade to 0 at the bottom."""
    rows = np.arange(height, dtype=np.float64)
    t = np.clip((rows - solid) / max(height - 1 - solid, 1), 0.0, 1.0)
    return 1.0 - t * t * (3 - 2 * t)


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


# Docmine17's light-art palette, sampled from assets/source/light-strip.png and
# ordered cool -> warm. Noise values map through it like Sunset's warm/teal blobs.
LIGHT_PALETTE = [
    (0.00, (24, 70, 110)),    # deep teal
    (0.25, (30, 130, 135)),   # teal
    (0.42, (40, 165, 145)),   # cyan
    (0.52, (150, 130, 140)),  # mauve
    (0.62, (228, 150, 120)),  # peach-coral
    (0.80, (233, 160, 75)),   # light orange
    (0.92, (222, 125, 45)),   # orange
    (1.00, (238, 198, 128)),  # gold
]


WARM_START = 0.52            # palette position where cool turns warm (mauve)
WARM_SHARE = 0.33            # share of hexagons that land warm (1.8 was ~0.48)


# Sunset Ambience's palette (teal -> purple -> pink -> coral), sampled from its
# pattern along the teal-to-pink axis. Only the colours are reused; the pixels
# are generated here, so no Sunset artwork is included.
DARK_PALETTE = [
    (0.00, (24, 86, 111)),    # teal
    (0.25, (57, 83, 114)),    # blue-teal
    (0.50, (101, 81, 114)),   # purple
    (0.75, (154, 84, 112)),   # mauve-pink
    (0.90, (195, 93, 107)),   # pink
    (1.00, (213, 119, 95)),   # coral
]


def palette_map(t: np.ndarray, palette=LIGHT_PALETTE) -> np.ndarray:
    out = np.zeros(t.shape + (3,))
    for (p0, c0), (p1, c1) in zip(palette, palette[1:]):
        k = np.clip((t - p0) / (p1 - p0), 0.0, 1.0)[..., None]
        inside = ((t >= p0) & (t <= p1))[..., None]
        out = np.where(inside, np.array(c0) * (1 - k) + np.array(c1) * k, out)
    return out


def periodic_noise(w: int, h: int, scale: float, rng: np.random.Generator) -> np.ndarray:
    """Seamlessly tiling low-frequency noise in 0..1: white noise low-passed in
    Fourier space, which wraps at the edges by construction."""
    spectrum = np.fft.fft2(rng.standard_normal((h, w)))
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    field = np.real(np.fft.ifft2(spectrum * np.exp(-((fx**2 + fy**2) * (scale**2) * 2))))
    return (field - field.min()) / (field.max() - field.min())


def hexagon_pattern(cols: int, rows: int, dx: float, seed: int, warm_share: float = WARM_SHARE,
                    palette=LIGHT_PALETTE, gain: float = 0.86) -> np.ndarray:
    """Sunset-style tile: small hexagons coloured from tiling noise through the
    light palette, softly blurred. Tiles seamlessly in both directions.

    Like Sunset Ambience, the same tile is used for the whole window and for the
    drifting strip on top, so the top and the sidebar are one texture.
    """
    radius = float(dx / np.sqrt(3))
    dy = 1.5 * radius
    w, h = int(round(cols * dx)), int(round(rows * dy))
    rng = np.random.default_rng(seed)
    noise = 0.75 * periodic_noise(w, h, 260, rng) + 0.25 * periodic_noise(w, h, 90, rng)
    # Rank-equalise so cool (teal/cyan) and warm (peach/orange/gold) cover about
    # the same area, like Sunset's coral/teal balance.
    noise = noise.ravel().argsort().argsort().reshape(noise.shape) / (noise.size - 1)
    # Piecewise-linear remap: the top `warm_share` of ranks land on the warm half
    # of the palette (>= WARM_START), the rest spread over the full cool half.
    cut = 1.0 - warm_share
    noise = np.where(noise < cut,
                     noise / cut * WARM_START,
                     WARM_START + (noise - cut) / warm_share * (1.0 - WARM_START))
    jitter = rng.normal(0, 0.035, (rows, cols))

    margin = int(4 * radius)                          # room for the blur to wrap
    canvas = Image.new("RGB", (w + 2 * margin, h + 2 * margin))
    draw = ImageDraw.Draw(canvas)
    corners = [(np.cos(np.pi / 6 + k * np.pi / 3), np.sin(np.pi / 6 + k * np.pi / 3)) for k in range(6)]
    for row in range(-4, rows + 5):
        for col in range(-4, cols + 5):
            cx = col * dx + (dx / 2 if row % 2 else 0)
            cy = row * dy
            r, c = row % rows, col % cols             # wrap: the tile repeats
            t = noise[int(cy) % h, int(cx) % w] + jitter[r, c]
            colour = tuple(int(v) for v in palette_map(np.array(np.clip(t, 0, 1)), palette))
            draw.polygon([(margin + cx + radius * x, margin + cy + radius * y) for x, y in corners],
                         fill=colour)
    canvas = canvas.filter(ImageFilter.GaussianBlur(radius * 0.7))
    tile = np.asarray(canvas, dtype=np.float64)[margin:margin + h, margin:margin + w]
    # Light: darkened slightly so white tab text stays readable on light orange.
    return tile * gain


def write_surface(tile: np.ndarray, backdrop: str, drift: str) -> None:
    """Save the static tile, and its own top rows as the drifting strip that
    fades into it (Sunset's setup: top and sidebar are one texture)."""
    Image.fromarray(np.clip(tile + 0.5, 0, 255).astype(np.uint8)).save(
        OUT / backdrop, "JPEG", quality=90, optimize=True, progressive=True
    )
    height = 130
    strip = tile[:height]
    alpha = bottom_fade(height, solid=70)[:, None, None] * 255.0
    rgba = np.concatenate([strip, np.broadcast_to(alpha, (height, strip.shape[1], 1))], axis=2)
    (OUT / drift).write_text(drift_svg(rgba, strip.shape[1] / SPEED_PX_PER_S), encoding="utf-8")


def build_light() -> None:
    # 57 x 34 hexagons of 34 px pitch: a 1938 x 1001 tile, close to Sunset's 1940.
    write_surface(hexagon_pattern(cols=57, rows=34, dx=34.0, seed=17), "backdrop.jpg", "drift.svg")


def build_dark() -> None:
    # Sunset Ambience look: same tile geometry, its palette, evenly mixed.
    tile = hexagon_pattern(cols=57, rows=34, dx=34.0, seed=29, warm_share=0.5,
                           palette=DARK_PALETTE, gain=1.0)
    write_surface(tile, "dark-backdrop.jpg", "dark-drift.svg")


def main() -> None:
    build_light()
    build_dark()
    for name in ("drift.svg", "backdrop.jpg", "dark-drift.svg", "dark-backdrop.jpg"):
        print(f"{name}: {(OUT / name).stat().st_size // 1024} KiB")


if __name__ == "__main__":
    main()
