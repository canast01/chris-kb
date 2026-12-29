---
tags:
  - operations
  - python
description: "Python commands for daily work: virtual environments, pip, running and debugging scripts, and the Python install manager on Windows."
---
# Python Automation — CLI Reference

<div class="kb-summary">
The Python commands you need most, and what each one does.

*Applies to: Python 3.11 to 3.15*
</div>

```d2
direction: right
a: "venv"
b: "pip install"
c: "Run"
d: "pdb"
a -> b -> c
c -> d: "It fails"
```

!!! note "What was checked"
    The facts come from the [Python](https://docs.python.org/3/), [pip](https://pip.pypa.io/en/stable/) and [requests](https://requests.readthedocs.io/en/latest/) documentation, read in December 2026. Nothing here was run on a production server.

## Before you begin

- **Access:** your own account is enough, inside a virtual environment
- **Changes:** running a script on production can change real systems. Use its test mode first
- **Names:** replace anything in `<angle_brackets>` with your own value. The examples use the folder `/opt/automation/<project>` and the account `automation`

## Virtual Environments

| Command | What it does |
|---|---|
| `python3 -m venv .venv` | Creates one |
| `source .venv/bin/activate` | Uses it in this window. On Windows: `.venv\Scripts\Activate.ps1` |
| `deactivate` | Stops using it |
| `.venv/bin/python <script>.py` | Uses it without activating. Best for cron and systemd |

Which Python runs, and where are its packages?

```bash
python -c "import sys; print(sys.executable, sys.version, sys.prefix, sep='\n')"
```

## Packages

Write `python -m pip`, and not just `pip`. Then you always use the pip that belongs to this Python.

| Command | What it does | Changes something? |
|---|---|---|
| `python -m pip list` | Lists the packages | No |
| `python -m pip list --outdated` | Shows newer versions | No |
| `python -m pip show <package>` | Shows version, folder and what needs it | No |
| `python -m pip check` | Finds packages that don't fit together | No |
| `python -m pip install --dry-run <package>` | Shows what it would install | No |
| `python -m pip install -r requirements.txt` | Installs the list | Yes |
| `python -m pip uninstall <package>` | Removes it, but not what came with it | Yes |

A package runs its own code on your computer. Check the name carefully before you install: attackers publish names that look almost right.

## Run a Script

```bash
python script.py --help
python -m <package>.<module>
python -W error::DeprecationWarning script.py
python -m json.tool data.json
```

The third one stops at the first use of something that a later Python will remove.

A script's exit code tells if it worked. 0 means yes:

```bash
python script.py; echo "exit code $?"
```

## Find a Mistake

| Command | What it does |
|---|---|
| `python -m py_compile script.py` | Finds typing mistakes without running it |
| `python -m pdb script.py` | Runs it step by step |
| `python -m pdb -c continue script.py` | Runs it, and stops where it fails |
| `python -X importtime -c "import <module>"` | Shows what makes the start slow |
| `python -m cProfile -s cumtime script.py` | Shows what takes the time |

Or write `breakpoint()` in the code, and the script stops there. Take it out again: in a scheduled job, it fails or waits.

In `pdb`: `n` next line, `s` go into a function, `c` continue, `p <name>` show a value, `w` where am I, `q` quit.

`pdb` really runs the script. On production, that means real changes.

## Windows

With the [Python install manager](https://docs.python.org/3/using/windows.html):

```powershell
py list
py list --online
py install 3.14
py -V:3.14 script.py
py -m venv .venv
```

If PowerShell doesn't let you activate the environment:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

This changes only your own account, so you don't need to be an administrator. If your company sets it by policy, ask first. Or skip activation, and use `.venv\Scripts\python.exe`.

## Useful Packages

| Package | For |
|---|---|
| `requests` | Web APIs |
| `paramiko` | SSH |
| `boto3`, `azure-identity` | AWS and Azure |
| `pyVmomi` | vSphere |
| `netapp-ontap`, `py-pure-client` | NetApp ONTAP and Pure Storage |
| `PyYAML`, `Jinja2` | YAML files and templates |
| `cryptography` | Certificates and encryption |

## See also

- [Procedures](../procedures/index.md)
- [Script template](../scripts/index.md)
- [Common issues](../../troubleshooting/common-issues/index.md)
