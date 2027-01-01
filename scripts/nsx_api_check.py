#!/usr/bin/env python3
"""Check 82: are the NSX API addresses on the site in Broadcom's own list?

nsx_api_reference.json was made from "all methods" of the NSX API guide for
4.2.5 and 9.1.2. Offline. Try it alone: python3 scripts/nsx_api_check.py
"""
import json, pathlib, re, sys

HERE = pathlib.Path(__file__).parent
VAR = re.compile(r'<[^>\n]+>|\$\{\w+\}|\$\w+|\{\{?[\w. -]+\}\}?')
ADDRESS = re.compile(r'/(?:policy/)?api/v1/[^\s"\'`)|,;\\]*')
# fields that the old scripts read, but that these answers don't have
WRONG_FIELDS = {r"transport-nodes/status\b": r"\[?['\"]results['\"]|total_count|node_deployment_state",
                r"cluster/backups/history\b": r"['\"]results['\"]|\.results",
                r"cluster/api-virtual-ip\?action": r"-X PUT"}


def load():
    table = {}
    for line in json.loads((HERE / 'nsx_api_reference.json').read_text())['methods']:
        method, path = line.split(' ', 1)
        base, _, query = path.partition('?')
        action = re.search(r'action=(\w+)', query)
        table.setdefault(len(base.strip('/').split('/')), []).append((method, base.strip('/').split('/'), action and action[1]))
    return table


def known(table, method, address):
    base, _, query = address.partition('?')
    action = re.search(r'action=(\w+)', query)
    parts = base.strip('/').split('/')
    same = [e for e in table.get(len(parts), []) if all(a == b or b[0] == '{' or a == 'X' for a, b in zip(parts, e[1]))]
    if not same:
        return 'no such address'
    if not any((method is None or e[0] == method) and e[2] == (action and action[1]) for e in same):
        return 'method or action is wrong. Known: ' + ', '.join(sorted({e[0] + (f'?action={e[2]}' if e[2] else '') for e in same}))
    return None


def problems(text, table):
    if not re.search(r'\bNSX\b', text):
        return
    for block in re.finditer(r'^[ ]*```(\w*)[^\n]*\n(.*?)^[ ]*```', text, re.S | re.M):
        if block[1] in ('plantuml', 'd2', 'mermaid'):
            continue
        code = re.sub(r'\\\n\s*', ' ', block[2])
        for wrong, field in WRONG_FIELDS.items():
            for m in re.finditer(wrong, code):
                part = code[code.rfind('\n', 0, m.start()) + 1:m.end() + 400].split('\n\n')[0]
                if re.search(field, part):
                    yield m[0], 'reads a field or uses a method that this address does not have'
        for line in code.split('\n'):
            for m in ADDRESS.finditer(VAR.sub('X', line)):
                address = m[0].rstrip('.:')
                if not re.search(r'nsx|X|\d+\.\d+|api |^\s*(GET|POST|PUT|PATCH|DELETE)\b', line, re.I) or address.endswith('/v1/'):
                    continue
                verb = re.search(r'(?:-X\s*|-Method\s+|--request\s+)(GET|PUT|POST|PATCH|DELETE)\b', line) or re.match(r'\s*(GET|PUT|POST|PATCH|DELETE)\s', line)
                method = verb[1] if verb else 'POST' if re.search(r'\s(-d|--data\S*)\s', line) else 'GET' if 'curl' in line else None
                bad = known(table, method, address)
                if bad and is_nsx(address):
                    yield f'{method or ""} {address}'.strip(), bad


def is_nsx(address):
    return bool(re.match(r'/policy/api|/api/v1/(cluster|transport|trust-management|alarms|node|aaa|edge-clusters|logical|firewall|administration|fabric|pools|upgrade|infra|search)\b', address))


if __name__ == '__main__':
    table = load()
    assert known(table, 'GET', '/api/v1/cluster/status') is None
    assert known(table, 'PUT', '/api/v1/cluster/api-virtual-ip?action=set_virtual_ip')
    assert known(table, 'GET', '/api/v1/transport-node/status')
    root = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / 'docs'
    n = 0
    for f in sorted(root.rglob('*.md')):
        for what, why in problems(f.read_text(), table):
            n += 1
            print(f'{f.relative_to(root)}: {what}: {why}')
    print('problems:', n)
