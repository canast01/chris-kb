#!/usr/bin/env python3
"""Check 84: PowerShell commands and options that Microsoft Learn or Veeam doesn't list.

powershell_cli_reference.json holds the commands used on this site, with their options, read
from learn.microsoft.com and helpcenter.veeam.com. A new command must be added there after you looked it up:
  python3 scripts/powershell_cli_check.py --add Get-Something   (needs the internet)
  python3 scripts/powershell_cli_check.py [FOLDER]              (offline, checks all pages)
"""
import html, json, pathlib, re, subprocess, sys

HERE = pathlib.Path(__file__).parent
FILE = HERE / 'powershell_cli_reference.json'
COMMON = set('verbose debug erroraction warningaction informationaction errorvariable warningvariable informationvariable '
             'outvariable outbuffer pipelinevariable whatif confirm progressaction ea ev wa ov pv vb db cf wi'.split())
OPERATORS = set('eq ne gt lt ge le ceq cne ieq ine like notlike clike match notmatch cmatch and or xor not in notin contains notcontains '
                'join split replace creplace f is isnot as band bor bxor bnot shl shr'.split())
# other makers' commands: they have their own checks, or no public list
OTHERS = re.compile(r'-(PAS|PSF|VI[A-Z]|VMHost|Vsan|Spbm|HV(Server|Machine|Pool|Local)|Sm[A-Z]|ADSync|Pester|OSConfig|Datastore|VMGuest|VMScript|VD|VirtualSwitch|VirtualPort|Snapshot|HardDisk|NetworkAdapter)')
# names from VMware PowerCLI belong to check 81, also where Hyper-V has the same name
VMWARE = set(json.loads((HERE / 'vmware_cli_reference.json').read_text())['names'])


def load():
    return json.loads(FILE.read_text())['commands']


def clean(block):
    block = re.sub(r'<#.*?#>', '', block, flags=re.S)
    block = re.sub(r'@"\n.*?\n"@|@\'\n.*?\n\'@', 'Q', block, flags=re.S)
    block = re.sub(r'`"|``', '', block)
    block = re.sub(r'"[^"\n]*"|\'[^\'\n]*\'', 'Q', block)
    block = re.sub(r'(?m)^\s*#.*$|(?<=\s)#.*$', '', block)
    block = re.sub(r'`[ \t]*\n\s*', ' ', block)
    return re.sub(r'<[A-Za-z][\w ./-]*>', 'X', block)


def options(rest):
    """The options of one command: cut at its end, leave out what stands in brackets."""
    out, depth = '', 0
    for ch in rest:
        if ch in '({[':
            depth += 1
        elif ch in ')}]':
            depth -= 1
            if depth < 0:
                break
        elif depth == 0:
            if ch in '|;\n':
                break
            out += ch
    for p in re.findall(r'(?<=\s)-([A-Za-z]\w*)', out):
        if p.lower() in OPERATORS:
            return
        yield p


def problems(text, ref):
    for lang, block in re.findall(r'^[ ]*```([\w-]*)[^\n]*\n(.*?)^[ ]*```', text, re.S | re.M):
        if lang.lower() not in ('powershell', 'ps1', 'pwsh'):
            continue
        block = clean(block)
        own = {x.lower() for x in re.findall(r'(?i)(?:function|filter)\s+(?:global:)?([\w-]+)', block)}
        for m in re.finditer(r'(?<![\w$.\-/\\=:@])([A-Z][a-zA-Z]+-[A-Z][A-Za-z0-9]+)(?![\w-]|\.\w)', block):
            name = m[1].lower()
            before = block[block.rfind('\n', 0, m.start()) + 1:m.start()]
            # Get-Help and Mock take a command name as a value. "Widget" is an example name
            if name in own or name in VMWARE or OTHERS.search(m[1]) or name.endswith('-widget') or re.search(r'(?i)\b(get-help|mock|should -invoke)\s+(-\w+\s+)?$', before):
                continue
            if name not in ref:
                if re.search(r'(^|[|;({=]|\breturn\b|\bif\b)\s*$', before):
                    yield m[1], 'Microsoft and Veeam list no such command (or it is not in the saved list yet)'
                continue
            known = ref[name]
            if known is None:
                continue
            for p in options(block[m.end():]):
                q = p.lower().replace('_', '-')
                if q not in COMMON and not any(x.startswith(q) for x in known):
                    yield m[1], f'has no option -{p}'


def look_up(name):
    def get(url):
        return subprocess.run(['curl', '-sL', '--compressed', '-m', '60', url], capture_output=True, text=True).stdout
    if re.search('-(VBR|NetApp)', name, re.I):
        page = html.unescape(re.sub(r'<(script|style).*?</\1>|<[^>]+>', ' ', get(f'https://helpcenter.veeam.com/docs/vbr/powershell/{name.lower()}.html'), flags=re.S))
        syntax = re.search(r'\bSyntax\b(.*?)Detailed Description', page, re.S)
        if not syntax:
            sys.exit(f'Veeam has no {name}')
        return sorted({p.lower() for p in re.findall(r'\[?\s*-\s*([A-Z]\w+)', syntax[1].replace(name, ' '))})
    found = json.loads(get('https://learn.microsoft.com/api/apibrowser/powershell/search?api-version=0.2&locale=en-us&%24top=25&search=' + name))['results']
    pages = [r['url'] for r in found if r['displayName'].lower() == name.lower()]
    if not pages:
        sys.exit(f'Microsoft Learn has no {name}')
    return sorted({p.lower() for u in pages[:3] for p in re.findall(r'<h3[^>]*id="-([^"]+)"', get('https://learn.microsoft.com/en-us' + u))})


if __name__ == '__main__':
    if sys.argv[1:2] == ['--add']:
        data = json.loads(FILE.read_text())
        for n in sys.argv[2:]:
            data['commands'][n.lower()] = look_up(n)
            print(n, len(data['commands'][n.lower()]), 'options')
        data['commands'] = dict(sorted(data['commands'].items()))
        FILE.write_text(json.dumps(data, indent=0))
        sys.exit()
    ref = load()
    box = '```powershell\n%s\n```\n'
    assert not list(problems(box % 'Get-Service -Name a | Where-Object { $_.Status -eq "Running" }\n$x = (Get-Date).AddDays(-1)', ref))
    assert list(problems(box % 'if ((Get-Service -Nome a)) { 1 }', ref)) and list(problems(box % 'Get-Servise', ref))
    root = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parent / 'docs'
    n = 0
    for f in sorted(root.rglob('*.md')):
        for what, why in dict.fromkeys(problems(f.read_text(), ref)):
            n += 1
            print(f'{f.relative_to(root)}: {what} {why}')
    print('problems:', n)
