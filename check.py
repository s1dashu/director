#!/usr/bin/env python3
"""Every film stands alone: links resolve, none leaves its folder, and the entry lists them all."""
import pathlib, re, sys
from urllib.parse import unquote
root = pathlib.Path(__file__).resolve().parent
films = sorted(p for p in (root / 'films').iterdir() if p.is_dir())
bad = []
def links(f):
    for m in re.finditer(r'\]\(([^)\s]+)\)|(?:src|href)="([^"]+)"', f.read_text(encoding='utf-8')):
        u = m[1] or m[2]
        if not re.match(r'[a-z]+:|#', u): yield unquote(u.split('#')[0])
for film in films:
    if not (film / 'guide.md').exists(): bad.append(f'{film.name}: no guide.md')
    for f in film.rglob('*'):
        if f.suffix not in ('.md', '.py', '.js', '.sh'): continue
        t = f.read_text(encoding='utf-8')
        for o in films:
            if o != film and o.name in t: bad.append(f'{f.relative_to(root)}: names {o.name}')
        if f.suffix != '.md': continue
        for u in links(f):
            p = (f.parent / u).resolve()
            if film not in p.parents and p != film: bad.append(f'{f.relative_to(root)}: leaves its folder: {u}')
            elif not p.exists(): bad.append(f'{f.relative_to(root)}: missing {u}')
for f in (root / 'SKILL.md', root / 'README.md'):
    for u in links(f):
        if not (root / u).exists(): bad.append(f'{f.name}: missing {u}')
    for film in films:
        if f'films/{film.name}/guide.md' not in f.read_text(encoding='utf-8'): bad.append(f'{f.name}: does not list {film.name}')
print('\n'.join(bad) or f'ok: {len(films)} films, each on its own')
sys.exit(bool(bad))
