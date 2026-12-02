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
start = "/* >>> Coral Drift light-mode sidebar >>> */"
end = "/* <<< Coral Drift light-mode sidebar <<< */"
block = f"""{start}
@media (prefers-color-scheme: light) {{
  :root {{
    --sidebar-text-color: #122221 !important;
    --lwt-sidebar-text-color: #122221 !important;
    --lwt-sidebar-background-color: #f7fbfa !important;
    --lwt-sidebar-border-color: rgba(20, 80, 80, 0.12) !important;
    --lwt-sidebar-highlight-background-color: rgba(20, 140, 140, 0.14) !important;
    --lwt-sidebar-highlight-text-color: #0a2828 !important;
    --lwt-text-color: #122221 !important;
  }}
  #sidebar-container {{
    background-color: #f7fbfa !important;
    background-image: linear-gradient(155deg, #ffd2bb 0%, #f3d4ef 32%, #c9f5ef 68%, #c4edfc 100%) !important;
    background-size: 160% 160% !important;
    animation: coral-drift-sidebar 32s ease-in-out infinite !important;
  }}
  sidebar-main,
  #vertical-tabs,
  #tabbrowser-tabs,
  #tabbrowser-arrowscrollbox,
  #pinned-tabs-container {{
    background: transparent !important;
    background-image: none !important;
  }}
  #vertical-pinned-tabs-splitter {{
    background: transparent !important;
    border: 0 !important;
  }}
}}
@media (prefers-color-scheme: dark) {{
  #sidebar-container {{
    background-color: #202022 !important;
    background-image:
      radial-gradient(ellipse 120% 80% at 10% 0%, rgba(214, 98, 122, 0.35) 0%, rgba(214, 98, 122, 0) 60%),
      radial-gradient(ellipse 120% 80% at 90% 45%, rgba(31, 150, 150, 0.28) 0%, rgba(31, 150, 150, 0) 60%),
      linear-gradient(160deg, #2c1f2a 0%, #242431 45%, #1e2d2f 100%) !important;
    background-size: 160% 160% !important;
    animation: coral-drift-sidebar 32s ease-in-out infinite !important;
  }}
  sidebar-main,
  #vertical-tabs,
  #tabbrowser-tabs,
  #tabbrowser-arrowscrollbox,
  #pinned-tabs-container {{
    background: transparent !important;
    background-image: none !important;
  }}
  #vertical-pinned-tabs-splitter {{
    background: transparent !important;
    border: 0 !important;
  }}
}}
@keyframes coral-drift-sidebar {{
  0% {{ background-position: 0% 50%; }}
  50% {{ background-position: 100% 50%; }}
  100% {{ background-position: 0% 50%; }}
}}
{end}
"""
css = chrome / "userChrome.css"
old = css.read_text(encoding="utf-8") if css.exists() else ""
markers = [
    (start, end),
    ("/* >>> Coral Drift light mode (animation + sidebar) >>> */", "/* <<< Coral Drift light mode (animation + sidebar) <<< */"),
    ("/* >>> LightOrange & Cyan animated toolbar >>> */", "/* <<< LightOrange & Cyan animated toolbar <<< */"),
    ("/* >>> Coral Drift vertical tabs fix >>> */", "/* <<< Coral Drift vertical tabs fix <<< */"),
]
for s, e in markers:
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
  echo "Active theme: Docmine17's original LightOrange & Cyan. The CSS adds the sidebar fix only."
else
  echo "Note: the CSS only adds the light-mode vertical-tabs sidebar fix."
  echo "The Coral Drift theme supplies the animated light/dark artwork itself."
  echo "Activate Coral Drift 1.5/1.6 for the full theme."
fi
echo
if pgrep -f "/Firefox.app/Contents/MacOS/firefox" >/dev/null 2>&1; then
  echo "Firefox is running. Quit Firefox completely, then reopen it."
else
  echo "Start Firefox to load the animated toolbar."
fi
echo
echo "The strip uses Docmine17's original 3840x160 artwork. No colours or layout changed."
