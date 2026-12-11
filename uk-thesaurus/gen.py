#!/usr/bin/env python3
"""Convert the LibreOffice Ukrainian thesaurus (MyThes .dat) into Apple Dictionary XML source.

Usage: gen.py th_uk_UA.dat dict_corp_vis.txt out_dir [wikt_syn.json]
"""
import re, sys, html, json
from collections import defaultdict
from pathlib import Path

th_path, forms_path, out = map(Path, sys.argv[1:4])
wikt = json.loads(Path(sys.argv[4]).read_text(encoding='utf-8')) if len(sys.argv) > 4 else {}
out.mkdir(parents=True, exist_ok=True)
esc = lambda s: html.escape(s, quote=True)
LABEL = re.compile(r'^\(([^()]*)\)\s*')

# ---------- 1. parse thesaurus ----------
entries = []          # [(headword, [(sense_label, [item,...]), ...])]
lines = [l for l in th_path.read_text(encoding='utf-8').splitlines()[1:] if l.strip()]
i = 0
while i < len(lines):
    head, n = lines[i].rsplit('|', 1)
    n = int(n); i += 1
    senses = []
    for line in lines[i:i + n]:
        label, *items = line.split('|')
        senses.append((label.strip(), [x.strip() for x in items if x.strip()]))
    i += n
    entries.append((head.strip(), senses))

def split_item(item):
    """'(розм.) (рідше) плести (нісенітницю)' -> (['розм.','рідше'], 'плести (нісенітницю)')"""
    labels = []
    while (m := LABEL.match(item)):
        labels.append(m.group(1)); item = item[m.end():]
    return labels, item.strip()

def base_word(term):
    """Index key for a term: drop trailing optional parts like '(язиком)'."""
    return re.sub(r'\s*\([^)]*\)', '', term).strip()

# merge duplicate headwords
merged, order = {}, []
for h, s in entries:
    if h not in merged: merged[h] = []; order.append(h)
    merged[h].extend(s)
ids = {h: f'th{n:05d}' for n, h in enumerate(order)}
# Wiktionary-only headwords get their own entries
for h in sorted(wikt):
    if h not in merged:
        merged[h] = []; ids[h] = f'wk{len(order):05d}'; order.append(h)
order.sort(key=lambda w: (w.lower(), w))

# words that only appear inside synonym lists -> entries that contain them
mentions = defaultdict(set)
for h in order:
    for _, items in merged[h]:
        for it in items:
            labels, term = split_item(it)
            if 'див.' in labels or 'пор.' in labels: continue
            w = base_word(term)
            if w and w != h and w not in merged: mentions[w].add(h)
for h, groups in wikt.items():
    for g in groups:
        for _, k, _ in g['words']:
            if k != h and k not in merged: mentions[k].add(h)

# ---------- 2. inflected forms from dict_uk ----------
wanted = set(merged) | set(mentions)
# euphony variants: іти/йти, учитися/вчитися, уже/вже ...
ALT = {'і': 'й', 'й': 'і', 'у': 'в', 'в': 'у'}
alts = {w: ALT[w[0]] + w[1:] for w in wanted if w and w[0] in ALT}
wanted |= set(alts.values())
wanted_lc = {w.lower(): w for w in wanted}
forms = defaultdict(set)
seen_lemmas = set()
cur = None
with forms_path.open(encoding='utf-8') as f:
    for line in f:
        if not line.strip(): continue
        word = line.split(None, 1)[0]
        if not line.startswith(' '):
            cur = word if word in wanted else wanted_lc.get(word.lower())
            if cur: seen_lemmas.add(cur)
        if cur and word != cur:
            forms[cur].add(word)
for w, a in alts.items():
    # only real words (present in dict_uk) that are not headwords themselves
    if a not in merged and (a in forms or a in seen_lemmas):
        forms[w] |= forms.get(a, set()) | {a}
print(f'headwords={len(order)} synonym-only words={len(mentions)} '
      f'with forms={len(forms)} forms={sum(map(len, forms.values()))}', file=sys.stderr)

# ---------- 3. render ----------
def link(word):
    if word in ids: return f'<a href="x-dictionary:r:{ids[word]}">{esc(word)}</a>'
    return esc(word)

def render_items(items, depth=0):
    syn, refs = [], []
    for it in items:
        labels, term = split_item(it)
        kind = 'див.' if 'див.' in labels else 'пор.' if 'пор.' in labels else None
        labels = [l for l in labels if l not in ('див.', 'пор.')]
        lab = ''.join(f'<span class="lbl">{esc(l)}</span> ' for l in labels)
        if kind:
            refs.append((kind, lab, base_word(term), term))
        else:
            t = re.sub(r'(\([^)]*\))', r'<span class="opt">\1</span>', esc(term))
            if syn and syn[-1][0] == lab: syn[-1][1].append(t)
            else: syn.append((lab, [t]))
    out = ''
    if syn:
        out += '<span class="syns">' + '; '.join(
            lab + ', '.join(f'<span class="syn">{t}</span>' for t in ts) for lab, ts in syn) + '</span>'
    for kind, lab, w, term in refs:
        out += f'<div class="ref"><span class="kw">{"див." if kind == "див." else "порівн."}</span> {lab}{link(w)}'
        # inline the target's synonyms for "див." so you don't have to click
        if kind == 'див.' and depth == 0 and w in merged:
            for sl, its in merged[w]:
                inner = render_items(its, depth=1)
                if inner: out += f'<div class="inl">{''.join(f'<span class="lbl">{esc(l)}</span> ' for l in split_item(sl)[0])}{inner}</div>'
        out += '</div>'
    return out

def render_wikt(h):
    """Wiktionary synonym groups, minus words the LibreOffice entry already lists."""
    have = {base_word(split_item(it)[1]) for _, items in merged[h] for it in items} | {h}
    rows = []
    for g in wikt.get(h, ()):
        ws = []
        for disp, k, labels in g['words']:
            if k in have: continue
            have.add(k)
            lab = ''.join(f'<span class="lbl">{esc(l)}</span> ' for l in labels)
            ws.append(f'<span class="syn">{lab}{link(k) if k in ids else esc(disp)}</span>')
        if not ws: continue
        gloss = g['gloss']
        if gloss:
            gloss = f'<span class="gl{" en" if g["src"] == "en" else ""}">{esc(gloss)}:</span> '
        rows.append(f'<div class="wrow">{gloss}{", ".join(ws)}</div>')
    if not rows: return ''
    title = 'Вікісловник' if merged[h] else ''
    return '<div class="wikt">' + (f'<div class="src">{title}</div>' if title else '') + ''.join(rows) + '</div>'

def index_tags(key, title, extra=()):
    vals = [key, *sorted(forms.get(key, ())), *extra]
    seen, out = set(), []
    for v in vals:
        if v and v not in seen:
            seen.add(v); out.append(f'<d:index d:value="{esc(v)}" d:title="{esc(title)}"/>')
    return out

parts = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<d:dictionary xmlns="http://www.w3.org/1999/xhtml" '
         'xmlns:d="http://www.apple.com/DTDs/DictionaryService-1.0.rng">']
# synonym-only words also index into each entry that lists them
reverse = defaultdict(list)
for w, hs in mentions.items():
    for h in hs:
        reverse[h].append(w)
for h in order:
    idx = index_tags(h, h)
    for w in sorted(reverse.get(h, ())):
        idx += index_tags(w, h)
    body = []
    senses = merged[h]
    for n, (label, items) in enumerate(senses, 1):
        num = f'<span class="num">{n}</span>' if len(senses) > 1 else ''
        lab = ''.join(f'<span class="lbl">{esc(l)}</span> ' for l in split_item(label)[0])
        body.append(f'<div class="sense">{num}{lab}{render_items(items)}</div>')
    parts.append(f'<d:entry id="{ids[h]}" d:title="{esc(h)}">' + ''.join(dict.fromkeys(idx)) +
                 f'<h1>{esc(h)}</h1>' + ''.join(body) + render_wikt(h) + '</d:entry>')

parts.append('<d:entry id="front_back_matter" d:title="Про словник"><h1>Словник синонімів української мови</h1>'
             '<p>Тезаурус української мови з проєкту LibreOffice (версія 1.6.0).</p>'
             '<p>Джерела: П. М. Деркач, «Короткий словник синонімів української мови» (1960); '
             'С. Караванський, «Пошук українського слова».</p>'
             '<p>© 2009, 2016 Андрій Рисін. Ліцензії: GPL, LGPL, MPL.</p>'
             '<p>Додаткові синоніми: Вікісловник (uk.wiktionary.org) та англійський Wiktionary '
             '(через kaikki.org / wiktextract), ліцензія CC BY-SA 4.0.</p>'
             '<p>Словоформи для пошуку: проєкт dict_uk / ВЕСУМ, команда БрУК (github.com/brown-uk/dict_uk), артефакт morfologik-ukrainian-lt, ліцензія LGPL 2.1+.</p>'
             '<p>Збірка словника: github.com/svkozak/ukrainian-macos-dictionaries, ліцензія GPLv3.</p></d:entry>')
parts.append('</d:dictionary>')
(out / 'UkrainianThesaurus.xml').write_text('\n'.join(parts), encoding='utf-8')
