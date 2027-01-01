#!/usr/bin/env python3
"""End dates of products (scripts/coming_dates.json), shown on docs/reference/coming-dates.md.

  coming_dates.py            what ends in the next 90 days (used by the monthly reminder)
  coming_dates.py --write    write the list into the page again
problems() is audit check 89: the page fits the list, every linked page exists,
and no date passed more than 14 days ago without an update.
To update: correct the linked page, remove or change the line in the JSON file, then --write.
"""
import calendar, datetime, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.join(HERE, '..', 'docs')
PAGE = os.path.join(DOCS, 'reference', 'coming-dates.md')
A, B = '<!-- dates:start -->', '<!-- dates:end -->'


def load():
    with open(os.path.join(HERE, 'coming_dates.json'), encoding='utf-8') as f:
        return json.load(f)


def last_day(d):
    """'2027-01' means some time in that month: count its last day."""
    p = [int(x) for x in d.split('-')]
    return datetime.date(p[0], p[1], p[2] if len(p) > 2 else calendar.monthrange(p[0], p[1])[1])


def table(rows):
    out, month = [], ''
    for r in sorted(rows, key=lambda r: (r['date'][:7], last_day(r['date']))):
        d = last_day(r['date'])
        m = f'{d:%B %Y}'
        if m != month:
            out.append(f'\n### {m}\n')
            month = m
        day = f'{d.day} {d:%b}' if r['date'].count('-') == 2 else 'No exact day'
        out.append(f"- **{day}:** [{r['what'].replace('**', '')}](../{r['page']}). {r['do']}.")
    return '\n'.join(out).strip()


def problems(today=None):
    today = today or datetime.date.today()
    rows = load()
    out = [f"{r['what']}: ended {r['date']}. Update {r['page']} and scripts/coming_dates.json"
           for r in rows if (today - last_day(r['date'])).days > 14]
    out += [f"{r['page']} doesn't exist" for r in rows if not os.path.exists(os.path.join(DOCS, r['page']))]
    with open(PAGE, encoding='utf-8') as f:
        t = f.read()
    if A not in t or t.split(A)[1].split(B)[0].strip() != table(rows):
        out.append("reference/coming-dates.md doesn't fit the list: run scripts/coming_dates.py --write")
    return out


if __name__ == '__main__':
    if '--write' in sys.argv:
        with open(PAGE, encoding='utf-8') as f:
            t = f.read()
        a, rest = t.split(A)
        with open(PAGE, 'w', encoding='utf-8') as f:
            f.write(a + A + '\n\n' + table(load()) + '\n\n' + B + rest.split(B)[1])
    else:
        now = datetime.date.today()
        for r in sorted(load(), key=lambda r: last_day(r['date'])):
            n = (last_day(r['date']) - now).days
            if n <= 90:
                print(f"- **{r['date']}** ({'passed' if n < 0 else f'{n} days'}): {r['what'].replace('**', '')}. {r['do']}. Page: `docs/{r['page']}`")
