#!/usr/bin/env python3
"""Extract Ukrainian synonym groups from Wiktionary.

Usage: wikt_syn.py ukwiktionary-pages-articles.xml.bz2 kaikki-Ukrainian.jsonl out.json
Output: {headword: [{"src": "uk"|"en", "gloss": str, "words": [[display, key, [labels]], ...]}, ...]}
"""
import bz2, json, re, sys, unicodedata
import xml.etree.ElementTree as ET
from collections import defaultdict

uk_dump, en_jsonl, out_path = sys.argv[1:4]
UKR = re.compile(r"^[А-ЩЬЮЯҐЄІЇа-щьюяґєії'’ʼ\- ]+$")
TAGS = {'rare': 'рідк.', 'dialectal': 'діал.', 'colloquial': 'розм.', 'informal': 'розм.', 'figuratively': 'перен.',
        'dated': 'застар.', 'obsolete': 'заст.', 'archaic': 'арх.', 'derogatory': 'знев.', 'slang': 'сленг',
        'vulgar': 'вульг.', 'offensive': 'образл.', 'euphemistic': 'евфем.', 'Internet': 'інтернет.',
        'neologism': 'неол.', 'endearing': 'пестл.', 'literary': 'книжн.', 'poetic': 'поет.', 'diminutive': 'зменш.',
        'augmentative': 'збільш.', 'historical': 'іст.', 'uncommon': 'рідк.', 'humorous': 'жарт.',
        'perfective': 'док.', 'imperfective': 'недок.'}

def key(w):
    """Strip stress marks; normalize apostrophes."""
    w = ''.join(c for c in unicodedata.normalize('NFD', w) if c not in '́̀')
    return unicodedata.normalize('NFC', w).replace('’', "'").replace('ʼ', "'").strip()

def ok(w):
    k = key(w)
    return 1 < len(k) <= 40 and UKR.match(k) and len(k.split()) <= 4

groups = defaultdict(list)

# ---------- English Wiktionary (kaikki) ----------
for line in open(en_jsonl, encoding='utf-8'):
    o = json.loads(line)
    if o.get('lang_code') != 'uk': continue
    head = key(o['word'])
    if not ok(head): continue
    buckets = defaultdict(list)
    for s in [None] + o.get('senses', []):
        src = o if s is None else s
        gloss = '' if s is None else (s.get('glosses') or [''])[-1]
        for x in src.get('synonyms', []):
            w = x.get('word', '')
            if not ok(w) or key(w) == head: continue
            labels = [TAGS[t] for t in x.get('tags', []) if t in TAGS]
            buckets[x.get('sense') or gloss].append([unicodedata.normalize('NFC', w), key(w), labels])
    for gloss, ws in buckets.items():
        groups[head].append({'src': 'en', 'gloss': gloss, 'words': ws})

# ---------- Ukrainian Wiktionary (raw dump) ----------
def uk_section(txt):
    """Ukrainian part of a page; handles both '{{=uk=}}' and the older '= {{-uk-}} =' headers."""
    txt = re.sub(r'^=+\s*\{\{-uk-\}\}\s*=+\s*$', '{{=uk=}}', txt, flags=re.M)
    if '{{=uk=}}' not in txt: return None
    sec = txt.split('{{=uk=}}', 1)[1]
    return re.split(r'\{\{=|^=+\s*\{\{-[a-z-]+-\}\}\s*=+\s*$', sec, maxsplit=1, flags=re.M)[0]

LINK = re.compile(r'\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|[^\]]*)?\]\]')
def clean_def(t):
    for _ in range(4): t = re.sub(r'\{\{[^{}]*\}\}', '', t)
    t = re.sub(r'\[\[(?:[^\]|]*\|)?([^\]]*)\]\]', r'\1', t)
    t = re.sub(r"<[^>]+>|'''?|&nbsp;", ' ', t)
    return re.sub(r'\s+', ' ', t).strip(' #:;.,—-')

def syn_words(t):
    if not t or t.strip() in ('—', '-', '–'): return []
    ws = LINK.findall(t) or re.split(r'[,;]', re.sub(r'\{\{[^{}]*\}\}|\([^)]*\)', '', t))
    return [w.strip() for w in ws if ok(w.strip())]

for ev, el in ET.iterparse(bz2.open(uk_dump)):
    if not el.tag.endswith('}page'): continue
    title = el.findtext('{*}title'); ns = el.findtext('{*}ns'); txt = el.findtext('{*}revision/{*}text') or ''
    el.clear()
    if ns != '0': continue
    head = key(title)
    if not ok(head): continue
    sec = uk_section(txt)
    if sec is None: continue
    m = re.search(r'=+\s*Значення\s*=+(.*?)(?=\n=|\Z)', sec, re.S)
    defs = [l for l in (m.group(1) if m else '').splitlines() if re.match(r'#[^#:*]', l)]
    per_sense = defaultdict(list)
    for i, d in enumerate(defs):
        sm = re.search(r'синоніми\s*=([^|}]*(?:\[\[[^\]]*\]\][^|}]*)*)', d)
        if sm: per_sense[i] += syn_words(sm.group(1))
    sm = re.search(r'=+\s*Синоніми\s*=+(.*?)(?=\n=|\Z)', sec, re.S)
    if sm:
        lines = [l for l in sm.group(1).splitlines() if l.startswith('#') or l.startswith('*')]
        for i, l in enumerate(lines):
            per_sense[i if len(lines) == len(defs) else -1] += syn_words(l.lstrip('#*:'))
    for i, ws in sorted(per_sense.items()):
        ws = list(dict.fromkeys(w for w in ws if key(w) != head))
        if not ws: continue
        gloss = clean_def(defs[i]) if 0 <= i < len(defs) and len(defs) > 1 else ''
        groups[head].append({'src': 'uk', 'gloss': gloss[:90], 'words': [[w, key(w), []] for w in ws]})

json.dump(groups, open(out_path, 'w', encoding='utf-8'), ensure_ascii=False)
srcs = defaultdict(int)
for gs in groups.values():
    for g in gs: srcs[g['src']] += len(g['words'])
print(f'headwords with wiki synonyms={len(groups)} pairs={dict(srcs)}', file=sys.stderr)
for h in ('гарний', 'балакун', 'дівчина', 'комп\'ютер', 'кохання'):
    print(h, '→', [(g['src'], g['gloss'][:40], [w[0] for w in g['words']]) for g in groups.get(h, [])], file=sys.stderr)
