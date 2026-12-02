#!/bin/bash
# Removes the animated toolbar installed by install-userchrome.sh.
set -euo pipefail

ORIGINAL_THEME_ID="{7fcfc4a5-e918-4286-b0a8-d7564a68719c}"
PROFILE="${1:-}"

if [ -z "$PROFILE" ]; then
  FF_DIR="$HOME/Library/Application Support/Firefox"
  for p in "$FF_DIR"/Profiles/*; do
    [ -d "$p" ] || continue
    if grep -q "extensions.activeThemeID\", \"$ORIGINAL_THEME_ID\"" "$p/prefs.js" 2>/dev/null; then
      PROFILE="$p"
      break
    fi
  done
  if [ -z "$PROFILE" ]; then
    echo "Could not find the Firefox profile automatically." >&2
    echo "Usage: $0 \"/path/to/Firefox/Profile\"" >&2
    exit 1
  fi
fi

PROFILE="${PROFILE%/}"
CHROME_DIR="$PROFILE/chrome"

if [ -f "$CHROME_DIR/userChrome.css" ]; then
  STAMP="$(date +%Y%m%d-%H%M%S)"
  cp -p "$CHROME_DIR/userChrome.css" "$CHROME_DIR/userChrome.css.bak-$STAMP"
  python3 - "$CHROME_DIR" "$STAMP" <<'PY'
import pathlib
import re
import sys

chrome = pathlib.Path(sys.argv[1])
start = "/* >>> LightOrange & Cyan animated toolbar >>> */"
end = "/* <<< LightOrange & Cyan animated toolbar <<< */"
sidebar_start = "/* >>> Coral Drift vertical tabs fix >>> */"
sidebar_end = "/* <<< Coral Drift vertical tabs fix <<< */"
combined_start = "/* >>> Coral Drift light mode (animation + sidebar) >>> */"
combined_end = "/* <<< Coral Drift light mode (animation + sidebar) <<< */"
light_start = "/* >>> Coral Drift light-mode sidebar >>> */"
light_end = "/* <<< Coral Drift light-mode sidebar <<< */"
css = chrome / "userChrome.css"
old = css.read_text(encoding="utf-8")
for s, e in [
    (start, end),
    (sidebar_start, sidebar_end),
    (combined_start, combined_end),
    (light_start, light_end),
]:
    old = re.sub(re.escape(s) + r".*?" + re.escape(e) + r"\n?", "", old, flags=re.S)
old = old.strip()
css.write_text(old + ("\n" if old else ""), encoding="utf-8")
print(f"Backup: {chrome}/userChrome.css.bak-{sys.argv[2]}")
PY
fi

rm -f "$CHROME_DIR/drift.svg" "$CHROME_DIR/1.png"

echo "Removed the animated toolbar from:"
echo "  $PROFILE"
echo
echo "The toolkit.legacyUserProfileCustomizations.stylesheets pref is still enabled."
echo "That is harmless if you have no other userChrome.css tweaks. If you want it off,"
echo "set it to false in about:config or remove the line from user.js."
echo
if pgrep -f "/Firefox.app/Contents/MacOS/firefox" >/dev/null 2>&1; then
  echo "Quit Firefox completely, then reopen it."
else
  echo "Start Firefox to see the original static theme again."
fi
