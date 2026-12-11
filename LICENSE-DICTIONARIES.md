# License of the built dictionaries

The dictionary files (`UkrainianThesaurus.dictionary`, `UkrainianWiktionary.dictionary`
and their XML sources) are released under the **GNU General Public License v3.0**
(see `COPYING`). They combine data from these sources:

| Source | Authors | License | Used in |
|---|---|---|---|
| [LibreOffice Ukrainian thesaurus](https://github.com/LibreOffice/dictionaries/tree/master/uk_UA) (th_uk_UA 1.6.0), based on П. М. Деркач, «Короткий словник синонімів української мови» (1960) and С. Караванський, «Пошук українського слова» | © 2009, 2016 Andriy Rysin | GPL / LGPL / MPL (tri-license) | Синоніми |
| [Ukrainian Wiktionary](https://uk.wiktionary.org) | Wiktionary contributors | CC BY-SA 4.0 | Синоніми, Вікісловник |
| [English Wiktionary](https://en.wiktionary.org), via [kaikki.org](https://kaikki.org) / [wiktextract](https://github.com/tatuylonen/wiktextract) | Wiktionary contributors; extraction by Tatu Ylonen | CC BY-SA 4.0 | Синоніми, Вікісловник |
| [dict_uk / ВЕСУМ](https://github.com/brown-uk/dict_uk) word forms, artifact `morfologik-ukrainian-lt` | BrUK team (Andriy Rysin et al.) | LGPL 2.1+ | search index of both |

## Why GPLv3

- The LibreOffice thesaurus is available under the GPL; we use it under GPLv3.
- LGPL 2.1+ allows relicensing under the GPL.
- CC BY-SA 4.0 is one-way compatible with GPLv3
  ([Creative Commons compatibility list](https://creativecommons.org/share-your-work/licensing-considerations/compatible-licenses/)).

The dict_uk word forms come from the published Morfologik artifact, not from the
`dict_uk` raw data (which is CC BY-NC-SA). Commercial use of the 6.8.x artifacts with
license and attribution was confirmed by the author in
[brown-uk/dict_uk#441](https://github.com/brown-uk/dict_uk/issues/441).

## What you must do when you share the dictionaries

Keep this file and `COPYING` next to them, keep the credits in the dictionary's
«Про словник» page, and share any changes under GPLv3.
