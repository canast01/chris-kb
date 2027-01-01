#!/usr/bin/env python3
"""Find esxcli and PowerCLI commands, options and field names that Broadcom doesn't list.

The list (vmware_cli_reference.json) comes from developer.broadcom.com: esxcli 8.0.3 to 9.1, and
PowerCLI. Only code blocks are checked, so a page can still say that a command doesn't exist.
Add a new command by hand in the JSON file, after you looked it up there.

  python3 scripts/vmware_cli_check.py         self-test
  python3 scripts/vmware_cli_check.py FILE    check a page
"""
import json, pathlib, re, sys

_R = json.loads((pathlib.Path(__file__).parent / 'vmware_cli_reference.json').read_text())
ESX, NAMES, PARAMS, FIELDS = _R['esxcli'], set(_R['names']), _R['parameters'], _R['fields']
_FAMILY = re.compile(r'-(VM(Host|Guest)?|VI[A-Z]\w*|VMHost\w+|Vsan\w+|Spbm\w+|VD\w+|Drs\w+|HardDisk|Snapshot|Datastore|ResourcePool|OSCustom\w+)$')
_COMMON = set('verbose debug erroraction warningaction informationaction errorvariable warningvariable outvariable outbuffer pipelinevariable whatif confirm progressaction ea'.split())
_OPERATORS = set('eq ne gt lt ge le like notlike match notmatch and or not in notin contains join split replace f is isnot as'.split())
_GLOBAL = {'--formatter', '--debug', '--help', '-h', '-?', '--format-param', '--server', '-s', '-u', '-p', '--username', '--password', '--thumbprint', '-d'}
_TABLE = 'select select-object sort sort-object format-table ft format-list fl'.split()


def _esxcli(line):
    for m in re.finditer(r'(?<![\w/-])esxcli((?: +-{1,2}[a-z-]+(?:=\S+)?)*)((?: [a-z0-9][A-Za-z0-9-]*)+)([^\n]*)', line):
        words, rest = m[2].split(), m[3]
        n = next((n for n in range(len(words), 0, -1) if ' '.join(words[:n]) in ESX), 0)
        if not n:
            yield m[0].strip()[:90], 'esxcli has no such command'
            continue
        plain = re.split(r'\s(?:\||&&|;|>|2>|#)|[;|)]', re.sub(r'"[^"]*"|\'[^\']*\'', 'Q', rest))[0]
        name = ' '.join(words[:n])
        for o in set(re.findall(r'(?:^|\s)(--?[A-Za-z][\w-]*)', plain)) - _GLOBAL - set(ESX[name]):
            yield m[0].strip()[:90], f'"esxcli {name}" has no option {o}'


def _parameters(line, own):
    line = re.sub(r'"[^"]*"|\'[^\']*\'', 'Q', line)
    for m in re.finditer(r'(?<![\w$.-])([A-Z][a-z]+-[A-Z][A-Za-z0-9]+)\b([^|;\n]*)', line):
        c, seg = m[1].lower(), m[2]
        if c not in NAMES:
            if _FAMILY.search(m[1]) and c not in own:
                yield m[0].strip()[:90], f'PowerCLI has no {m[1]}'
            continue
        if c not in PARAMS:
            continue
        depth = 0
        for i, ch in enumerate(seg):
            depth += (ch in '({[') - (ch in ')}]')
            if depth < 0:
                seg = seg[:i]
                break
        while re.search(r'[({\[][^(){}\[\]]*[)}\]]', seg):
            seg = re.sub(r'[({\[][^(){}\[\]]*[)}\]]', 'Q', seg)
        for p in re.findall(r'(?<=\s)-([A-Za-z]\w*)', seg):
            q = p.lower()
            if q in _OPERATORS:
                break
            if q not in _COMMON and not any(x.lower().startswith(q) for x in PARAMS[c]):
                yield m[0].strip()[:90], f'{m[1]} has no -{p}'


def _fields(lines):
    var = {}
    for l in lines:
        m = re.match(r'\s*(?:\$(\w+)\s*=\s*)?\(?([A-Z]\w+-[A-Z]\w+)([^|]*)((?:\|.*)?)$', l)
        a = re.match(r'\s*\$(\w+)\s*=', l)
        for v, n in re.findall(r'\$(\w+)\.([A-Za-z]\w*)', l):
            if var.get(v) and n.lower() not in FIELDS[var[v]] + ['count', 'length']:
                yield l.strip()[:90], f'{var[v]} gives no field {n}'
        if a:
            var[a[1]] = None
        if not (m and m[2].lower() in FIELDS):
            continue
        c, stages = m[2].lower(), [s.strip() for s in m[4].split('|')[1:]]
        for s in stages:
            head = s.split(' ')[0].lower()
            if head not in _TABLE + ['where-object', 'where', '?', 'foreach-object', '%']:
                break
            found = re.findall(r'\$_\.([A-Za-z]\w*)', s)
            if head in _TABLE:
                body = re.sub(r'@\{.*?\}\}?', '', s[len(head):])
                body = re.sub(r'-(First|Last|Skip)\s+\d+|-\w+', '', body)
                found += [w for w in (x.strip().split(' ')[0].strip('()') for x in body.split(',')) if re.fullmatch(r'[A-Za-z]\w*', w)]
            for n in found:
                if n.lower() not in FIELDS[c]:
                    yield l.strip()[:90], f'{m[2]} gives no field {n}'
            if head not in ('where-object', 'where', '?', 'sort', 'sort-object'):
                break
        else:
            if m[1]:
                var[m[1]] = c


def problems(text):
    """Return [(command, reason)] for the code blocks of one page."""
    out = []
    for lang, b in re.findall(r'^[ ]*```([^\n]*)\n(.*?)^[ ]*```', text, re.S | re.M):
        lang = lang.split(' ')[0].strip().lower()
        if lang in ('powershell', 'ps1', 'pwsh'):
            b = re.sub(r'<#.*?#>', '', b, flags=re.S)
            b = re.sub(r'(?m)^\s*#.*$|\s#\s.*$', '', b)
            b = re.sub(r'`[ \t]*\n\s*', ' ', b)
            b = re.sub(r'([|,{(])[ \t]*\n\s*', r'\1 ', b)
            b = re.sub(r'\n\s*([|}])', r' \1', b)
            lines = b.split('\n')
            own = {x.lower() for x in re.findall(r'function\s+(?:global:)?([\w-]+)', b)}
            for l in lines:
                out += _parameters(l, own)
                if re.match(r'(?:.*[{;]\s*)?\s*\$(host|pid|home)\s*=[^=]', l, re.I):
                    out.append((l.strip()[:90], 'PowerShell keeps this variable name for itself'))
            out += _fields(lines)
        elif lang in ('', 'bash', 'sh', 'shell', 'console'):
            for l in re.sub(r'\\\n\s*', ' ', b).split('\n'):
                if not l.strip().startswith('#'):
                    out += _esxcli(l)
    return list(dict.fromkeys(out))


if __name__ == '__main__':
    if len(sys.argv) > 1:
        for p in problems(open(sys.argv[1], encoding='utf-8').read()):
            print(*p, sep='  <-  ')
        sys.exit()
    ps, sh = '```powershell\n%s\n```\n', '```bash\n%s\n```\n'
    good = [ps % 'Get-VM -Name a | Select-Object Name', ps % '$u = Get-VsanSpaceUsage -Cluster $c\n$u.FreeSpaceGB / 1',
            ps % '# Get-VsanNothing', sh % 'esxcli system maintenanceMode set --enable true', sh % 'esxcli --formatter=csv network nic list | grep -i up',
            '`Get-VsanClusterHealthSummary` does not exist', ps % 'if ($host.Name -eq "a") { 1 }', ps % 'function Get-VMThing { 1 }\nGet-VMThing']
    bad = [ps % 'Get-VsanSpaceUsage | Select UsedCapacityGB', ps % '$u = Get-VsanSpaceUsage -Cluster $c\n$u.TotalCapacityGB', ps % 'New-SpbmCapability -Name a',
           ps % 'New-VsanFaultDomain -Name a `\n  -Cluster $c', sh % 'esxcli vsan debug component list', sh % 'esxcli vsan health cluster list --cluster-name a', ps % '$host = 1']
    wrong = [g for g in good if problems(g)] + [b for b in bad if not problems(b)]
    print(*wrong, sep='\n') if wrong else print('ok')
    sys.exit(bool(wrong))
