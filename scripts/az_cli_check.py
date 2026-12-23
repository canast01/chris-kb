"""Compare az commands and options in a page with Microsoft's published Azure CLI reference.

Used by Check 73 in site_audit.py. az_cli_reference.json was taken from
learn.microsoft.com/cli/azure on 2026-12-22. It holds only the command groups this site uses, so
"not in the saved reference" can also mean a new group: look it up at Microsoft, then add it with
    python3 scripts/az_cli_check.py --add <group>      (for example: --add network/bastion)
Self-test: python3 scripts/az_cli_check.py
"""
import html
import json
import os
import re
import sys

_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'az_cli_reference.json')
_REF = json.load(open(_FILE))
_PREFIX = {'-'.join(k.split('-')[:n]) for k in _REF for n in range(2, len(k.split('-')))}
_GLOBAL = {'--output', '-o', '--query', '--debug', '--verbose', '--only-show-errors', '--help', '-h', '--subscription', '--ids'}
_WORDS = r'((?:[a-z][a-z0-9-]*[ \t]+)*[a-z][a-z0-9-]*)'


def _commands(text):
    """Yield (words, rest, line) for each az command in shell blocks and inline code."""
    for block in re.findall(r'^[ ]*```(?:bash|sh|shell|powershell|console)[^\n]*\n(.*?)^[ ]*```', text, re.S | re.M):
        for line in re.sub(r'\\\n\s*', ' ', block).splitlines():
            if not line.lstrip().startswith('#'):
                for m in re.finditer(r'(?:^|[\s($`"|;&])az ' + _WORDS + r'(.*)$', line):
                    yield m[1].split(), m[2], line.strip()
    for m in re.finditer(r'`az ' + _WORDS + r'([^`\n]*)`', re.sub(r'^[ ]*```.*?^[ ]*```', '', text, flags=re.S | re.M)):
        yield m[1].split(), m[2], m[0]


def problems(text):
    """Return [(command, reason)] for each az command or option Microsoft doesn't list."""
    found = []
    for words, rest, line in _commands(text):
        n = next((n for n in range(len(words), 0, -1) if 'az-' + '-'.join(words[:n]) in _REF), 0)
        if not n:
            # "az network watcher" alone names a group, not a command
            if 'az-' + '-'.join(words) not in _PREFIX or re.search(r'(^|\s)--?(?!help\b)[a-z]', rest):
                found.append((line[:120], 'not in the saved reference'))
            continue
        plain = re.sub(r'\$\([^)]*\)', 'Q', rest)
        plain = re.sub(r'"(?:[^"\\]|\\.)*"|\'[^\']*\'', 'Q', plain)
        plain = re.split(r'\s(?:\||&&|;|>|#)|\)|"', plain)[0]
        options = _REF['az-' + '-'.join(words[:n])]
        for o in re.findall(r'(?:^|\s)(--?[a-z][a-z0-9-]*)', plain):
            if o not in _GLOBAL and o not in options:
                found.append((line[:120], f'"az {" ".join(words[:n])}" has no option {o}'))
    return found


def _add(group):
    import urllib.request
    with urllib.request.urlopen('https://learn.microsoft.com/en-us/cli/azure/' + group, timeout=60) as r:
        page = r.read().decode()
    heads = [(m.start(), m[1]) for m in re.finditer(r'<h2[^>]*id="(az-[a-z0-9-]+)"', page)]
    for i, (start, name) in enumerate(heads):
        end = heads[i + 1][0] if i + 1 < len(heads) else None
        plain = html.unescape(re.sub('<[^>]+>', ' ', page[start:end]))
        _REF[name] = sorted(set(re.findall(r'(?<![\w-])(--?[a-zA-Z][a-z0-9-]*)(?![\w-])', plain)) - _GLOBAL)
    json.dump(_REF, open(_FILE, 'w'), separators=(',', ':'), sort_keys=True)
    print('added or updated:', len(heads))


if __name__ == '__main__':
    if sys.argv[1:2] == ['--add']:
        _add(sys.argv[2])
        sys.exit()
    b = lambda s: '```bash\n' + s + '\n```\n'
    for good in ('az vm list --query "[].{a:name}" --output table', 'az vm create \\\n  --resource-group x --name y',
                 'az vm list --query "$(date -u -d "1 hour ago")"', 'x=$(az account show --query id -o tsv)', '# az nothing real'):
        assert not problems(b(good)), good
    assert not problems('Use `az network watcher` or `az vm deallocate`.')
    for wrong in ('az vm list-everything', 'az vm create --colour blue', 'az network vnet list-usage --name x', 'az nonsense run'):
        assert problems(b(wrong)), wrong
    print('self-test passed,', len(_REF), 'commands')
