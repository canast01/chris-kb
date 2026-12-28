"""Format Markdown inside <div class="kb-summary"> boxes.

Markdown is not processed inside raw HTML, so "*Applies to: ...*", links, bold
text and code showed their raw symbols. This marks each box with markdown="1"
for the md_in_html extension (mkdocs.yml). The source pages stay unchanged.
Boxes shown as examples inside fenced code are left alone.
"""
import re

FENCE_OR_BOX = re.compile(
    r'^(?P<f>`{3,}|~{3,}).*?^(?P=f)[ \t]*$|^<div class="kb-summary">', re.S | re.M)


def mark(markdown):
    return FENCE_OR_BOX.sub(
        lambda m: m.group(0) if m.group("f") else '<div class="kb-summary" markdown="1">', markdown)


def on_page_markdown(markdown, **kwargs):
    return mark(markdown)
