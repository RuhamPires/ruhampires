"""Draw the two public activity calendars from per-day intensity levels only."""
import calendar
import datetime as dt
import html
import json
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / 'data' / 'activity-2026.json'
COLORS = {
    'dark': ('#0d141c', '#20303d', '#f1f6fa', '#a9bdca', '#2a4554',
             ['#1f7044', '#23994e', '#32c964', '#6df08a'],
             ['#245092', '#326dcc', '#4983f7', '#80b3f9']),
    'light': ('#ffffff', '#eaf0f3', '#152e3b', '#485f6c', '#d4e1e6',
              ['#9be9a8', '#40c463', '#269444', '#176436'],
              ['#9bcbff', '#5499f0', '#2d6ac8', '#173f8a']),
}


def read_levels():
    data = json.loads(SOURCE.read_text(encoding='utf-8'))
    if set(data) != {'year', 'github', 'codex'} or data['year'] != 2026:
        raise ValueError('Expected the 2026 snapshot')
    rows = {}
    for key in ('github', 'codex'):
        if len(data[key]) != 12:
            raise ValueError('Twelve months required')
        for month, levels in enumerate(data[key], 1):
            if len(levels) != calendar.monthrange(2026, month)[1]:
                raise ValueError(f'Invalid month length for {key} {month}')
            for day, level in enumerate(levels, 1):
                date = dt.date(2026, month, day)
                missing = key == 'codex' and date < dt.date(2026, 1, 4)
                if level not in ('-' if missing else '01234'):
                    raise ValueError(f'Invalid level for {key} {date}')
                rows.setdefault(date, []).append(None if missing else int(level))
    return rows


def totals(rows):
    gh = {day for day, (g, _) in rows.items() if g}
    cx = {day for day, (_, c) in rows.items() if c}
    return len(gh | cx), len(gh), len(cx), len(gh & cx)


def description(locale, rows):
    all_days, gh, cx, shared = totals(rows)
    if locale == 'en':
        return (f'2026 · {all_days} active days. GitHub contributions on {gh} days, '
                f'Codex usage on {cx} days, including {shared} days with both.')
    return (f'2026 · {all_days} dias ativos. Contribuições no GitHub em {gh} dias, '
            f'uso do Codex em {cx} dias, com {shared} dias em comum.')


def draw(rows, locale, theme, mobile):
    en = locale == 'en'
    bg, blank, fg, muted, border, greens, blues = COLORS[theme]
    months = ('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec' if en else
              'Jan Fev Mar Abr Mai Jun Jul Ago Set Out Nov Dez').split()
    weekdays = ['Mon', 'Wed', 'Fri'] if en else ['Seg', 'Qua', 'Sex']
    total, gh, cx, both = totals(rows)
    width, height = (632, 622) if mobile else (1040, 310)
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
         f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="caption">',
         f'<title id="caption">{html.escape(description(locale, rows))}</title>',
         '<defs><linearGradient id="shared" x2="1" y2="1">'
         f'<stop offset="50%" stop-color="{greens[2]}"/>'
         f'<stop offset="50%" stop-color="{blues[2]}"/></linearGradient></defs>',
         f'<rect x=".5" y=".5" width="{width-1}" height="{height-1}" rx="16" fill="{bg}" stroke="{border}"/>',
         '<g font-family="Arial,Helvetica,sans-serif">']

    def text(x, y, label, size, color=fg, weight=400, anchor='start'):
        s.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{color}" '
                 f'font-size="{size}" font-weight="{weight}">{html.escape(str(label))}</text>')

    def cell(x, y, side, color, day=None):
        key = f' id="day-{day.isoformat()}"' if day else ''
        s.append(f'<rect{key} x="{x}" y="{y}" width="{side}" height="{side}" rx="3" fill="{color}"/>')

    label = 'active days' if en else 'dias ativos'
    text(32, 57, f'{total} {label}', 36 if mobile else 32, weight=700)
    text(width-32, 56, '2026', 26 if mobile else 22, muted, 600, 'end')
    stats = [(greens[2], f'GitHub  {gh}'), (blues[2], f'Codex  {cx}'),
             ('url(#shared)', f'Both  {both}' if en else f'Em comum  {both}')]
    for x, (color, key) in zip([32, 231, 425] if mobile else [393, 572, 748], stats):
        y = 107 if mobile else 53
        cell(x, y-15, 17, color)
        text(x+26, y, key, 23 if mobile else 19, weight=600)
    s.append(f'<path d="M32 {131 if mobile else 82}H{width-32}" stroke="{border}"/>')
    step = 19 if mobile else 17
    left = 84 if mobile else 87
    for start, stop, top in ([(1, 6, 189), (7, 12, 398)] if mobile else [(1, 12, 134)]):
        origin = dt.date(2026, start, 1)
        origin -= dt.timedelta(days=(origin.weekday()+1) % 7)

        def col(date):
            return left + ((date-origin).days//7)*step

        for month in range(start, stop+1):
            text(col(dt.date(2026, month, 1)), top-13, months[month-1], 21 if mobile else 16, muted)
        for row, word in zip((1, 3, 5), weekdays):
            text(left-13, top+step*row+step-5, word, 19 if mobile else 15, muted, anchor='end')
        for day, (g, c) in rows.items():
            if start <= day.month <= stop:
                color = ('url(#shared)' if g and c else greens[g-1] if g else blues[c-1] if c else blank)
                cell(col(day), top+((day.weekday()+1) % 7)*step, step-3, color, day)
    footer = height-23
    text(32, footer, ('Less' if en else 'Menos'), 20 if mobile else 16, muted)
    for i in range(4):
        cell(103+step*i, footer-17, step-3, greens[i])
        cell(192+step*i, footer-17, step-3, blues[i])
    text(192+step*4+9, footer, ('More' if en else 'Mais'), 20 if mobile else 16, muted)
    text(width-32, footer, ('Daily activity' if en else 'Atividade diária'),
         20 if mobile else 16, muted, anchor='end')
    return '\n'.join(s + ['</g></svg>', ''])


def picture(locale, rows):
    base = 'assets/activity-' + locale
    alt = html.escape(description(locale, rows))
    return f'''<picture>
  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="{base}-dark-mobile.svg">
  <source media="(max-width: 600px)" srcset="{base}-light-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="{base}-dark.svg">
  <img src="{base}-light.svg" alt="{alt}" width="1040">
</picture>'''
