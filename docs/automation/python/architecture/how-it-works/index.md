---
tags:
  - architecture
  - python
description: "How Python runs a script, why each project needs its own environment, and when doing several things at once helps."
---
# Python Automation — How It Works

<div class="kb-summary">
How Python runs a script, why each project needs its own environment, and when doing several things at once helps.

*Applies to: Python 3.11 to 3.15*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
s: "Your script"
v: "Python from the\nproject environment"
p: "Packages of this\nproject only"
o: "Servers, APIs, files"
s -> v
v -> p
v -> o
```

Python reads the script from top to bottom and runs it. Many mistakes only show up **when that line runs**, not before. So test the rare paths too, such as "server doesn't answer".

## One Environment per Project

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python my_script.py
```

- Each project gets its own packages, so two projects can't break each other.
- In **cron or systemd**, use the full path: `/opt/myproject/.venv/bin/python`. Otherwise the system's Python runs, without your packages.
- Don't move the folder `.venv` or copy it to another computer. Create it again.

!!! warning "error: externally-managed-environment"
    Many Linux systems block `pip` outside of an environment, because the system itself needs its Python. **Don't force it with `--break-system-packages`.** Create an environment.

Source: [virtual environments](https://docs.python.org/3/library/venv.html), [the error](https://packaging.python.org/en/latest/specifications/externally-managed-environments/).

## Which Version?

| Version | Security fixes until |
|---|---|
| 3.15 | October 2031 |
| 3.14 | October 2030 |
| 3.13 | October 2029 |
| 3.12 | October 2028 |
| 3.11 | **October 2027** |
| 3.10 and older | Ended |

The Python of your Linux system can be older. There, the maker of the system provides the fixes. Source: [versions](https://devguide.python.org/versions/).

## Several Things at Once

First ask: does the script **wait** or does it **calculate**?

| It mostly… | Use |
|---|---|
| Waits for a few dozen servers or APIs | Threads |
| Waits for hundreds or thousands | `asyncio` |
| Calculates | Several processes (`ProcessPoolExecutor`) |
| Is fast enough | Nothing. Simple scripts break less often |

In normal Python, only one thread calculates at a time. While one waits, others can work. That's why threads help with waiting, but not with calculating. Since 3.14, a build without this limit is supported, but it isn't the standard one.

This checks port 443 on many servers, ten at a time, without extra packages:

```python
import socket
from concurrent.futures import ThreadPoolExecutor

def check(host):
    try:
        with socket.create_connection((host, 443), timeout=5):
            return host, "open"
    except OSError as error:
        return host, f"no answer: {error}"

hosts = ["server1.example.com", "server2.example.com"]
with ThreadPoolExecutor(max_workers=10) as pool:
    for host, result in pool.map(check, hosts):
        print(host, result)
```

**Always set a timeout.** Without one, a script can hang forever. And keep the number low: a hundred logins at once can look like an attack, or overload a small management server.

Source: [free threading](https://docs.python.org/3/howto/free-threading-python.html).

## Folders of a Project

```text
my-project/
  pyproject.toml       name, version, packages
  requirements.txt     exact versions
  README.md
  src/my_project/
    __main__.py        the start
    config.py          settings
    api.py             calls to other systems
  tests/
    test_api.py
```

Passwords don't belong in any of these files. See [Authentication](../../security/authentication/index.md).

## In a Container

```dockerfile
FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ .
RUN useradd --system automation
USER automation
CMD ["python", "-m", "my_project"]
```

The container is already separate, so it needs no `.venv`. `USER` makes sure that the script doesn't run as root. Build it again regularly, because that's how you get security fixes.

## See also

- [Python — Design Standards](../design-standards/index.md)
- [Python — Integrations](../integrations/index.md)
- [Python — Deploy](../../deploy/index.md)
