#!/bin/sh
# Install or update the Ukrainian dictionaries for macOS Dictionary.app.
#   sh install.sh            download the latest release and install it
#   sh install.sh --remove   remove the dictionaries
set -e
REPO=svkozak/ukrainian-macos-dictionaries
DEST="$HOME/Library/Dictionaries"

if [ "$1" = "--remove" ]; then
  rm -rf "$HOME/Library/Dictionaries/UkrainianThesaurus.dictionary"
  rm -rf "$HOME/Library/Dictionaries/UkrainianWiktionary.dictionary"
  echo "Removed. Restart Dictionary.app."
  exit 0
fi

T=$(mktemp -d)
trap 'rm -rf "$T"' EXIT
echo "Downloading the latest release…"
URL=${URL:-https://github.com/$REPO/releases/latest/download/UkrainianDictionaries.zip}
curl -fL --progress-bar -o "$T/d.zip" "$URL"
ditto -x -k "$T/d.zip" "$T"
mkdir -p "$DEST"
for n in UkrainianThesaurus UkrainianWiktionary; do
  rm -rf "$HOME/Library/Dictionaries/$n.dictionary"
  ditto "$T/UkrainianDictionaries/$n.dictionary" "$DEST/$n.dictionary"
  xattr -dr com.apple.quarantine "$DEST/$n.dictionary" 2>/dev/null || true
done
touch "$DEST"
osascript -e 'quit app "Dictionary"' 2>/dev/null || true

echo
echo "✅ Installed ($(sed -n 1p "$T/UkrainianDictionaries/SOURCES.txt"))"
echo "   • Синоніми (укр.)"
echo "   • Вікісловник"
echo
echo "First time? Open Dictionary.app → Settings… and turn both on."
