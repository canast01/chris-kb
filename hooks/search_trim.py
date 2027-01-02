"""Better site search. Runs after the search plugin has written the index.

1. Index (search/search_index.json)
   - link lists ("See also", "Sources") and standard parts ("Before you begin") are left out
   - code blocks go out, but the commands and error messages in them stay searchable
   - news, release notes and exam pages come after the pages that help
2. Search program of the theme (assets/javascripts/workers/search.*.js)
   - hooks/search_query.js is put in front of it: old product names, filler words,
     and pages with all words first. The names are in hooks/search_words.json

The pages themselves don't change.
"""
import glob
import html
import json
import logging
import os
import re

from mkdocs.plugins import event_priority

log = logging.getLogger("mkdocs.hooks.search")
HERE = os.path.dirname(os.path.abspath(__file__))
PRE_BLOCK = re.compile(r"<pre[^>]*>(.*?)</pre>", re.S)
SKIP = re.compile(r"^(see also|sources?|related( pages| content)?|next steps?|further reading|before you begin)$", re.I)
SEPARATOR = r"""[\s\-_,:;!?=\[\]()"/|<>{}\\`]+|\.(?!\d)|&[lg]t;|&quot;|&amp;"""
# Lower than 1: shown after pages that match as well. The first rule that fits counts.
RANK = (
    (re.compile(r"^whats-new/"), 0.05),
    (re.compile(r"^certifications/"), 0.15),
    (re.compile(r"/release-notes/"), 0.3),
    (re.compile(r"/learning-path/"), 0.4),
    (re.compile(r"/architecture/ports/"), 0.7),
)
ERROR = re.compile(r"error|fail|denied|refused|cannot|unable|timed? ?out|not found|no space|invalid|unreachable|\blost\b|\bdown\b", re.I)
COMMAND = re.compile(r"^[A-Za-z./~][\w./-]*(\s|$)")
SHELL_WORDS = re.compile(r"^(if|then|else|fi|do|done|for|while|def|return|try|except|class|function|local|echo|print|export|"
                         r"set|exit|case|esac|with|elif|import|from|sudo su)\b")


def code_words(block: str) -> list:
    """Commands and error messages of one code block, at most 8 short lines."""
    text = html.unescape(re.sub(r"<[^>]+>", "", block))
    if "d2-config" in text or text.lstrip().startswith(("flowchart", "graph ", "direction:", "sequenceDiagram")):
        return []
    lines = []
    for line in text.split("\n"):
        s = line.strip()
        if not s or s[0] in "#}{\"'" or s.startswith("//"):
            continue
        if ERROR.search(s):
            lines.append(s[:140])
        elif COMMAND.match(s) and not SHELL_WORDS.match(s) and "=" not in s.split(" ")[0]:
            lines.append(s[:110])
    return list(dict.fromkeys(lines))[:8]


def better_index(data: dict) -> dict:
    docs = []
    for doc in data.get("docs", []):
        page, _, anchor = doc["location"].partition("#")
        doc["title"] = PRE_BLOCK.sub("", doc["title"]).strip()
        if anchor and SKIP.match(html.unescape(re.sub(r"<[^>]+>", "", doc["title"])).strip()):
            continue
        words = [w for block in PRE_BLOCK.findall(doc.get("text", "")) for w in code_words(block)]
        doc["text"] = PRE_BLOCK.sub(" ", doc.get("text", ""))
        if words:
            doc["text"] += " " + " ".join(f"<code>{html.escape(w, quote=False)}</code>" for w in dict.fromkeys(words))
        for where, rank in RANK:
            if where.search(page):
                doc["boost"] = rank
                break
        docs.append(doc)
    data["docs"] = docs
    data["config"]["separator"] = SEPARATOR
    data["config"].setdefault("fields", {}).setdefault("tags", {})["boost"] = 300.0
    return data


def query_program() -> str:
    with open(os.path.join(HERE, "search_words.json"), encoding="utf-8") as f:
        words = json.load(f)
    with open(os.path.join(HERE, "search_query.js"), encoding="utf-8") as f:
        return f.read().replace("__ALIAS__", json.dumps(list(words.items())))


@event_priority(-100)  # run after the search plugin has written the index
def on_post_build(config, **kwargs):
    path = os.path.join(config["site_dir"], "search", "search_index.json")
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        data = better_index(json.load(f))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, separators=(",", ":"))

    workers = glob.glob(os.path.join(config["site_dir"], "assets", "javascripts", "workers", "search.*.js"))
    if len(workers) != 1:
        log.warning("search: the theme's search program was not found, so old names don't work")
        return
    with open(workers[0], encoding="utf-8") as f:
        program = f.read()
    with open(workers[0], "w", encoding="utf-8") as f:
        f.write(query_program() + program)
