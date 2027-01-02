---
tags:
  - python
  - troubleshooting
description: "Who can help with a Python problem: your own team, the project of the package or Python itself, and what to do after a security hole or a leaked key."
---
# Python — Escalation

<div class="kb-summary">
Who can help, and what they need from you.

*Applies to: Python 3.10 and later*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "Where does\nit fail?" {shape: diamond}
n: "Network, certificate\nor server: its team"
p: "In a package:\nits project"
c: "In Python itself:\nGitHub"
q -> n
q -> p
q -> c
```
## Before you begin

- **Look for a change first.** Most of the time it's a new version of a package
- **Make a small script** that shows the error, without your data
- **Try it in a new environment,** not in the one on production

!!! danger "Logs can contain secrets"
    Logs, dumps and transcripts can hold passwords, keys and customer data. Ask your security team what you may send. Use only the upload of the case, never email or chat. Was a password sent by mistake? Tell the security team at once, and change the password.

## 1. A Key or Password Leaked?

Do this **before** you look for the cause:

1. **Replace the key**, and switch off the old one. Deleting it from the log or from Git isn't enough.
2. Tell your security team.
3. Look in the logs of the service: who used the old key?

## 2. Don't Make It Worse

| Don't | Do |
|---|---|
| `pip install --upgrade` on production | Test it in a new environment first |
| `sudo pip install` into the Python of the system | Use a venv. Otherwise tools of the system can break |
| `except: pass` | Write the error in the log, and stop |

**A certificate error?** Repair the certificate, or add your CA with `REQUESTS_CA_BUNDLE=<file>`. Never switch the check off.

## 3. Go Back to the Last Good Versions

```bash
python3 -m pip freeze > now.txt
diff requirements.txt now.txt
# Test with the old versions, next to the real one
python3 -m venv /tmp/test && /tmp/test/bin/pip install -r requirements.txt
```

**Does a package have a known security hole?**

```bash
/tmp/test/bin/pip install pip-audit
/tmp/test/bin/pip-audit -r requirements.txt
```

## 4. Ask the Right People

| Problem | Where |
|---|---|
| Certificate, network, rights | the team of that server |
| A package | its project. `pip show <package>` shows the address |
| A package of a manufacturer, such as `netapp_ontap` | the support of the manufacturer |
| Python itself | [GitHub](https://github.com/python/cpython/issues). Search first. **Everyone can read it** |
| A security hole that nobody knows yet | **not** in public. For Python: [python.org](https://www.python.org/dev/security/) |

**Send this:** the version of Python and of the package, the operating system, the small script, and the whole traceback.

## Verify resolution

- [ ] The script works, started the same way as normally
- [ ] The versions that work are in `requirements.txt`, with `==`
- [ ] Leaked keys are replaced
- [ ] Workarounds have a date when somebody checks them again

## See also

- [Python — Diagnostics](../diagnostics/index.md)
- [Python — Common Issues](../common-issues/index.md)
