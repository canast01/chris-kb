"""Show "Last checked" in the summary box of a page.

hooks/checked.json holds the day each page was last compared with the vendor's
documentation. A page that isn't in the list wasn't checked, and shows nothing.
"""
import datetime
import json
import os
import re

with open(os.path.join(os.path.dirname(__file__), 'checked.json'), encoding='utf-8') as _f:
    DATES = json.load(_f)
BOX = re.compile(r'(^<div class="kb-summary"[^>]*>\n.*?)(\n</div>)', re.S | re.M)


def add(markdown, path):
    day = DATES.get(path)
    if not day:
        return markdown
    d = datetime.date.fromisoformat(day)
    return BOX.sub(lambda m: f'{m[1]}\n\n*Last checked: {d.day} {d:%B %Y}*{m[2]}', markdown, count=1)


def on_page_markdown(markdown, page, **kwargs):
    return add(markdown, page.file.src_uri)
