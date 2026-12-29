---
tags:
  - troubleshooting
  - python
  - automation
  - known-issues
description: "Changes in Python 3.12 to 3.15 and in common packages that break automation scripts, with the error you see and what to do."
---
# Python (Automation Scripts) — Known Issues and Error Codes

<div class="kb-summary">
Changes in Python that break older scripts, and what to do.

*Applies to: Python 3.11 to 3.15*
</div>

```d2
direction: right
a: "Read the error"
b: "Find it here"
c: "Fix the code"
d: "Test on the\nnew version"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from the [Python](https://docs.python.org/3/), [pip](https://pip.pypa.io/en/stable/) and [requests](https://requests.readthedocs.io/en/latest/) documentation, read in December 2026. Nothing here was run on a production server.

## Before you begin

- **Access:** the script's Git repository
- **Changes:** test on a test server first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value. The examples use the folder `/opt/automation/<project>` and the account `automation`

## Removed from Python

| You see | Since | Use instead |
|---|---|---|
| `No module named 'distutils'` | 3.12 | `setuptools`, `shutil`, or a newer version of the package |
| `No module named 'imp'` | 3.12 | `importlib` |
| `No module named 'pkg_resources'` | 3.12 environments don't include `setuptools` | `importlib.metadata`, or a newer version of the package |
| `No module named 'telnetlib'` | 3.13 | SSH. Telnet sends passwords in clear text |
| `No module named 'cgi'`, `'crypt'` or `'pipes'` | 3.13 | See [what was removed](https://docs.python.org/3/whatsnew/3.13.html) |
| `2to3: command not found` | 3.13 | Write old Python 2 code again |

If the error comes from a package and not from your code, update that package.

## Changed Behavior

| You see | Since | Do this |
|---|---|---|
| A certificate that worked is refused, such as `Missing Authority Key Identifier` | 3.13 checks more strictly | Get a correct certificate from your CA. Ask your PKI team |
| `datetime.utcnow() is deprecated` | 3.12 | `datetime.now(timezone.utc)` |
| `invalid escape sequence` | 3.12 warns more clearly | Write `r"\d"` for patterns |
| `can't pickle` with `multiprocessing` on Linux | 3.14 starts processes in another way | Put the start of the program under `if __name__ == "__main__":` |

## pip and Packages

| You see | Why | Do this |
|---|---|---|
| `externally-managed-environment` | Newer Linux versions protect the system's Python | Use a [virtual environment](../deploy/index.md#create-a-virtual-environment) |
| `bad interpreter: No such file or directory` | The environment was moved, or its Python was removed | Create it again |
| pip accepts your company's CA, but `requests` doesn't | pip also uses the system's list. `requests` has its own | [Tell `requests` which list to use](../security/encryption/index.md#check-certificates) |

## Old Advice That's Wrong

- **"Add the CA to the system, and `requests` works."** Not by itself, because `requests` has its own list
- **"Use `--trusted-host` behind a proxy."** It turns off the check that protects you from changed packages
- **"Use `--break-system-packages`."** It can break the tools of your Linux
- **"Run it with more rights."** Find out which right is missing

## Verify

```bash
python -W error::DeprecationWarning -m pytest
python -m pip check
```

Both end without errors on the new version.

## See also

- [Common issues](common-issues/index.md)
- [Install and upgrade](../operations/install-upgrade/index.md)
- [What's new in Python](https://docs.python.org/3/whatsnew/)
