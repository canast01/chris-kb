"""Compare ONTAP commands, options and field names in a page with NetApp's command reference.

Used by Check 80 in site_audit.py. ontap_cli_reference.json was taken from
docs.netapp.com/us-en/ontap-cli on 2026-12-31. It holds only the commands this site uses, so
"not in the saved reference" can also mean a new command: look it up at NetApp, then add it with
    python3 scripts/ontap_cli_check.py --add "volume move start"
Self-test: python3 scripts/ontap_cli_check.py
"""
import html
import json
import os
import re
import sys

_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ontap_cli_reference.json')
_REF = json.load(open(_FILE)) if os.path.exists(_FILE) else {}
_PREFIX = {'-'.join(k.split('-')[:n]) for k in _REF for n in range(1, len(k.split('-')))}
# Only words that other products on this site don't use in the same way
_START = re.compile(
    r'(?:(?:snapmirror|vserver|qos|snaplock|metrocluster)(?= )'
    r'|volume (?:show|create|modify|size|move|autosize|efficiency|snapshot|clone|quota|encryption|offline|online|mount|unmount|delete|recovery-queue)'
    r'|storage (?:aggregate|disk|failover|shelf|encryption)|network (?:interface|port|route|fcp|ping)|lun (?:show|create|igroup|map|mapping|modify|delete)'
    r'|cluster (?:show|image|ring|ha|time-service|peer|identity|ping-cluster)|system (?:node|health|image|configuration|snmp|license|timeout)'
    r'|event (?:log|catalog|notification|filter)|statistics (?:show|start|stop|top)'
    r'|security (?:login|certificate|key-manager|ssh|ssl|audit|config|protocol|saml-sp))(?![\w-])')


def _commands(text):
    for block in re.findall(r'^[ ]*```(?:bash|sh|shell|console)?[ ]*(?:title=[^\n]*)?\n(.*?)^[ ]*```', text, re.S | re.M):
        yield from re.sub(r'\\\n\s*', ' ', block).splitlines()
    yield from re.findall(r'`([^`\n]+)`', re.sub(r'^[ ]*```.*?^[ ]*```', '', text, flags=re.S | re.M))


def problems(text):
    """Return [(command, reason)] for each command, option or field NetApp doesn't list."""
    found = []
    for line in _commands(text):
        line = re.sub(r'^\S*::\S*>\s*', '', re.sub(r'\s+#.*$', '', line.strip()))
        if not _START.match(line):
            continue
        words, rest = re.match(r'([a-z][a-z0-9-]*(?: [a-z][a-z0-9-]*)*)(.*)$', line).groups()
        words = words.split()
        n = next((n for n in range(len(words), 1, -1) if '-'.join(words[:n]) in _REF), 0)
        if not n:
            # "security audit" alone names a group, not a command
            if '-'.join(words) not in _PREFIX or rest.strip():
                found.append((line[:120], 'not in the saved reference'))
            continue
        name = ' '.join(words[:n])
        if re.search(r'\s\|\s*(?:awk|sort|head|tail|wc|grep)\b', rest) and not text.count('ssh '):
            found.append((line[:120], "ONTAP's command line has no awk, sort, head, tail, wc or grep"))
        plain = re.sub(r'"[^"]*"|\'[^\']*\'', 'Q', rest)
        plain = re.split(r'\s(?:\|(?!\|)\s|2?>\s?/|&&|;)', plain)[0]
        if name == 'system node run':
            plain = plain.split('-command')[0]
        options = _REF['-'.join(words[:n])]
        for o in re.findall(r'(?:^|\s)-([a-z][a-z0-9.-]*)', plain):
            if o not in options:
                found.append((line[:120], f'"{name}" has no option -{o}'))
        fields = re.search(r'-fields\s+([a-z0-9.-]+(?:,[a-z0-9.-]+)*)', plain)
        for f in fields[1].split(',') if fields else []:
            if f not in options:
                found.append((line[:120], f'"{name}" has no field {f}'))
    return found


def options_of(page):
    plain = html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'(?s)<(script|style).*?</\1>', ' ', page)))
    return sorted(set(re.findall(r'(?<![\w-])-([a-z][a-z0-9-]*(?:\.[a-z0-9-]+)*)(?![\w-])', plain)))


def _add(command):
    import subprocess  # curl, because some Python installations have no certificate authorities
    name = command.replace(' ', '-')
    page = subprocess.run(['curl', '-sSfL', '-m', '60', f'https://docs.netapp.com/us-en/ontap-cli/{name}.html'],
                          capture_output=True, text=True, check=True).stdout
    _REF[name] = options_of(page)
    json.dump(_REF, open(_FILE, 'w'), separators=(',', ':'), sort_keys=True)
    print(name, len(_REF[name]), 'options')


if __name__ == '__main__':
    if sys.argv[1:2] == ['--add']:
        _add(sys.argv[2])
        sys.exit()
    good = '```bash\nvolume show -vserver s -fields size,percent-used\nstorage disk show -broken\n```\n`security audit`'
    bad = ('```bash\nsnapmirror show -fields lag-time,health\nvolume create -vserver s -export-policy p\n'
           'volume clone delete -volume v\nvolume show | wc -l\n```\n')
    assert problems(good) == [], problems(good)
    assert len(problems(bad)) == 4, problems(bad)
    print('ok')
