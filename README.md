# Coral Drift

Coral Drift is an animated Firefox theme built on Docmine17's blurred-hexagon
artwork. The light toolbar strip drifts sideways using an SVG animation, with
the original colours and layout preserved.

The theme includes automatic dark mode: in dark system mode it switches to
a dark variant built from Docmine17's original "[Blur] Blurred Hexagons"
artwork. The drift runs at 1 px steps (~43 fps) with the same 43 px/s speed. One theme now uses the 66% toolbar (formerly vivid). In light mode the vertical-tabs sidebar has a soft animated coral/cyan/lavender gradient; in dark mode the pattern is scaled to cover the window, so it is smooth like Sunset Ambience. A vertical-tabs userChrome fix is included.

## Build

    python3 scripts/build.py

This packages `src/` into `dist/Coral-Drift.xpi`.

## Project layout

- `src/` — the single 1.6 theme (light + automatic dark, smooth 1 px drift, 66% toolbar)
- `userchrome/` + `install-userchrome.sh` — permanent light-mode install with
  the vertical-tabs sidebar fix
- `assets/source/` — original Docmine17 artwork used to derive the strips
- `dist/` — built 1.6 XPI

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

Load `dist/Coral-Drift.xpi` temporarily via `about:debugging`, or install the signed 1.6 from AMO.

### Permanent no-signing install

This is the light-mode-only sidebar fix: it adds the animated coral/cyan/lavender
vertical-tabs sidebar and scopes everything to `prefers-color-scheme: light`, so
the 1.6 theme's dark variant is untouched in dark mode:

    ./install-userchrome.sh

Restart Firefox, then use Coral Drift 1.6 for the animated light/dark theme.
Use `./uninstall-userchrome.sh` to remove the sidebar fix.
