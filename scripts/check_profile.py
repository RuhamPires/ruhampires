#!/usr/bin/env python3
"""Check local asset/document links and SVG safety without network dependencies."""
import re
from collections import Counter
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote, urlsplit

from activity import read_summary, description
import calendar_view

ROOT = Path(__file__).resolve().parents[1]
errors = []
checked = 0
summary = read_summary()
dates = calendar_view.read_levels()
if calendar_view.totals(dates) != (217, 107, 116, 6) or summary['active_days']-217 != 126:
    errors.append('Review the daily series and the multi-account summary together.')
expected_counts = {
    'streak': summary['longest_streak_days'],
    'other': summary['active_days'] - summary['longest_streak_days'],
    'inactive': summary['days'] - summary['active_days'],
}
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
            locale = 'en' if path.name.startswith('activity-en-') else 'pt-BR'
            shared = {elem.get('id') for elem in cells if elem.get('fill') == 'url(#shared)'}
            if (len(cells) != len(dates) or ids != {f'day-{d}' for d in dates}
                    or shared != {f'day-{d}' for d, (a, b) in dates.items() if a and b}
                    or tree.findtext('{http://www.w3.org/2000/svg}title') != calendar_view.description(locale, summary, dates)):
                errors.append(f'{path.name}: invalid daily series')
        if path.name.startswith('summary-'):
            cells = [elem for elem in tree.iter('{http://www.w3.org/2000/svg}rect')
                     if elem.get('id', '').startswith('unit-')]
            ids = {elem.get('id') for elem in cells}
            counts = Counter(elem.get('class') for elem in cells)
            positions = {(elem.get('x'), elem.get('y')) for elem in cells}
            locale = 'en' if path.name.startswith('summary-en-') else 'pt-BR'
            caption = tree.findtext('{http://www.w3.org/2000/svg}title')
            if (ids != {f'unit-{i}' for i in range(1, summary['days'] + 1)}
                    or counts != expected_counts or len(positions) != summary['days']
                    or caption != description(locale, summary)):
                errors.append(f'{path.name}: inconsistent annual summary')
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
