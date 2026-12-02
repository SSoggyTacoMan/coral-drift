#!/bin/bash
# Installs the animated LightOrange & Cyan toolbar via userChrome.css.
# No add-on signing required. Works with Docmine17's original light theme.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ORIGINAL_THEME_ID="{7fcfc4a5-e918-4286-b0a8-d7564a68719c}"
PROFILE="${1:-}"

if [ -z "$PROFILE" ]; then
  FF_DIR="$HOME/Library/Application Support/Firefox"
  if [ ! -d "$FF_DIR/Profiles" ]; then
    echo "Firefox profiles not found under: $FF_DIR/Profiles" >&2
    exit 1
  fi

  # Prefer the profile that currently has Docmine17's original light theme active.
  for p in "$FF_DIR"/Profiles/*; do
    [ -d "$p" ] || continue
    if grep -q "extensions.activeThemeID\", \"$ORIGINAL_THEME_ID\"" "$p/prefs.js" 2>/dev/null; then
      PROFILE="$p"
      break
    fi
  done

  # Fallback: the profile with the most recently written prefs.js.
  if [ -z "$PROFILE" ]; then
    newest_m=0
    newest_f=""
    for f in "$FF_DIR"/Profiles/*/prefs.js; do
      [ -f "$f" ] || continue
      m="$(stat -f %m "$f" 2>/dev/null || echo 0)"
      if [ "$m" -gt "$newest_m" ]; then
        newest_m="$m"
        newest_f="$f"
      fi
    done
    if [ -n "$newest_f" ]; then
      PROFILE="$(dirname "$newest_f")"
    fi
  fi
fi

PROFILE="${PROFILE%/}"
if [ -z "$PROFILE" ] || [ ! -d "$PROFILE" ]; then
  echo "Could not find a Firefox profile." >&2
  echo "Usage: $0 [\"/path/to/Firefox/Profile\"]" >&2
  exit 1
fi

CHROME_DIR="$PROFILE/chrome"
mkdir -p "$CHROME_DIR"
STAMP="$(date +%Y%m%d-%H%M%S)"
BACKUPS=""

if [ -f "$CHROME_DIR/userChrome.css" ]; then
  cp -p "$CHROME_DIR/userChrome.css" "$CHROME_DIR/userChrome.css.bak-$STAMP"
  BACKUPS="${BACKUPS}  $CHROME_DIR/userChrome.css.bak-$STAMP
"
fi
if [ -f "$PROFILE/user.js" ]; then
  cp -p "$PROFILE/user.js" "$PROFILE/user.js.bak-$STAMP"
  BACKUPS="${BACKUPS}  $PROFILE/user.js.bak-$STAMP
"
fi
for asset in drift.svg 1.png; do
  if [ -f "$CHROME_DIR/$asset" ]; then
    cp -p "$CHROME_DIR/$asset" "$CHROME_DIR/$asset.bak-$STAMP"
    BACKUPS="${BACKUPS}  $CHROME_DIR/$asset.bak-$STAMP
"
  fi
done

cp "$SCRIPT_DIR/userchrome/drift.svg" "$CHROME_DIR/drift.svg"
cp "$SCRIPT_DIR/userchrome/1.png" "$CHROME_DIR/1.png"

python3 - "$CHROME_DIR" <<'PY'
import pathlib
import re
import sys

chrome = pathlib.Path(sys.argv[1])
svg = (chrome / "drift.svg").as_uri()
png = (chrome / "1.png").as_uri()
start = "/* >>> Coral Drift light mode (animation + sidebar) >>> */"
end = "/* <<< Coral Drift light mode (animation + sidebar) <<< */"
block = f"""{start}
@media (prefers-color-scheme: light) {{
  :root {{
    --lwt-additional-images: url("{svg}"), url("{png}") !important;
    --lwt-background-tiling: repeat-x, repeat !important;
    --lwt-background-alignment: right top, right top !important;
    --sidebar-text-color: #122221 !important;
    --lwt-sidebar-text-color: #122221 !important;
    --lwt-sidebar-background-color: #f7fbfa !important;
    --lwt-sidebar-border-color: rgba(20, 80, 80, 0.12) !important;
    --lwt-sidebar-highlight-background-color: rgba(20, 140, 140, 0.14) !important;
    --lwt-sidebar-highlight-text-color: #0a2828 !important;
    --lwt-text-color: #122221 !important;
  }}
  #sidebar-container,
  sidebar-main,
  #vertical-tabs {{
    background-color: #f7fbfa !important;
  }}
}}
{end}
"""
css = chrome / "userChrome.css"
old = css.read_text(encoding="utf-8") if css.exists() else ""
old_image_start = "/* >>> LightOrange & Cyan animated toolbar >>> */"
old_image_end = "/* <<< LightOrange & Cyan animated toolbar <<< */"
old_sidebar_start = "/* >>> Coral Drift vertical tabs fix >>> */"
old_sidebar_end = "/* <<< Coral Drift vertical tabs fix <<< */"
for s, e in [
    (start, end),
    (old_image_start, old_image_end),
    (old_sidebar_start, old_sidebar_end),
]:
    old = re.sub(re.escape(s) + r".*?" + re.escape(e) + r"\n?", "", old, flags=re.S)
css.write_text(old.rstrip() + ("\n\n" if old.strip() else "") + block, encoding="utf-8")
PY

python3 - "$PROFILE" <<'PY'
import pathlib
import sys

p = pathlib.Path(sys.argv[1]) / "user.js"
pref = 'user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);'
old = p.read_text(encoding="utf-8") if p.exists() else ""
keep = [
    line
    for line in old.splitlines()
    if "toolkit.legacyUserProfileCustomizations.stylesheets" not in line
    and line.strip() != "// LightOrange & Cyan animated toolbar"
]
text = "\n".join(keep).rstrip()
text += ("\n" if text else "") + "// LightOrange & Cyan animated toolbar\n" + pref + "\n"
p.write_text(text, encoding="utf-8")
PY

echo "Installed the animated toolbar into:"
echo "  $PROFILE"
echo
if [ -n "$BACKUPS" ]; then
  echo "Backups:"
  printf "%s" "$BACKUPS"
  echo
fi

if grep -q "extensions.activeThemeID\", \"$ORIGINAL_THEME_ID\"" "$PROFILE/prefs.js" 2>/dev/null; then
  echo "Active theme: Docmine17's original LightOrange & Cyan. Good."
else
  echo "Warning: the original LightOrange & Cyan theme does not appear to be active."
  echo "The CSS will still force the animated light strip, but its colours come from"
  echo "whichever theme is active. Activate the original light theme for the exact look."
fi
echo
if pgrep -f "/Firefox.app/Contents/MacOS/firefox" >/dev/null 2>&1; then
  echo "Firefox is running. Quit Firefox completely, then reopen it."
else
  echo "Start Firefox to load the animated toolbar."
fi
echo
echo "The strip uses Docmine17's original 3840x160 artwork. No colours or layout changed."
