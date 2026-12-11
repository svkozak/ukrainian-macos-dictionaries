#!/usr/bin/env python3
"""Convert Ukrainian Wiktionary (uk.wiktionary.org dump) into Apple Dictionary XML source.

Usage: wiktdict.py ukwiktionary-pages-articles.xml.bz2 uk_forms.txt out_dir [kaikki-Ukrainian.jsonl]
"""
import bz2, html, json, re, sys, unicodedata
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

dump, forms_path, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
en_path = Path(sys.argv[4]) if len(sys.argv) > 4 else None
out.mkdir(parents=True, exist_ok=True)
esc = lambda s: html.escape(s, quote=True)
MAX_EXAMPLES = 2

def plain(w):
    w = ''.join(c for c in unicodedata.normalize('NFD', w) if c not in '́̀')
    return unicodedata.normalize('NFC', w).replace('’', "'").replace('ʼ', "'").strip()


def uk_section(txt):
    """Ukrainian part of a page; handles both '{{=uk=}}' and the older '= {{-uk-}} =' headers."""
    txt = re.sub(r'^=+\s*\{\{-uk-\}\}\s*=+\s*$', '{{=uk=}}', txt, flags=re.M)
    if '{{=uk=}}' not in txt: return None
    sec = txt.split('{{=uk=}}', 1)[1]
    return re.split(r'\{\{=|^=+\s*\{\{-[a-z-]+-\}\}\s*=+\s*$', sec, maxsplit=1, flags=re.M)[0]

# ---------- 1. read pages ----------
pages = {}
for ev, el in ET.iterparse(bz2.open(dump)):
    if not el.tag.endswith('}page'): continue
    title = el.findtext('{*}title'); ns = el.findtext('{*}ns'); txt = el.findtext('{*}revision/{*}text') or ''
    el.clear()
    if ns != '0': continue
    if title[:1].isupper(): continue                      # proper names: surnames, villages, ...
    sec = uk_section(txt)
    if sec is None: continue
    if re.search(r'\{\{\s*(Форма-|прізв |Прізв )', sec): continue   # "form of ..." pages, surnames
    pages[title] = sec
print(f'candidate pages: {len(pages)}', file=sys.stderr)

# ---------- 2. wikitext -> HTML ----------
LABEL_RX = re.compile(r'^[а-щьюяґєіїА-ЩЬЮЯҐЄІЇ\'’\- .]+\.$')     # {{розм.}}, {{геогр.}}, ...
POS = {'імен': 'ім.', 'прикм': 'прикм.', 'дієсл': 'дієсл.', 'присл': 'присл.', 'займ': 'займ.',
       'числ': 'числ.', 'вигук': 'вигук', 'спол': 'спол.', 'прийм': 'прийм.', 'част': 'част.',
       'дієприкм': 'дієприкм.', 'phrase': 'фраза'}
REL_KEYS = {'зменш.-пестливі. форми': 'зменш.-пестл.', 'змп': 'зменш.-пестл.', 'зменш.-пестливі форми': 'зменш.-пестл.', 'згруб': 'згруб.', 'повн': 'повн.'}
REL_OK = re.compile(r'^(іменники|прикметники|дієслова|прислівники|дієприкметники|змп|згруб|повн|зменш)')
GENDER = {'m': 'ч.', 'f': 'ж.', 'n': 'с.'}
ids = {}   # filled later, used by link()

class Ctx:
    """Collects side data (examples, semantics) while rendering one definition line."""
    def __init__(self): self.examples, self.sem = [], {}

def split_params(body):
    parts = body.split('|')
    name, pos, named = parts[0].strip(), [], {}
    for p in parts[1:]:
        k, eq, v = p.partition('=')
        if eq and re.match(r'^[\w \-.]+$', k.strip()): named[k.strip()] = v.strip()
        else: pos.append(p.strip())
    return name, pos, named

def render(text, ctx=None):
    """Wikitext -> HTML. Generated HTML is kept in placeholders so it never confuses template parsing."""
    store = []
    def keep(h):
        store.append(h); return f'\x00{len(store) - 1}\x00'
    def finish(t):
        t = re.sub(r'\{\{|\}\}', '', t)
        t = esc(re.sub(r'\s+', ' ', t).strip())
        for _ in range(3):
            t = re.sub(r'\x00(\d+)\x00', lambda m: store[int(m.group(1))], t)
        return t
    text = re.sub(r'<ref[^>]*/>|<ref.*?</ref>|<!--.*?-->', '', text, flags=re.S)
    text = re.sub(r'<br\s*/?>', ' ', text)
    text = re.sub(r'</?(?:span|small|sup|sub|div|nowiki|center)[^>]*>', '', text)
    text = text.replace('&nbsp;', ' ').replace('{{-}}', ' — ')
    def link(m):
        target, label = m.group(1).split('#')[0].strip(), (m.group(2) or m.group(1)).strip()
        if ':' in target: return ''                    # categories, files, interwiki
        if target in ids and target != current:
            return keep(f'<a href="x-dictionary:r:{ids[target]}">') + label + keep('</a>')
        return label
    text = re.sub(r'\[\[([^\]|]+)(?:\|([^\]]*))?\]\]', link, text)
    text = re.sub(r"'''''(.*?)'''''", lambda m: keep('<b><i>') + m.group(1) + keep('</i></b>'), text)
    text = re.sub(r"'''(.*?)'''", lambda m: keep('<b>') + m.group(1) + keep('</b>'), text)
    text = re.sub(r"''(.*?)''", lambda m: keep('<i>') + m.group(1) + keep('</i>'), text)

    def tmpl(m):
        name, pos, named = split_params(m.group(1))
        low = name.lower()
        if low == 'виділ': return keep('<b>') + (pos[0] if pos else '') + keep('</b>')
        if low in ('позначка', 'помітка'):
            return keep('<span class="lbl">') + ' '.join(pos) + keep('</span>')
        if low in ('приклад', 'приклад2'):
            if ctx is not None:
                t = named.get('текст') or (pos[0] if pos else '')
                if t.strip():
                    who = named.get('автор') or (pos[1] if len(pos) > 1 else '')
                    when = named.get('дата') or ''
                    if not when and len(pos) > 3 and re.search(r'\d{3,4}', pos[3]): when = pos[3]
                    ctx.examples.append((finish(t), re.sub(r'<[^>]+>', '', finish(who)), finish(when)))
            return ''
        if low == 'семантика':
            if ctx is not None:
                for k in ('синоніми', 'антоніми', 'гіпероніми'):
                    v = named.get(k, '').strip(' ,;—-?')
                    if v: ctx.sem[k] = finish(v) if '\x00' in v else ('raw', v)
            return ''
        if low in ('те саме', 'те саме, що'):
            return keep('<span class="lbl">те саме, що</span> ') + ', '.join(pos)
        if low in ('дія', 'стос.', 'стос'):
            pre = {'дія': 'дія за значенням', 'стос.': 'стосується', 'стос': 'стосується'}[low]
            return keep(f'<span class="lbl">{pre}</span> ') + ', '.join(p for p in pos if p and p != 'uk')
        if low in ('t', 't-uk', 'lang', 'lang-la', 'lang-psl') and pos:
            return pos[-1]
        if LABEL_RX.match(name) and len(name) < 25:
            args = [a for a in pos if a and a != 'uk']
            lbl = {'жін. ім.': 'жін. до'}.get(name, name)
            return keep(f'<span class="lbl">{esc(lbl)}</span>') + (' ' + ', '.join(args) if args else '')
        return ''                                      # everything else: drop
    for _ in range(6):
        new = re.sub(r'\{\{([^{}]*)\}\}', tmpl, text)
        if new == text: break
        text = new
    return finish(text)

def section(sec, name):
    m = re.search(r'^=+\s*' + name + r'\s*=+\s*$(.*?)(?=^=|\Z)', sec, re.M | re.S)
    return m.group(1) if m else ''

def stressed(sec, title):
    m = re.search(r'\{\{склади\|([^}]*)\}\}', sec)
    if m:
        w = ''.join(p for p in m.group(1).split('|') if '=' not in p)
        if plain(w) == plain(title): return w
    for m in re.finditer(r'\{\{(?:transcriptions?-uk|transcriptions?)\|([^|}]+)', sec):
        if plain(m.group(1)) == plain(title): return m.group(1)
    return title

def grammar(sec):
    m = re.search(r'\{\{\s*(імен|прикм|дієсл|присл|займ|числ|вигук|спол|прийм|част|дієприкм)\b([^|}]*)', sec)
    if not m:
        return 'фраза' if '{{phrase' in sec else ''
    g = POS[m.group(1)]
    toks = m.group(2).split()
    for t in toks:
        if t in GENDER: g += ' ' + GENDER[t]
    if m.group(1) == 'дієсл':
        if 'нед' in toks: g += ' недок.'
        elif 'док' in toks: g += ' док.'
    return g

def list_items(text):
    items = []
    for l in text.splitlines():
        if re.match(r'[#*]', l):
            h = render(l.lstrip('#*: '))
            if h and h not in ('?', '—', '-'): items.append(h)
    return items

def sem_html(label, v):
    h = render(', '.join(f'[[{w.strip()}]]' for w in re.split(r'[,;]', v[1]) if w.strip())) if isinstance(v, tuple) else v
    return f'<div class="sem"><span class="kw">{label}</span> {h}</div>' if h else ''

def build_entry(title, sec):
    """Return HTML body, or None if there is no real definition."""
    blocks = re.split(r'^=+\s*Значення\s*=+\s*$', sec, flags=re.M)
    senses = []
    for blk in blocks[1:]:
        body = re.split(r'^=', blk, maxsplit=1, flags=re.M)[0]
        for line in body.splitlines():
            m = re.match(r'^(#+)(?![#:*])\s*(.*)', line)
            if not m: continue
            ctx = Ctx()
            h = render(m.group(2), ctx)
            if not re.sub(r'<[^>]+>|[\s.,;:—-]', '', h) and not ctx.sem: continue
            senses.append((len(m.group(1)), h, ctx))
    if not any(re.sub(r'<[^>]+>|[\s.,;:—-]', '', h) for _, h, _ in senses): return None

    out = []
    gram = grammar(sec)
    if gram: out.append(f'<div class="gram">{esc(gram)}</div>')
    n = 0
    for depth, h, ctx in senses:
        if depth == 1: n += 1
        num = f'<span class="num">{n}</span>' if depth == 1 and sum(d == 1 for d, _, _ in senses) > 1 else ''
        cls = 'sense' if depth == 1 else 'sense sub'
        exs = ''.join(
            f'<div class="ex">{t}' + (f' <span class="src">— {w}{", " + d if d else ""}</span>' if w else '') + '</div>'
            for t, w, d in ctx.examples[:MAX_EXAMPLES])
        sem = ''.join(sem_html(lbl, ctx.sem[k]) for k, lbl in
                      (('синоніми', 'син.'), ('антоніми', 'ант.'), ('гіпероніми', 'загальніше:')) if k in ctx.sem)
        out.append(f'<div class="{cls}">{num}<span class="def">{h}</span>{sem}{exs}</div>')

    # whole-entry synonym / antonym sections (older page layout)
    for name, lbl in (('Синоніми', 'Синоніми'), ('Антоніми', 'Антоніми')):
        items = [i for i in list_items(section(sec, name)) if i]
        if items: out.append(f'<div class="blk"><div class="bh">{lbl}</div>{"; ".join(items)}</div>')
    phr = list_items(section(sec, r'Усталені (?:та термінологічні )?словосполучення, фразеологізми'))
    prov = list_items(section(sec, r"Прислів['’]я та приказки"))
    if phr: out.append(f'<div class="blk"><div class="bh">Словосполучення</div>{"; ".join(phr)}</div>')
    if prov: out.append(f'<div class="blk"><div class="bh">Прислів’я</div>' + ''.join(f'<div class="prov">{p}</div>' for p in prov) + '</div>')

    rel = section(sec, 'Споріднені слова')
    rows = []
    for line in rel.splitlines():
        if '}}' in line and '{{' not in line: break
        line = re.sub(r'^\{\{спорідн\|', '', line.strip()).lstrip('|*').strip()
        k, eq, v = line.partition('=') if '=' in line else line.partition(':')
        k = k.strip()
        if not eq or not v.strip() or not REL_OK.match(k): continue
        k = REL_KEYS.get(k, k)
        h = render(v)
        if re.sub(r'<[^>]+>|\W', '', h): rows.append(f'<span class="lbl">{esc(k)}:</span> {h}')
    if True:
        if rows: out.append('<div class="blk"><div class="bh">Споріднені слова</div>' + '<br/>'.join(rows) + '</div>')

    ety = section(sec, 'Етимологія')
    ety_h = render(ety)
    if len(re.sub(r'<[^>]+>', '', ety_h)) > 12 and not re.fullmatch(r'Від\.?', re.sub(r'<[^>]+>', '', ety_h).strip()):
        out.append(f'<div class="blk"><div class="bh">Етимологія</div>{ety_h}</div>')

    en = re.search(r'^\|en=(.+)$', sec, re.M)
    if en:
        h = re.sub(r'<[^>]+>', '', render(en.group(1))).strip(' ,;')
        if h: out.append(f'<div class="blk tr"><span class="kw">англ.</span> {esc(h)}</div>')
    return ''.join(out)

# ---------- 2b. English Wiktionary (kaikki.org) ----------
EN_POS = {'noun': 'ім.', 'verb': 'дієсл.', 'adj': 'прикм.', 'adv': 'присл.', 'pron': 'займ.', 'num': 'числ.',
          'det': 'займ.', 'intj': 'вигук', 'prep': 'прийм.', 'conj': 'спол.', 'particle': 'част.', 'phrase': 'фраза',
          'prep_phrase': 'фраза', 'proverb': 'прислів’я', 'postp': 'прийм.'}
EN_GRAM = {'masculine': 'ч.', 'feminine': 'ж.', 'neuter': 'с.', 'imperfective': 'недок.', 'perfective': 'док.'}
EN_TAGS = {'colloquial': 'розм.', 'informal': 'розм.', 'figuratively': 'перен.', 'dated': 'застар.', 'obsolete': 'заст.',
           'archaic': 'арх.', 'dialectal': 'діал.', 'rare': 'рідк.', 'slang': 'сленг', 'vulgar': 'вульг.',
           'derogatory': 'знев.', 'offensive': 'образл.', 'humorous': 'жарт.', 'literary': 'книжн.', 'poetic': 'поет.',
           'diminutive': 'зменш.', 'endearing': 'пестл.', 'Internet': 'інтернет.', 'neologism': 'неол.',
           'historical': 'іст.', 'uncountable': 'незлічув.', 'plural-only': 'лише мн.', 'Surzhyk': 'суржик'}
INFLECTION = re.compile(r'^(?:(?:nominative|genitive|dative|accusative|instrumental|locative|vocative|'
                        r'singular|plural|masculine|feminine|neuter|first|second|third|person|present|past|future|'
                        r'imperative|active|passive|participle|adverbial|short|comparative|superlative|and|/|-)\b[\s/,-]*)+.*\bof\b')
UKR_WORD = re.compile(r"^[а-щьюяґєії'’ʼ\- ]+$")
en = defaultdict(list)                                  # word -> [(pos, stressed, gram, [(labels, gloss, base, example)])]
if en_path:
    for line in en_path.open(encoding='utf-8'):
        o = json.loads(line)
        if o.get('lang_code') != 'uk' or o.get('pos') not in EN_POS: continue
        w = plain(o['word'])
        if not UKR_WORD.match(w): continue                # skips proper names (capitalized) and odd titles
        canon = next((f for f in o.get('forms', []) if 'canonical' in f.get('tags', [])), None)
        gram = ' '.join(dict.fromkeys(EN_GRAM[t] for t in (canon or {}).get('tags', []) if t in EN_GRAM))
        senses = []
        for sn in o.get('senses', []):
            gl = (sn.get('glosses') or [''])[-1].strip()
            if not gl or INFLECTION.match(gl) or 'inflection-of' in sn.get('tags', []): continue
            base = plain(sn['form_of'][0]['word'].split()[0]) if sn.get('form_of') else None
            labels = list(dict.fromkeys(EN_TAGS[t] for t in sn.get('tags', []) if t in EN_TAGS))
            ex = next(((x['text'], x.get('english') or x.get('translation') or '')
                       for x in sn.get('examples', []) if x.get('text')), None)
            senses.append((labels, gl, base, ex))
        if senses:
            en[w].append((EN_POS[o['pos']], canon['form'] if canon else w, gram, senses))
    print(f'English Wiktionary words: {len(en)} (new: {len(set(en) - set(pages))})', file=sys.stderr)

def render_en(word, standalone):
    """English Wiktionary block; when the word has no Ukrainian entry this is the whole entry."""
    out = []
    for pos, _, gram, senses in en.get(word, ()):
        head = f'<div class="gram">{esc(pos)}{" " + esc(gram) if gram else ""}</div>'
        rows = []
        for n, (labels, gl, base, ex) in enumerate(senses, 1):
            h = esc(gl)
            if base and base in ids and base != word:          # "verbal noun of сподіва́тися" -> link
                link = lambda m: (f'<a href="x-dictionary:r:{ids[base]}">{m.group(0)}</a>'
                                  if plain(m.group(0)) == base else m.group(0))
                h2 = re.sub(r"[^\s(),;]+", link, h, count=0)
                h = h2 if h2 != h else h + f' → <a href="x-dictionary:r:{ids[base]}">{esc(base)}</a>'
            lab = ''.join(f'<span class="lbl">{esc(l)}</span>' for l in labels)
            num = f'<span class="num">{n}</span>' if len(senses) > 1 else ''
            exh = f'<div class="ex">{esc(ex[0])}' + (f' <span class="src">— {esc(ex[1])}</span>' if ex[1] else '') + '</div>' if ex else ''
            rows.append(f'<div class="sense">{num}{lab}<span class="def en">{h}</span>{exh}</div>')
        out.append((head if standalone else f'<div class="gram">{esc(pos)}</div>') + ''.join(rows))
    if not out: return ''
    title = '<div class="bh">Англійською · English Wiktionary</div>'
    return f'<div class="blk enw">{title}{"".join(out)}</div>'

# ---------- 3. ids, forms, entries ----------
titles = sorted(set(pages) | set(en), key=lambda w: (plain(w).lower(), w))
ids.update({t: f'w{n:05d}' for n, t in enumerate(titles)})

wanted_lc = {t.lower(): t for t in titles}
forms = defaultdict(set)
cur = None
with forms_path.open(encoding='utf-8') as f:
    for line in f:
        if not line.strip(): continue
        word = line.split(None, 1)[0]
        if not line.startswith(' '):
            cur = word if word in ids else wanted_lc.get(word.lower())
        if cur and word != cur: forms[cur].add(word)

parts = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<d:dictionary xmlns="http://www.w3.org/1999/xhtml" xmlns:d="http://www.apple.com/DTDs/DictionaryService-1.0.rng">']
kept = 0
for current in titles:
    body = build_entry(current, pages[current]) if current in pages else None
    enb = render_en(current, standalone=body is None)
    if body is None and not enb: continue
    if body and enb: body = re.sub(r'<div class="blk tr">.*?</div>', '', body)   # full English block replaces the one-liner
    body = (body or '') + enb
    kept += 1
    try:
        ET.fromstring(f'<x>{body}</x>')
    except ET.ParseError:                              # unbalanced wiki bold/italic: drop the formatting
        body = re.sub(r'</?[bi]>', '', body)
    head = stressed(pages[current], current) if current in pages else current
    if head == current and en.get(current) and plain(en[current][0][1]) == plain(current): head = en[current][0][1]
    idx = dict.fromkeys([current, plain(current), *sorted(forms.get(current, ()))])
    parts.append(f'<d:entry id="{ids[current]}" d:title="{esc(current)}">' +
                 ''.join(f'<d:index d:value="{esc(v)}" d:title="{esc(current)}"/>' for v in idx if v) +
                 f'<h1>{esc(head)}</h1>{body}</d:entry>')
parts.append('<d:entry id="front_back_matter" d:title="Про словник"><h1>Вікісловник</h1>'
             '<p>Тлумачний словник української мови, створений на основі Українського Вікісловника '
             '(uk.wiktionary.org) та англійського Вікісловника (en.wiktionary.org, дані kaikki.org / wiktextract). '
             'Ліцензія: CC BY-SA 4.0. Автори — учасники Вікісловника.</p>'
             '<p>Словоформи для пошуку: проєкт dict_uk / ВЕСУМ, команда БрУК (github.com/brown-uk/dict_uk), артефакт morfologik-ukrainian-lt, ліцензія LGPL 2.1+.</p>'
             '<p>Збірка словника: github.com/svkozak/ukrainian-macos-dictionaries, ліцензія GPLv3.</p></d:entry>')
parts.append('</d:dictionary>')
(out / 'UkrainianWiktionary.xml').write_text('\n'.join(parts), encoding='utf-8')
print(f'entries={kept} forms={sum(len(forms[t]) for t in titles)}', file=sys.stderr)
