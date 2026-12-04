# Tidelight

Tidelight (formerly Coral Drift) is an animated Firefox theme built on Docmine17's blurred-hexagon
artwork. The light toolbar strip drifts sideways using an SVG animation, with
the original colours and layout preserved.

The theme includes automatic dark mode: in dark system mode it switches to
a Sunset Ambience look (teal, purple and pink blurred hexagons), generated
from the same colours as Docmine17's "[Blur] Blurred Hexagons" and Sunset.

Since 1.8 both modes are built like Sunset Ambience: vivid blurred hexagons
(light: teal and cyan with light orange accents) cover the whole window, so the toolbar, pinned
tabs and vertical-tabs sidebar share one seamless animated surface. No userChrome.css is needed any more.

## Build

    python3 scripts/build.py

This packages `src/` into `dist/Tidelight.xpi`. To regenerate the images from
`assets/source/` (needs Pillow and numpy):

    python3 scripts/make_art.py

## Project layout

- `src/` — the theme (light + automatic dark, whole-window seamless surface)
- `scripts/make_art.py` — builds the strips and backdrop from the source art
- `uninstall-userchrome.sh` — removes the sidebar CSS older versions installed
- `assets/source/` — original Docmine17 artwork used to derive the strips
- `dist/` — built XPI

## Credits

- Light artwork: "[Blur][White] LightOrange & Cyan" by Docmine17, CC BY-SA 3.0.
- Dark colours: "[Blur] Blurred Hexagons" by Docmine17 (CC BY 3.0), as used in Sunset Ambience.
- Animation technique inspired by "Sunset Ambience (Animated)" by nhemauer.
  No artwork from that theme is included.

## License

The adaptation is licensed CC BY-SA 4.0. See `LICENSE` and `CREDITS.md`.


## Install

### From AMO

The theme is listed on AMO as **Tidelight** (URL slug unchanged from its old name, Coral Drift):
https://addons.mozilla.org/en-US/firefox/addon/coral-drift/

### Local XPI

Load `dist/Tidelight.xpi` temporarily via `about:debugging`, or install the signed 1.6 from AMO.

Don't overwrite a loaded XPI in place (e.g. with `cp`): Firefox reads images from
the file lazily and crashes when the file changed under it. `build.py` replaces it
atomically; after a rebuild click **Reload** in `about:debugging`.

### Upgrading from 1.4–1.6

Those versions shipped a userChrome.css sidebar fix. It now paints over the
theme, so remove it, then restart Firefox:

    ./uninstall-userchrome.sh "/path/to/Firefox/Profile"
