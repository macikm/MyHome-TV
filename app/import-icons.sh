#!/bin/sh
# Reads the Home Helper inventory through the already-authorized developer shell.
# Writes ONLY local-icons.js next to this script. No root, no network, no tokens.
set -eu
APP=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
TMP=$(mktemp "$APP/.local-icons.XXXXXX") || { echo "Nelze zapsat do adresare aplikace."; exit 1; }
LIST=$(mktemp) || { rm -f "$TMP"; exit 1; }
ICON=$(mktemp) || { rm -f "$TMP" "$LIST"; exit 1; }
trap 'rm -f "$TMP" "$LIST" "$ICON"' EXIT HUP INT TERM
SERVICE=luna://io.github.theogal.homehelper.settings.service
luna-send-pub -n 1 "$SERVICE/listApps" '{}' > "$LIST"
grep -q '"returnValue"[[:space:]]*:[[:space:]]*true' "$LIST" || { echo "Home Helper nevratil seznam."; exit 1; }
printf 'window.MYHOME_LOCAL_INVENTORY = {"list":' > "$TMP"
cat "$LIST" >> "$TMP"
printf ',"icons":{' >> "$TMP"
count=0
first=1
for name in $(grep -o 'icon-[0-9a-f]\{40\}' "$LIST" | sort -u | head -n 35); do
  luna-send-pub -n 1 "$SERVICE/icon" "{\"name\":\"$name\"}" > "$ICON" || continue
  grep -q '"returnValue"[[:space:]]*:[[:space:]]*true' "$ICON" || continue
  bytes=$(wc -c < "$ICON")
  if [ "$bytes" -gt 160100 ]; then continue; fi
  if [ "$first" -eq 0 ]; then printf ',' >> "$TMP"; fi
  first=0
  printf '"%s":' "$name" >> "$TMP"
  cat "$ICON" >> "$TMP"
  count=$((count+1))
done
printf '}};\n' >> "$TMP"
chmod 644 "$TMP"
mv -f "$TMP" "$APP/local-icons.js"
echo "Hotovo: $count ikon. Ukonci MyHome TV a spust ji znovu."
