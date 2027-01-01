#!/usr/bin/env python3
"""Check 83: does code on the site switch off security checks, hold a password,
or contain Python that can't run? Offline. Alone: python3 scripts/code_safety_check.py
"""
import pathlib, re, sys, textwrap, warnings

UNSAFE = [
    (r'\bverify\s*=\s*False\b|\bCERT_NONE\b|_create_unverified_context|check_hostname\s*=\s*False', 'certificate check is off'),
    (r'\bvalidate_certs:\s*(false|no)\b|-SkipCertificateCheck|TrustAllCert|ServerCertificateValidationCallback\s*=', 'certificate check is off'),
    (r'\bcurl\b[^|\n#]*\s(-[a-zA-Z]*k[a-zA-Z]*|--insecure)(\s|$)', 'certificate check is off'),
    (r'InvalidCertificateAction\s+(Ignore|Warn)', 'certificate check is off'),
    (r'StrictHostKeyChecking[ =]no\b|AutoAddPolicy\(|ansible_host_key_checking\s*[:=]\s*[Ff]alse', 'host key check is off'),
    (r'ConvertTo-SecureString\s+(-String\s+)?["\'][^"\'$<{]{4,}["\']\s+-AsPlainText', 'a password is in the code'),
]
WARNS = re.compile(r"\b(never|don't|do not|avoid|wrong|bad|instead of|stop using)\b", re.I)


def problems(text):
    for block in re.finditer(r'^([ ]*)```([\w-]*)[^\n]*\n(.*?)^\1```', text, re.S | re.M):
        lines = block[3].split('\n')
        for i, line in enumerate(lines):
            for pattern, why in UNSAFE:
                # a line that searches for or warns about the setting, or that stands under such a warning, is fine
                if re.search(pattern, line) and not re.match(r'\s*(grep|rg|Select-String)\b', line) and not WARNS.search(line) and not (i and lines[i - 1].strip().startswith('#') and WARNS.search(lines[i - 1])):
                    yield line.strip()[:90], why
        if block[2] in ('python', 'py', 'python3') and '...' not in block[3]:
            code = textwrap.dedent(re.sub(r'(?m)^\s*(?:!|%|\$ |>>> ).*$', '', block[3]))
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter('ignore')
                    compile(re.sub(r'<[A-Za-z][\w -]*>', 'X', code), 'block', 'exec', dont_inherit=True)
            except SyntaxError as e:
                yield (e.text or '').strip()[:90], f'Python can not run this: {e.msg}'


if __name__ == '__main__':
    assert list(problems("```python\nrequests.get(u, verify=False)\n```\n"))
    assert list(problems("```bash\ncurl -sk https://x\n```\n")) and not list(problems("```bash\ncurl -s https://x  # never use -k\n```\n"))
    assert list(problems("```python\nx = 1\ndef f():\n    x = 2\n    global x\n```\n"))
    root = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).parent.parent / 'docs'
    n = 0
    for f in sorted(root.rglob('*.md')):
        for what, why in problems(f.read_text()):
            n += 1
            print(f'{f.relative_to(root)}: {why}: {what}')
    print('problems:', n)
