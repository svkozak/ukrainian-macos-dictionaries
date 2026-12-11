# Українські словники для macOS 🇺🇦

Two free Ukrainian dictionaries for the built-in macOS **Dictionary** app and
**Look Up** (force click, or ⌃⌘D on a word in any app).

<p align="center"><img src="docs/dictionary.png" width="720" alt="«країна» in Вікісловник, macOS Dictionary app"></p>

| | Синоніми (укр.) | Вікісловник |
|---|---|---|
| What it is | Thesaurus | Explanatory dictionary |
| Entries | ~21,800 headwords | ~46,000 words |
| Content | Synonym groups with labels, «див.» links, extra synonyms from Wiktionary | Definitions, grammar, examples, synonyms and antonyms, phrases, proverbs, etymology, English meanings |
| Sources | LibreOffice thesaurus + Wiktionary | Ukrainian Wiktionary + English Wiktionary |

Both dictionaries find **inflected forms**: look up «котиками» and you get «котик»,
look up «сподіваннями» and you get «сподівання». The word forms come from
[dict_uk / ВЕСУМ](https://github.com/brown-uk/dict_uk).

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

## Українською

Два безкоштовні словники для вбудованого застосунку **«Словник»** і функції **«Знайти»**
(сильне натискання на слово або ⌃⌘D у будь-якому застосунку):

- **Синоніми (укр.)** — словник синонімів (~21 800 слів);
- **Вікісловник** — тлумачний словник (~46 000 слів).

Обидва знаходять і змінені форми слова: «котиками» → «котик».

### Встановлення через Термінал (найпростіше)

1. Відкрийте **Термінал**: натисніть ⌘Пробіл, введіть «Термінал» і натисніть Enter.
2. Скопіюйте цю команду, вставте її в Термінал (⌘V) і натисніть Enter:

   ```sh
   curl -fsSL https://raw.githubusercontent.com/svkozak/ukrainian-macos-dictionaries/main/install.sh | sh
   ```

3. Зачекайте, поки з’явиться ✅ Installed.

### Встановлення вручну

1. Завантажте `UkrainianDictionaries.zip` з
   [останнього релізу](https://github.com/svkozak/ukrainian-macos-dictionaries/releases/latest)
   і розпакуйте його.
2. У Finder виберіть **Перейти → Перейти до папки…** (⇧⌘G) і введіть `~/Library/Dictionaries`.
3. Перетягніть у цю папку `UkrainianThesaurus.dictionary` і `UkrainianWiktionary.dictionary`.
   Якщо там уже є словники з такими назвами, замініть їх.

### Увімкнення (лише один раз)

1. Відкрийте застосунок **«Словник»** → **Параметри…** (⌘,).
2. Поставте позначки біля **«Синоніми (укр.)»** і **«Вікісловник»**.
3. За бажанням перетягніть їх угору списку, щоб вони показувалися першими.
4. Якщо «Словник» був відкритий, закрийте його (⌘Q) і відкрийте знову.

### Оновлення і видалення

- **Оновити:** виконайте ту саму команду в Терміналі ще раз.
- **Видалити:** виконайте в Терміналі

  ```sh
  curl -fsSL https://raw.githubusercontent.com/svkozak/ukrainian-macos-dictionaries/main/install.sh | sh -s -- --remove
  ```

  або видаліть обидві теки `.dictionary` з `~/Library/Dictionaries`.

### Якщо щось не працює

- **Словника немає в Параметрах:** закрийте «Словник» (⌘Q) і відкрийте знову.
- **У Параметрах є, а у «Знайти» немає:** вийдіть із системи й увійдіть знову.
- **Словник, завантажений вручну, не відкривається:** виконайте в Терміналі
  `xattr -dr com.apple.quarantine ~/Library/Dictionaries/Ukrainian*.dictionary`

> **Зверніть увагу:** український Вікісловник ще невеликий, тому приблизно для половини слів
> у «Вікісловнику» є лише англійські тлумачення (наприклад, «натхне́ння — *inspiration*»).
> Бракує слова? Додайте його на [uk.wiktionary.org](https://uk.wiktionary.org), і воно
> з’явиться в наступному випуску 🙂

## Build it yourself

The dictionaries are built from open data with Python and Apple's Dictionary Development Kit.
Requirements, build steps and release notes are in [AGENTS.md](AGENTS.md).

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

## License

- **Scripts:** MIT, see [LICENSE](LICENSE).
- **Dictionaries:** GPLv3, see [LICENSE-DICTIONARIES.md](LICENSE-DICTIONARIES.md) for the
  sources, their authors and why the combination is allowed.

Big thanks to Andriy Rysin and the [BrUK](https://github.com/brown-uk) team, the
Wiktionary contributors, and [kaikki.org](https://kaikki.org). They did the hard part.
This repo only packs their work for macOS.
