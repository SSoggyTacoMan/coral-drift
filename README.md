# Coral Drift

Coral Drift is an animated Firefox theme built on Docmine17's blurred-hexagon
artwork. The light toolbar strip drifts sideways using an SVG animation, with
the original colours and layout preserved.

The theme includes automatic dark mode: in dark system mode it switches to
a dark variant built from Docmine17's original "[Blur] Blurred Hexagons"
artwork. The drift now runs at 1 px steps (~43 fps) with the same 43 px/s speed, and the light sidebar uses a soft teal-white with teal highlights. A vertical-tabs userChrome fix is included.

## Build

    python3 scripts/build.py

This packages `src/` into `dist/Coral-Drift.xpi` and builds the vivid variant
from `src/` plus `variants/vivid/manifest.json`.

## Project layout

- `src/` — default theme (light + automatic dark, smooth 1 px drift)
- `variants/vivid/` — vivid manifest (66% toolbar overlay)
- `userchrome/` + `install-userchrome.sh` — permanent light-mode install with
  the vertical-tabs sidebar fix
- `assets/source/` — original Docmine17 artwork used to derive the strips
- `dist/` — built 1.5 XPIs

## Credits

- Light artwork: "[Blur][White] LightOrange & Cyan" by Docmine17, CC BY-SA 3.0.
- Dark artwork: "[Blur] Blurred Hexagons" by Docmine17, CC BY 3.0.
- Animation technique inspired by "Sunset Ambience (Animated)" by nhemauer.
  No artwork from that theme is included.

## License

The adaptation is licensed CC BY-SA 4.0. See `LICENSE` and `CREDITS.md`.


## Install

### From AMO

The theme is submitted as **Coral Drift**:
https://addons.mozilla.org/en-US/firefox/addon/coral-drift/

### Local XPI

Load `dist/Coral-Drift.xpi` temporarily via `about:debugging`, or sign it on AMO.

### Permanent no-signing install

This is the light-mode-only setup: it swaps the background image of Docmine17's
original light theme, tints the vertical-tabs sidebar, and scopes all overrides
to `prefers-color-scheme: light` so the 1.5 theme's dark variant is not
overridden in dark mode:

    ./install-userchrome.sh

Then activate the original "[Blur][White] LightOrange & Cyan" theme and restart
Firefox. Use `./uninstall-userchrome.sh` to remove it.
