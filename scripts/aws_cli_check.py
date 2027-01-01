#!/usr/bin/env python3
"""Check 85: AWS CLI commands and options that AWS doesn't list, and required options that are missing.

aws_cli_reference.json holds the commands used on this site, read from docs.aws.amazon.com/cli/latest/reference.
  python3 scripts/aws_cli_check.py --add ec2 describe-instances   (needs the internet)
  python3 scripts/aws_cli_check.py [FOLDER]                       (offline, checks all pages)
"""
import html, json, pathlib, re, subprocess, sys

FILE = pathlib.Path(__file__).parent / 'aws_cli_reference.json'
GLOBAL = set('--ca-bundle --cli-auto-prompt --cli-binary-format --cli-connect-timeout --cli-error-format --cli-input-json --cli-input-yaml '
             '--cli-read-timeout --color --debug --endpoint-url --generate-cli-skeleton --help --no-cli-auto-prompt --no-cli-pager --no-paginate '
             '--no-sign-request --no-verify-ssl --output --profile --query --region --v2-debug --version'.split())
FROM_FILE = {'--cli-input-json', '--cli-input-yaml', '--generate-cli-skeleton', '--help'}
FENCE = r'^[ \t]*(?:```|~~~)[^\n]*\n(.*?)^[ \t]*(?:```|~~~)'


def load():
    return json.loads(FILE.read_text())['commands']


def cut(rest):
    """One command without its values, up to a pipe, a redirect or the next command."""
    rest = re.sub(r'<[A-Za-z][^<>|]*>', 'X', rest)
    rest = re.sub(r"'[^']*'|\"[^\"]*\"", 'Q', rest)
    return re.split(r'\s(?:\||&&|\|\||;|>|2>|<)\s?|[`;]', rest)[0]


def commands(text):
    """(command, written in a code block)"""
    for block in re.findall(FENCE, text, re.S | re.M):
        block = re.sub(r'\\\s*\n\s*', ' ', block)
        block = re.sub(r'(?m)^\s*#.*$|(?<=\s)#\s.*$', '', block)
        # values in quotes can go over several lines; keep "$(aws ...)"
        block = re.sub(r"'[^']*'|\"[^\"]*\"", lambda m: m[0].strip('"') if '$(aws ' in m[0] else 'Q', block)
        for line in block.split('\n'):
            line = re.sub(r'(^|\s)#.*', '', line)
            for m in re.finditer(r'(?:^|[$(|;&]\s*|^\s+|\$ )aws\s+(?=[a-z])([^\n]*)', line):
                yield cut(m[1]), True
    for m in re.findall(r'`aws ([a-z][^`]*)`', re.sub(FENCE, '', text, flags=re.S | re.M)):
        yield cut(m), False


def problems(text, ref):
    """(command, what is wrong)"""
    found = []
    services = {k.split()[0] for k in ref}
    for rest, block in commands(text):
        parts = rest.replace(')', ' ').split()
        words = []
        for p in parts:
            if not re.fullmatch(r'[a-z][a-z0-9-]*', p):
                break
            words.append(p)
        options = [p.split('=')[0] for p in parts if re.match(r'--[a-z]', p)]
        name = next((' '.join(words[:n]) for n in (3, 2) if len(words) >= n and ' '.join(words[:n]) in ref), None)
        if not name:
            if len(words) >= 2 and (block or words[0] in services):
                found.append((' '.join(words[:2]), "AWS lists no such command (or it isn't in the saved list yet)"))
            continue
        for o in options:
            if o not in ref[name]['options'] and o not in GLOBAL:
                found.append((name, f'has no option {o}'))
        if block and not FROM_FILE & set(options) and '...' not in rest and '…' not in rest:
            found += [(name, f'needs {o}') for o in ref[name]['required'] if o not in options]
    return found


def look_up(name):
    url = 'https://docs.aws.amazon.com/cli/latest/reference/' + name.replace(' ', '/') + '.html'
    page = subprocess.run(['curl', '-sL', '--compressed', '-m', '60', url], capture_output=True, text=True).stdout
    i = page.find('id="synopsis"')
    if i < 0:
        sys.exit(f'AWS has no {name}')
    text = html.unescape(re.sub('<[^>]+>', '', page[i:i + 60000]))
    text = text[:text.find('Options¶')]
    bare = re.sub(r'\[[^\[\]]*\]', '', re.sub(r'\[[^\[\]]*\]', '', text))
    return {'options': sorted(set(re.findall(r'--[a-z0-9][a-z0-9-]*', text)) - GLOBAL),
            'required': sorted(set(re.findall(r'(--[a-z0-9][a-z0-9-]*) <', bare)))}


if __name__ == '__main__':
    if sys.argv[1:2] == ['--add']:
        name = ' '.join(sys.argv[2:])
        data = json.loads(FILE.read_text())
        data['commands'][name] = look_up(name)
        FILE.write_text(json.dumps(data, separators=(',', ':'), sort_keys=True))
        sys.exit(print(name, data['commands'][name]))
    root = pathlib.Path(sys.argv[1]) if sys.argv[1:] else pathlib.Path(__file__).parent.parent / 'docs'
    ref, n = load(), 0
    for f in sorted(root.rglob('*.md')):
        for name, what in dict.fromkeys(problems(f.read_text(), ref)):
            n += 1
            print(f'{f.relative_to(root)}: {name} {what}')
    print('problems:', n)
