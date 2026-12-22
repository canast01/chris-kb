"""Compare ncli and acli commands in a page with the official AOS 7.3 command reference.

Used by Check 73 in site_audit.py. The reference data in nutanix_cli_reference.json was
taken from portal.nutanix.com (Command-Ref-AOS-v7_3) on 2026-12-22.
Self-test: python3 scripts/nutanix_cli_check.py
"""
import json
import os
import re

_REF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'nutanix_cli_reference.json')))
_ACLI, _NCLI, _ALIAS = _REF['acli'], _REF['ncli'], _REF['alias']
_CMD = re.compile(r'(?<![\w./-])(ncli|acli)\s+([^|;&`)\'"<>]*(?:<[^>]*>[^|;&`)\'"<>]*|"[^"]*"[^|;&`)\'"<>]*)*)')
# In Nutanix's own maintenance-mode procedure, but missing from its command reference.
_ALSO_VALID = re.compile(r'^host (?:edit|update) id=\S+ enable-maintenance-mode=(?:true|false)$')


def _check(tool, rest):
    words = re.sub(r'"[^"]*"', 'X', re.sub(r'<[^>]*>', 'X', rest)).split()
    words = [w for w in words if not w.startswith('-')]
    if not words or _ALSO_VALID.match(' '.join(words)):
        return ''
    args = [w.split('=')[0] for w in words if '=' in w]
    if tool == 'acli':
        if '.' not in words[0]:
            return ''
        if words[0] not in _ACLI:
            return 'no such acli command'
        ref = _ACLI[words[0]]
        bad = [a for a in args if a not in ref['opt'] + ref['req']]
        return f'unknown argument {", ".join(bad)}' if bad else ''
    entity = _ALIAS.get(words[0], words[0])
    if entity not in _NCLI:
        return f'no such ncli entity "{words[0]}"' if len(words) > 1 and re.match(r'[a-z-]+$', words[1]) else ''
    if len(words) < 2 or words[1] == 'help':
        return ''
    if words[1] not in _NCLI[entity]:
        return f'"{entity}" has no operation "{words[1]}"'
    ref = _NCLI[entity][words[1]]
    bad = [a for a in args if a not in ref['opt'] + ref['req']]
    missing = [a for a in ref['req'] if a not in args]
    if bad:
        return f'unknown argument {", ".join(bad)}'
    return f'required argument missing: {", ".join(missing)}' if missing else ''


def problems(text):
    """Return [(command, reason)] for each wrong command in code blocks and inline code."""
    text = re.sub(r'\\\n\s*', ' ', text)
    code = [line for block in re.findall(r'^[ ]*```[^\n]*\n(.*?)^[ ]*```', text, re.M | re.S) for line in block.split('\n')]
    code += re.findall(r'`([^`\n]+)`', re.sub(r'^[ ]*```.*?^[ ]*```', '', text, flags=re.M | re.S))
    found = []
    for line in code:
        for m in _CMD.finditer(re.sub(r'(?:^|\s)#\s.*$', '', line)):
            why = _check(m[1], m[2].strip())
            if why:
                found.append((f'{m[1]} {m[2].strip()}'[:120], why))
    return found


if __name__ == '__main__':
    good = ['ncli host list', 'acli vm.on <vm>', 'ncli host edit id=<id> enable-maintenance-mode=false',
            'ncli alerts list max-alerts=20 | grep x', 'ncli container edit name=<c> adv-capacity=<GiB>']
    wrong = ['ncli alert list severity=critical', 'ncli multicluster add-to-multicluster', 'acli vm.power_on x',
             'ncli protection-domain migrate name=<a>', 'ncli cluster info foo=1']
    for c in good:
        assert not problems(f'```bash\n{c}\n```\n'), c
        assert not problems(f'Run `{c}` now'), c
    for c in wrong:
        assert problems(f'```bash\n{c}\n```\n'), c
    print('self-test OK')
