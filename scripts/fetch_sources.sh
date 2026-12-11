#!/bin/sh
# Download all source data into ./src (about 500 MB on disk).
# Word forms need Java 11+ (see scripts/fetch_forms.sh).
set -e
cd "$(dirname "$0")/.."
mkdir -p src
get() { echo "→ $2"; curl -fL --progress-bar -o "src/$2.part" "$1" && mv "src/$2.part" "src/$2"; }

LO=https://raw.githubusercontent.com/LibreOffice/dictionaries/master/uk_UA
get "$LO/th_uk_UA.dat"         th_uk_UA.dat
get "$LO/README_th_uk_UA.txt"  README_th_uk_UA.txt
get https://dumps.wikimedia.org/ukwiktionary/latest/ukwiktionary-latest-pages-articles.xml.bz2 ukwiktionary.xml.bz2
get https://kaikki.org/dictionary/Ukrainian/kaikki.org-dictionary-Ukrainian.jsonl kaikki-Ukrainian.jsonl

# Word forms change rarely and need Java, so they are only fetched once (FORMS=1 to refresh).
if [ -s src/uk_forms.txt ] && [ "${FORMS:-}" != 1 ]; then
  echo "→ src/uk_forms.txt exists, skipping (FORMS=1 to refresh)"
else
  sh scripts/fetch_forms.sh
fi

{ echo "Data downloaded: $(date -u +%Y-%m-%d)"
  echo "LibreOffice thesaurus: $(head -1 src/README_th_uk_UA.txt)"
  echo "Ukrainian Wiktionary: dumps.wikimedia.org ukwiktionary-latest-pages-articles"
  echo "English Wiktionary: kaikki.org Ukrainian extract (wiktextract)"
  echo "Word forms: dict_uk morfologik-ukrainian-lt $(cat src/uk_forms.VERSION)"
} > src/SOURCES.txt
cat src/SOURCES.txt
