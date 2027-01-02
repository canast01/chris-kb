"""Make wide tables readable on a phone.

Every table with four or more columns gets the class "kb-stack", and each cell
gets the name of its column as data-label. On a small screen, extra.css then shows
each row as a card. On a bigger screen nothing changes. The role attributes keep
the table a table for screen readers when the style turns rows into blocks.
"""
import html as _html
import re

MIN_COLUMNS = 4
TABLE = re.compile(r"<table>(\s*<thead>.*?</thead>\s*<tbody>.*?</tbody>\s*)</table>", re.S)
TH = re.compile(r"<th\b[^>]*>(.*?)</th>", re.S)
ROW = re.compile(r"<tr>(.*?)</tr>", re.S)
TD = re.compile(r"<td\b([^>]*)>(.*?)</td>", re.S)


def _plain(cell):
    return _html.escape(_html.unescape(re.sub(r"<[^>]+>", "", cell)).strip(), quote=True)


def stack(match):
    inner = match.group(1)
    head, body = inner.split("</thead>", 1)
    names = [_plain(c) for c in TH.findall(head)]
    if len(names) < MIN_COLUMNS:
        return match.group(0)

    def row(m):
        col = iter(names)

        def cell(c):
            # one box around the content, so text and links stay together next to the label
            text = f"<div>{c.group(2)}</div>" if c.group(2).strip() else ""
            return f'<td role="cell" data-label="{next(col, "")}"{c.group(1)}>{text}</td>'

        cells = TD.sub(cell, m.group(1))
        return f'<tr role="row">{cells}</tr>'

    head = head.replace("<tr>", '<tr role="row">').replace("<th", '<th role="columnheader"').replace('<th role="columnheader"ead>', "<thead>")
    return f'<table class="kb-stack" role="table">{head}</thead>{ROW.sub(row, body)}</table>'


def on_page_content(html, **kwargs):
    return TABLE.sub(stack, html)
