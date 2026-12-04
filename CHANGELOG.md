# Changelog

## 1.10 — Tidelight, and a light mode that is light

- Renamed from Coral Drift to Tidelight: neither mode is mostly coral any more.
  The AMO address (`coral-drift`) stays the same.
- Light mode is now pastel: pale cyan with peach and orange in Docmine17's
  hues, with dark text and light toolbars. It was as dark as the
  dark mode before (both averaged about 40% brightness); now about 78%.
- Lighter animation: the hexagons drift at 70 px/s in small whole-pixel
  steps, 24 a second, and only a 56 px strip at the top moves (was 130).
  Firefox redraws an animated theme image on the CPU every time it changes,
  so this makes the theme lag much less. Kawarp-style colour blobs and a
  swirling sidebar were tried along the way and dropped: they made Firefox
  laggy.
- Finer colour mix: warm and cool hexagons mix in patches smaller than the
  sidebar, so it no longer turns into one big orange (or all-aqua) block.
  Light mode is cyan with soft peach and orange patches in broad zones, with
  no purple and no white.
- Dark mode keeps Sunset's colours, with the same finer mix, softer blending
  and lighter animation.

## 1.9 — balanced light, Sunset dark

- Light mode rebalanced: about a third of the hexagons are light orange /
  coral, the rest teal and cyan (1.8 was close to half and half).
- Dark mode now looks like Sunset Ambience: teal, purple and pink blurred
  hexagons over the whole window, built the same way as light mode (the
  drifting strip is cut from the tiling pattern, so top and sidebar are one
  texture). The pattern is generated from Sunset's colours; no Sunset artwork
  is included.

## 1.8 — Sunset-style light mode

- Light mode rebuilt like Sunset Ambience: vivid blurred hexagons in Docmine17's
  light orange / cyan palette fill the whole window behind the toolbar and
  vertical tabs, with a translucent toolbar and white text.
- Like Sunset, the drifting top strip is cut from the same seamlessly tiling
  hexagon pattern, so the toolbar and the sidebar are one texture instead of
  a cyan top over an orange side. No more washed-out pastel surface.

## 1.7 — one seamless surface

- Art covers the whole window (`backgrounds_area: window`), like Sunset
  Ambience; toolbar and vertical tabs share one surface with no CSS needed.
- Strips fade into a full-window backdrop: no hard line under the pinned tabs.
- Loop edges smoothed (no moving vertical line in dark mode).
- Continuous drift instead of 1 px steps.
- userChrome sidebar fix retired; `uninstall-userchrome.sh` removes it.

## 1.5 — smoother drift and vertical-tab colours

- Animation now advances in 1 px steps at roughly 43 fps instead of 2 px at
  22 fps, keeping the same 43 px/s speed and seamless loop.
- Light sidebar uses a soft teal-white (`#f7fbfa`) with teal highlights instead
  of the original flat white.
- Vivid variant remains available for a more transparent toolbar.
- Automatic dark mode and the vertical-tabs userChrome fix included.

## 1.4 — automatic dark mode

- Added `dark_theme`: light Coral Drift in light mode, dark sunset hexagons in
  system dark mode.
- Dark artwork derived from Docmine17's "[Blur] Blurred Hexagons" (CC BY 3.0),
  animated with the same drifting technique.
- Added sidebar colours and a userChrome vertical-tabs fix for current Firefox.

## 1.3 — Coral Drift

- Renamed from "[Blur][White] LightOrange & Cyan — Animated" to Coral Drift.
- Synced CREDITS to CC BY-SA 4.0 and changed the listing slug.

## 1.2 — first animated light build

- 2 px steps at ~22 fps, 43 px/s, 89 s loop.
- Original 3840x160 Docmine17 light strip, 1 px gradient, light icons.
