# Українські словники для macOS 🇺🇦

Two free Ukrainian dictionaries for the built-in macOS **Dictionary** app and
**Look Up** (force click, or ⌃⌘D on a word in any app).

| | Синоніми (укр.) | Вікісловник |
|---|---|---|
| What it is | Thesaurus | Explanatory dictionary |
| Entries | ~21,800 headwords | ~46,000 words |
| Content | Synonym groups with labels, «див.» links, extra synonyms from Wiktionary | Definitions, grammar, examples, synonyms and antonyms, phrases, proverbs, etymology, English meanings |
| Sources | LibreOffice thesaurus + Wiktionary | Ukrainian Wiktionary + English Wiktionary |

Both dictionaries find **inflected forms**: look up «котиками» and you get «котик»,
look up «сподіваннями» and you get «сподівання». The word forms come from
[dict_uk / ВЕСУМ](https://github.com/brown-uk/dict_uk).

## Limitations

- **Some words have only English definitions.** Ukrainian Wiktionary is still small, so about
  half of the words in «Вікісловник» (~24,000) come from English Wiktionary. For these words
  you see the stress, part of speech and the meanings in English, for example
  «натхне́ння — *inspiration*». When Ukrainian Wiktionary adds an entry, a later release
  shows the Ukrainian definition first.
- **Some words are missing.** If neither Wiktionary has an entry, the word isn't there.
  You can fix that for everyone: add it to [uk.wiktionary.org](https://uk.wiktionary.org) 🙂
- **Entry quality varies.** Wiktionary is written by volunteers, so some entries are detailed
  and others have one short line.
- **The thesaurus is based on a 1960 dictionary.** Some synonyms sound dated, and newer words
  get synonyms only from Wiktionary.
- **Lookup uses known word forms.** Inflected forms work for words in dict_uk / ВЕСУМ.
  Rare or new words may be found only in their dictionary form.

## Install

**Option 1, Terminal (also updates):**

```sh
curl -fsSL https://raw.githubusercontent.com/svkozak/ukrainian-macos-dictionaries/main/install.sh | sh
```

**Option 2, by hand:**

1. Download `UkrainianDictionaries.zip` from the
   [latest release](https://github.com/svkozak/ukrainian-macos-dictionaries/releases/latest) and unzip it.
2. In Finder, choose **Go → Go to Folder…** (⇧⌘G) and enter `~/Library/Dictionaries`.
3. Drag `UkrainianThesaurus.dictionary` and `UkrainianWiktionary.dictionary` into that folder.
   If a dictionary with the same name exists, replace it.

**Then, one time only:** open **Dictionary.app → Settings…**, turn on
**Синоніми (укр.)** and **Вікісловник**, and drag them up the list if you want them first.
If Dictionary.app was open, quit it and open it again.

### Update

Run the Terminal command again, or repeat the manual steps with the new release.
New releases come out from time to time, when Wiktionary has grown enough to make it worth it.

### Remove

```sh
curl -fsSL https://raw.githubusercontent.com/svkozak/ukrainian-macos-dictionaries/main/install.sh | sh -s -- --remove
```

Or delete the two `.dictionary` folders from `~/Library/Dictionaries`.

### Troubleshooting

- **A dictionary is not in Settings.** Quit Dictionary.app completely (⌘Q) and open it again.
- **Settings shows it, but Look Up doesn't.** Log out and log in again.
- **A manually downloaded copy does not load.** Remove the download quarantine flag:
  `xattr -dr com.apple.quarantine ~/Library/Dictionaries/Ukrainian*.dictionary`

## Коротко українською

1. Відкрийте Термінал і виконайте команду з розділу **Install** (вона ж оновлює словники).
   Або завантажте `UkrainianDictionaries.zip` з
   [останнього релізу](https://github.com/svkozak/ukrainian-macos-dictionaries/releases/latest)
   і перетягніть обидві теки `.dictionary` у `~/Library/Dictionaries` (Finder → ⇧⌘G).
2. Відкрийте **Словник → Параметри…** і ввімкніть «Синоніми (укр.)» та «Вікісловник».
3. Готово! Шукайте слова в застосунку «Словник» або через «Знайти» (сильне натискання чи ⌃⌘D).

## Build it yourself

You need:

- macOS with Python 3 (`brew install python`)
- Java 11+, only for the word forms (`brew install openjdk`)
- Apple's **Dictionary Development Kit**: download *Additional Tools for Xcode* from
  [developer.apple.com/download/all](https://developer.apple.com/download/all/)
  (free Apple ID) and copy `Utilities/Dictionary Development Kit` to `~/Applications/`.
  The kit is Apple's, so it is not part of this repository.

```sh
make sources     # download the data into ./src (about 500 MB)
make             # build both dictionaries (a few minutes)
make install     # copy them to ~/Library/Dictionaries
```

If your kit is in a different place: `make DDK="/path/to/Dictionary Development Kit"`.

### Layout

```
scripts/        fetch_sources.sh, fetch_forms.sh (Morfologik → word forms), morf2forms.py, lookup.swift (test lookups)
uk-thesaurus/   gen.py (thesaurus XML), wikt_syn.py (synonyms from both Wiktionaries), CSS, plist
uk-wikt/        wiktdict.py (Wiktionary → dictionary XML), CSS, plist
install.sh      installer for end users
```

### Making a release

```sh
make release     # fresh sources → build → dist/ → gh release create vYYYY.MM.DD
```

The release contains `UkrainianDictionaries.zip` (both dictionaries + license files)
and the generated XML (`*.xml.gz`), which is the source form of the dictionaries.

## License

- **Scripts:** MIT, see [LICENSE](LICENSE).
- **Dictionaries:** GPLv3, see [LICENSE-DICTIONARIES.md](LICENSE-DICTIONARIES.md) for the
  sources, their authors and why the combination is allowed.

Big thanks to Andriy Rysin and the [BrUK](https://github.com/brown-uk) team, the
Wiktionary contributors, and [kaikki.org](https://kaikki.org). They did the hard part.
This repo only packs their work for macOS.
