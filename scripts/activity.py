"""Render self-reported annual totals without assigning activity to guessed dates."""
import calendar
import html
import json
import math
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / 'data' / 'summary-2026.json'


def read_summary():
    stats = json.loads(DATA.read_text(encoding='utf-8'))
    if stats.get('source') != 'self_reported_across_accounts' or stats['year'] != 2026:
        raise ValueError('Check the source and year of the personal summary')
    stats['days'] = 366 if calendar.isleap(stats['year']) else 365
    active, streak = stats['active_days'], stats['longest_streak_days']
    if type(active) is not int or type(streak) is not int or not 0 < streak <= active <= stats['days']:
        raise ValueError('Invalid day counts')
    tokens = stats['codex_tokens_billions']
    if not math.isfinite(tokens) or tokens < 0:
        raise ValueError('Invalid token amount')
    return stats


def format_tokens(locale, stats):
    amount = f"{stats['codex_tokens_billions']:.1f}"
    return amount + 'B' if locale == 'en' else amount.replace('.', ',') + ' bi'


def description(locale, stats):
    active, streak = stats['active_days'], stats['longest_streak_days']
    tokens = format_tokens(locale, stats)
    year = stats['year']
    if locale == 'en':
        return (f'{year} · Personal totals across my accounts. {active} active days, '
                f'a {streak}-day longest streak and {tokens} Codex tokens.')
    return (f'{year} · Meu levantamento entre contas. {active} dias ativos, '
            f'maior sequência de {streak} dias e {tokens} de tokens no Codex.')


def draw(stats, locale, theme, mobile):
    en = locale == 'en'
    if theme == 'dark':
        bg, fg, muted, line = '#0d141c', '#f1f6fa', '#adbfcd', '#293c4f'
        colors = {'streak': '#54d7ab', 'other': '#5899ed', 'inactive': '#324152'}
    else:
        bg, fg, muted, line = '#f8fbfc', '#142d3b', '#486175', '#d4e1e6'
        colors = {'streak': '#0a876a', 'other': '#3779cd', 'inactive': '#d3dfe9'}
    w, h = (640, 494) if mobile else (1040, 316)
    margin = 34 if mobile else 46
    active, streak = stats['active_days'], stats['longest_streak_days']
    days = stats['days']
    metrics = [(active, 'Active days' if en else 'Dias ativos'),
               (streak, 'Longest streak' if en else 'Maior sequência'),
               (format_tokens(locale, stats), 'Codex tokens' if en else 'Tokens no Codex')]
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-labelledby="heading">',
        f'<title id="heading">{html.escape(description(locale, stats))}</title>',
        f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="18" fill="{bg}" stroke="{line}"/>',
        '<g font-family="Arial,Helvetica,sans-serif">',
    ]

    def text(x, y, value, size, color=fg, weight=400, anchor='start'):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
                   f'font-weight="{weight}" fill="{color}">{html.escape(str(value))}</text>')

    year = stats['year']
    head = 'My accounts' if en else 'Minhas contas'
    coverage = 'of the year' if en else 'do ano'
    text(margin, 44, f'{year}  ·  {head}', 24 if mobile else 21, muted, 600)
    text(w-margin, 44, f'{active/days:.0%} {coverage}', 23 if mobile else 20,
         colors['streak'], 600, 'end')
    svg.append(f'<path d="M{margin} 65H{w-margin}" stroke="{line}"/>')
    centers = [109, 312, 519] if mobile else [178, 516, 852]
    for x in ([204, 411] if mobile else [350, 682]):
        svg.append(f'<path d="M{x} 88v71" stroke="{line}"/>')
    for x, (number, label) in zip(centers, metrics):
        text(x, 125, number, 43 if mobile else 48, fg, 700, 'middle')
        text(x, 157, label, 22 if mobile else 20, muted, 400, 'middle')

    rows, step, side = (10, 15.5, 12) if mobile else (5, 13, 10)
    start = (w - (math.ceil(days/rows) - 1)*step - side)/2
    for i in range(days):
        bucket = 'streak' if i < streak else 'other' if i < active else 'inactive'
        x, y = start + (i//rows)*step, 191 + (i % rows)*step
        svg.append(f'<rect id="unit-{i+1}" class="{bucket}" x="{x}" y="{y}" '
                   f'width="{side}" height="{side}" rx="2.5" fill="{colors[bucket]}"/>')

    legend = [
        ('streak', f'{streak} consecutive days' if en else f'{streak} dias seguidos'),
        ('other', f'{active-streak} other active days' if en else f'{active-streak} outros dias ativos'),
        ('inactive', f'{days-active} inactive days' if en else f'{days-active} dias sem atividade'),
    ]
    for i, (bucket, label) in enumerate(legend):
        x, y = (margin, 387+38*i) if mobile else ([margin, 391, 738][i], 288)
        size = 20 if mobile else 15
        svg.append(f'<rect x="{x}" y="{y-size+2}" width="{size}" height="{size}" rx="4" fill="{colors[bucket]}"/>')
        text(x+size+11, y, label, 24 if mobile else 18, fg, 500)
    return '\n'.join(svg+['</g></svg>', ''])


def picture(locale, stats):
    base = 'assets/activity-' + locale
    alt = html.escape(description(locale, stats))
    return f'''<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="{base}-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="{base}-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="{base}-dark.svg">
  <img src="{base}-light.svg" alt="{alt}" width="1040">
</picture>'''
