#!/bin/sh
# Download dict_uk word forms in Morfologik format (LGPL 2.1+) and convert them to src/uk_forms.txt.
# Needs Java 11+ (JAVA=/path/to/java to override).
set -e
VER=${VER:-6.8.6}
JAVA=${JAVA:-java}
cd "$(dirname "$0")/.."
T=$(mktemp -d); trap 'rm -rf "$T"' EXIT
M=https://repo1.maven.org/maven2
curl -sfL -o "$T/lt.jar" "$M/ua/net/nlp/morfologik-ukrainian-lt/$VER/morfologik-ukrainian-lt-$VER.jar"
for a in morfologik-tools morfologik-fsa morfologik-fsa-builders morfologik-stemming; do
  curl -sfL -o "$T/$a.jar" "$M/org/carrot2/$a/2.1.9/$a-2.1.9.jar"
done
curl -sfL -o "$T/jcommander.jar" "$M/com/beust/jcommander/1.78/jcommander-1.78.jar"
curl -sfL -o "$T/hppc.jar" "$M/com/carrotsearch/hppc/0.8.1/hppc-0.8.1.jar"
(cd "$T" && unzip -q lt.jar 'org/languagetool/resource/uk/ukrainian.*')
"$JAVA" -cp "$T/*" morfologik.tools.Launcher dict_decompile \
  -i "$T/org/languagetool/resource/uk/ukrainian.dict" -o "$T/ukrainian.txt" --overwrite
mkdir -p src
python3 -I scripts/morf2forms.py "$T/ukrainian.txt" src/uk_forms.txt
echo "$VER" > src/uk_forms.VERSION
echo "OK: src/uk_forms.txt (dict_uk $VER, morfologik-ukrainian-lt, LGPL 2.1+)"
