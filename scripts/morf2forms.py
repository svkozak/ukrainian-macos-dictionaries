#!/usr/bin/env python3
"""Convert a decompiled Morfologik dictionary (lemma+form+tags per line) into the
lemma / indented-forms text format used by gen.py and wiktdict.py.

Usage: morf2forms.py ukrainian.txt uk_forms.txt
"""
import sys
from collections import defaultdict
forms = defaultdict(set)
for line in open(sys.argv[1], encoding='utf-8'):
    p = line.rstrip('\n').split('+')
    if len(p) >= 3 and p[0] and p[1]:
        forms[p[0]].add(p[1])
with open(sys.argv[2], 'w', encoding='utf-8') as out:
    for lemma in sorted(forms):
        out.write(lemma + '\n')
        for f in sorted(forms[lemma] - {lemma}):
            out.write('  ' + f + '\n')
