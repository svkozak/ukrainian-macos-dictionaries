# AGENTS.md

Instructions for coding agents and for people who want to build the dictionaries themselves. `CLAUDE.md` is a symlink to this file.

## What this project is

Build scripts that turn open Ukrainian language data into two dictionaries for the
macOS Dictionary app and Look Up:

| Folder | Output | Display name | Built from |
|---|---|---|---|
| `uk-thesaurus/` | `UkrainianThesaurus.dictionary` | Синоніми (укр.) | LibreOffice th_uk_UA + Wiktionary synonyms |
| `uk-wikt/` | `UkrainianWiktionary.dictionary` | Вікісловник | Ukrainian Wiktionary dump + English Wiktionary (kaikki.org JSONL) |

Both use the dict_uk word forms (`src/uk_forms.txt`) to index inflected forms.

## Layout

```
Makefile               sources / all / install / dist / release / clean
install.sh             end-user installer (downloads the latest GitHub release)
scripts/
  fetch_sources.sh     downloads everything into src/ and writes src/SOURCES.txt
  fetch_forms.sh       Morfologik artifact → src/uk_forms.txt (needs Java 11+)
  morf2forms.py        decompiled Morfologik → lemma / indented-forms format
  lookup.swift         test lookups in an installed dictionary
uk-thesaurus/
  wikt_syn.py          both Wiktionaries → build/wikt_syn.json (synonyms)
  gen.py               th_uk_UA.dat + forms + wikt_syn.json → build/UkrainianThesaurus.xml
uk-wikt/
  wiktdict.py          ukwiktionary dump + forms + kaikki → build/UkrainianWiktionary.xml
*/…css, *.plist        dictionary style and bundle settings (@VERSION@ is filled in by make)
src/  build/  dist/    git-ignored (data ~500 MB, build output, release files)
```

## Build and test

Requirements:

- macOS with Python 3 (`brew install python`)
- Java 11+, only for the word forms (`brew install openjdk`)
- Apple's **Dictionary Development Kit**: download *Additional Tools for Xcode* from
  [developer.apple.com/download/all](https://developer.apple.com/download/all/)
  (free Apple ID) and copy `Utilities/Dictionary Development Kit` to `~/Applications/`.
  If the kit is in a different place, pass `DDK="/path/to/Dictionary Development Kit"` to make.

```sh
make sources        # only when you need fresh data (slow, ~500 MB)
make                # ~4 minutes for both
make install        # copies to ~/Library/Dictionaries
swift scripts/lookup.swift UkrainianWiktionary натхненням котиками держава
swift scripts/lookup.swift UkrainianThesaurus йти гарний
```

To work on one dictionary only, run `make` and `make install` inside its folder.
To check the XML without a full DDK build:
`python3 -c "import xml.etree.ElementTree as E; E.parse('uk-wikt/build/UkrainianWiktionary.xml')"`.

After a change, always:
1. rebuild, install, and test real lookups with `scripts/lookup.swift`
   (include an inflected form, for example «котиками», and a word with an old-style
   page header, for example «держава»);
2. compare the entry count printed by the script (`entries=...`) with the previous build.
   A big drop usually means a parser regression.

The user must restart Dictionary.app to see a new build.

## Dictionary format gotchas

- The XML uses Apple's `d:` namespace: `d:entry` (`id`, `d:title`), `d:index` (`d:value`,
  `d:title`). Links are `<a href="x-dictionary:r:<entry id>">`. Entry ids:
  `th#####` / `wk#####` (thesaurus), `w#####` (Wiktionary). The entry
  `front_back_matter` is the «Про словник» page; keep the credits in it.
- **The DDK compiler removes whitespace-only text between tags.** `<b>a</b> <i>b</i>`
  becomes `ab`. Make spacing with CSS margins, never with plain spaces between elements.
- Lookup matches the index exactly. Every inflected form must be in `d:index`. Euphony
  variants (і/й, у/в at the word start) are added on purpose.
- One invalid entry breaks the whole build. Keep the XML well-formed: escape text,
  quote attributes, and keep the existing fallback that strips markup when an entry
  does not parse.
- Stress marks (U+0301) are shown in headwords but removed for keys and matching
  (see `plain()` / `key()`).
- CSS uses `-apple-system-*` colors so dark mode works. `html.apple_client-panel` styles
  the Look Up popover.

## Wiktionary parsing notes

- Ukrainian pages use two header styles: `{{=uk=}}` and the old `= {{-uk-}} =`. Use
  `uk_section()` for both.
- `render()` in `wiktdict.py` stores finished HTML in `\x00N\x00` placeholders and
  resolves them with `finish()` in the same call. Don't render already-rendered HTML again.
- Unknown templates are dropped on purpose. Add support only for templates that carry
  meaning (labels, examples, `семантика`, `те саме`, …).
- From kaikki, skip pure inflection senses («genitive plural of …»), proper names and affixes.
- Labels are shown in Ukrainian (`TAGS`, `EN_TAGS`, `LABEL_RX`).

## Licensing rules (important)

The scripts are MIT. The built dictionaries are GPLv3 (see `LICENSE-DICTIONARIES.md`).
Before you add any data source, check that its license is compatible with GPLv3:

- ✅ OK: GPL, LGPL, MPL (via GPL option), CC BY, CC BY-SA 4.0, Apache 2.0, public domain.
- ❌ Never add: **dict_uk raw data** (`dict_corp_vis.txt` etc., CC BY-NC-SA). Use only the
  published Morfologik artifact (`morfologik-ukrainian-lt`, LGPL 2.1+).
- ❌ Never add copyrighted dictionaries: СУМ-11, СУМ-20, the Busel «Великий тлумачний
  словник» scans, or scraped sites.
- ❌ Never commit Apple's Dictionary Development Kit or any part of it.
- When you add a source, update `LICENSE-DICTIONARIES.md`, the README sources table and the
  `front_back_matter` credits in the generator scripts.

## Releases

`make release` fetches fresh sources, builds, runs `make dist` and creates GitHub release
`vYYYY.MM.DD` with `UkrainianDictionaries.zip` (both bundles + licenses + SOURCES.txt) and
the generated `*.xml.gz`. The installer uses the fixed asset name
`releases/latest/download/UkrainianDictionaries.zip`, so don't rename it.
Don't change the bundle ids (`io.github.svkozak.dict.uk.*`) or the bundle folder names:
users would end up with duplicate dictionaries.
Only publish a release when the maintainer asks for it.

## Style

- Python: standard library only, no dependencies. Run scripts with `python3 -I`.
- User-facing text in the dictionaries is Ukrainian. Code comments and docs are English.
- Keep README instructions short and simple; many readers are not developers.
