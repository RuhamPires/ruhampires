#!/usr/bin/env python3
"""Check local asset/document links and SVG safety without network dependencies."""
import re
import itertools
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlsplit

from activity import read_levels, totals

ROOT = Path(__file__).resolve().parents[1]
errors = []
checked = 0
rows = read_levels()
if totals(rows) != (217, 107, 116, 6):
    errors.append('Check 2026 active-day count against both sources.')
streaks = [sum(1 for _ in days) for active, days in
           itertools.groupby(rows.values(), key=lambda x: bool(x[1])) if active]
if not streaks or max(streaks) != 75 or streaks[-1] != 19 or not rows[max(rows)][1]:
    errors.append('Check Codex streaks against the December 31 snapshot.')
for source in ROOT.rglob('*.md'):
    body = source.read_text(encoding='utf-8')
    links = re.findall(r'\]\(([^\s)]+)', body)
    links += re.findall(r'(?:src|srcset|href)="([^"]+)"', body)
    for link in links:
        if link.startswith(('https://','http://','mailto:','#')):
            continue
        path = unquote(urlsplit(link).path)
        if path and not (source.parent / path).exists():
            errors.append(f'{source.relative_to(ROOT)}: missing target {path}')
        checked += 1
    if source.name in ('README.md','README.pt-BR.md') and source.parent == ROOT:
        headings = {re.sub(r'[^\w -]', '', title.lower()).replace(' ', '-')
                    for title in re.findall(r'^## (.+)$', body, re.M)}
        for link in links:
            if link.startswith('#') and link[1:] not in headings:
                errors.append(f'{source.name}: missing heading for {link}')
        if 'https://ruhampires.com' not in links:
            errors.append(f'{source.name}: missing website link')
        for bad in ('YOUR_USERNAME','TODO','example.com','PLACEHOLDER'):
            if bad in body:
                errors.append(f'{source.name}: unresolved marker {bad}')
for path in (ROOT / 'assets').rglob('*.svg'):
    try:
        tree = ET.fromstring(path.read_text(encoding='utf-8'))
        if path.name.startswith('activity-'):
            cells = [elem for elem in tree.iter('{http://www.w3.org/2000/svg}rect')
                     if elem.get('id', '').startswith('day-')]
            ids = {elem.get('id') for elem in cells}
            shared = {elem.get('id') for elem in cells if elem.get('fill') == 'url(#shared)'}
            if (len(cells) != len(rows) or ids != {f'day-{day}' for day in rows}
                    or shared != {f'day-{d}' for d, (a, b) in rows.items() if a and b}):
                errors.append(f'{path.name}: missing or duplicate calendar cells')
        for element in tree.iter():
            if element.tag.rsplit('}',1)[-1] in ('script','foreignObject'):
                errors.append(f'{path.name}: unsupported SVG element')
            for key, value in element.attrib.items():
                if key.lower().startswith('on') or value.startswith(('http:','https:','javascript:')):
                    errors.append(f'{path.name}: active/external SVG content')
    except ET.ParseError as exc:
        errors.append(f'{path.name}: {exc}')
if errors:
    print('\n'.join(errors), file=sys.stderr)
    raise SystemExit(1)
print(f'Checked {checked} local references and all SVG assets.')
