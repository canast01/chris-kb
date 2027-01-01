#!/usr/bin/env python3
"""Compare the NSX command line and govc commands in the docs with the official lists.

Sources, saved in cli_guide_reference.json:
  NSX   https://developer.broadcom.com/xapis/nsx-cli-guide/ (4.2.4 and the latest version)
  govc  https://github.com/vmware/govmomi/blob/main/govc/USAGE.md

Use: cli_guide_check.py [FILE_OR_FOLDER ...]      default: docs/
"""
import functools
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
VERBS = ('get', 'set', 'del', 'clear', 'start', 'stop', 'restart', 'join', 'detach', 'reset', 'verify')
FENCE = re.compile(r'^([ \t]*)(```+|~~~+)[^\n]*\n(.*?)^\1\2[ \t]*$', re.S | re.M)
INLINE = re.compile(r'(?<!`)`([^`\n]+)`(?!`)')
PROMPT = re.compile(r'^\s*(?:[\w.-]+(?:\([\w-]+\))?[>#]\s+)?')
# A sentence that says a command doesn't exist may name it.
EXEMPT = re.compile(r"doesn't exist|don't exist|isn't a command|not a command|no such command|isn't in", re.I)


@functools.lru_cache(maxsize=None)
def reference():
    return json.loads((HERE / 'cli_guide_reference.json').read_text(encoding='utf-8'))


def to_regex(grammar):
    """'get bgp neighbor <ip> [routes]' -> regular expression."""
    out, pos = '', 0
    for m in re.finditer(r'<[^>]*>|[\[\]{}|()]|[^\s<>\[\]{}|()]+|\s+', grammar):
        t = m.group(0)
        if t.isspace():
            out += r' ?'
        elif t in ('<expression>', '<vsip_param>'):
            out += r'.+'
        elif t.startswith('<'):
            out += r'(?:<[^>]*>|"[^"]*"|\S+)(?= |$)'
        elif t in '[{(':
            out += '(?:'
        elif t == ']':
            out += ')?'
        elif t in '})':
            out += ')'
        elif t == '|':
            out += '|'
        else:
            out += r'(?:(?<= )|^)' + re.escape(t) + r'(?= |$)'
    return re.compile(r'^' + out + r' ?$')


@functools.lru_cache(maxsize=None)
def nsx_patterns():
    by_word = {}
    for g in reference()['nsx']:
        w = g.split()
        by_word.setdefault(w[0], []).append(to_regex(g))
    return by_word


@functools.lru_cache(maxsize=None)
def nsx_ok(cmd):
    return any(p.match(cmd) for p in nsx_patterns().get(cmd.split()[0], ()))


def clean(line):
    line = re.sub(r'\s{2,}(#|<-|←|//).*$', '', line)
    line = re.sub(r'\s+#\s.*$', '', line)
    line = re.split(r'\s\|\s', line)[0]
    return re.sub(r'\s+', ' ', PROMPT.sub('', line)).strip()


def is_nsx(cmd, nsx_page):
    w = cmd.split()
    if len(w) < 2 or w[0] not in VERBS or not re.fullmatch(r'[a-z0-9-]+', w[1]):
        return False
    return nsx_page


def problems(text, nsx_page):
    """Yield (command, reason) for each command that the official lists don't have."""
    govc = reference()['govc']
    body = re.sub(r'\A---\n.*?\n---\n', '', text, flags=re.S)
    lines = []
    for m in FENCE.finditer(body):
        lines += [(ln, 'block') for ln in m.group(3).split('\n')]
    for ln in FENCE.sub('', body).split('\n'):
        if not EXEMPT.search(ln):
            lines += [(c, 'inline') for c in INLINE.findall(ln)]
    seen = set()
    for raw, kind in lines:
        if raw.lstrip().startswith('#'):
            continue
        for m in re.finditer(r'(?:^|[\s|;(])govc ([a-z][\w.]*)((?:\s+-[a-z][\w.-]*)*)', raw):
            name = m.group(1)
            if name not in govc:
                if (name, 1) not in seen:
                    seen.add((name, 1))
                    yield f'govc {name}', 'not a govc command'
        for part in re.split(r'\s*;\s*', raw) if kind == 'inline' else [raw]:
            cmd = clean(part)
            if is_nsx(cmd, nsx_page) and cmd not in seen:
                seen.add(cmd)
                # In a sentence, the first words of a command are enough.
                name_only = kind == 'inline' and any(
                    (g + ' ').startswith(cmd + ' ') for g in reference()['nsx'])
                if not name_only and not nsx_ok(cmd):
                    yield cmd, 'not in the NSX CLI guide'


def nsx_file(path, text):
    p = str(path).lower()
    return '/nsx' in p or 'nsx-' in p


def main(args):
    n = 0
    for a in args or ['docs']:
        a = pathlib.Path(a)
        for f in sorted(a.rglob('*.md')) if a.is_dir() else [a]:
            text = f.read_text(encoding='utf-8')
            for cmd, why in problems(text, nsx_file(f, text)):
                n += 1
                print(f'{f}: {cmd}  ({why})')
    print('problems:', n)
    return bool(n)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
