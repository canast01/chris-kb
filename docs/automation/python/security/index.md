---
tags:
  - python
  - security
description: "Python automation security: keep passwords out of code, check packages, and avoid the most dangerous functions."
---
# Python Automation — Security

<div class="kb-summary">
Protect passwords, packages and the systems that your scripts reach.

*Applies to: Python 3.11 to 3.15, checked on 2026-12-31*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="authentication/">
  <strong>Authentication</strong>
  <span>Keys, tokens and sign-in.</span>
</a>

<a class="kb-card" href="access-control/">
  <strong>Access Control</strong>
  <span>Give a script only the rights it needs.</span>
</a>

<a class="kb-card" href="encryption/">
  <strong>Encryption</strong>
  <span>TLS and stored secrets.</span>
</a>

<a class="kb-card" href="hardening/">
  <strong>Hardening</strong>
  <span>Safe code and safe packages.</span>
</a>

</div>

## Never do this

| Don't | Because | Better |
|---|---|---|
| `verify=False` in `requests` | Never on a real system: anybody in between can read and change the traffic | Give it your company's CA file: `verify="/path/ca.pem"` |
| `subprocess.run(text, shell=True)` with input from outside | The input can start other commands | A list: `subprocess.run(["ping", "-c", "1", host])` |
| `pickle.load` on a file from others | It can run any code | JSON |
| `yaml.load` with an unsafe loader | It can create any object | `yaml.safe_load` |
| Passwords in code or in Git | They stay in the history | A vault, or variables that the job sets |

**A password was in Git?** Change it first. Removing the line isn't enough.

Sources: [requests](https://requests.readthedocs.io/en/latest/user/advanced/#ssl-cert-verification), [subprocess](https://docs.python.org/3/library/subprocess.html#security-considerations), [pickle](https://docs.python.org/3/library/pickle.html).
