---
tags:
  - architecture
  - python
description: "Python automation architecture: compare venv with pip, uv, Poetry and Pipenv, and choose a way to run many tasks at once."
---
# Python Automation — Architecture

<div class="kb-summary">
How a Python project is built, and which tool looks after its packages.

*Applies to: Python 3.11 to 3.15, checked on 2026-12-31*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>Virtual environments, asyncio and containers.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>Connect Python to other systems.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>Rules for code that others can look after.</span>
</a>

</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
p: "pyproject.toml\nwhat you want"
l: "Lock file\nexact versions"
v: ".venv\nwhat is installed"
s: "Your script"
p -> l: "lock"
l -> v: "sync"
v -> s: "runs it"
```

## Which tool for packages?

| Tool | File with exact versions | Good for |
|---|---|---|
| `venv` and `pip` | `requirements.txt`, from `pip freeze` | Small scripts. Python already has both |
| `uv` | `uv.lock` | New projects. It's fast, and installs Python too |
| `poetry` | `poetry.lock` | Projects that already use it, and packages for others |
| `pipenv` | `Pipfile.lock` | Projects that already use it |

Use **one** of them in a project, and put the file with the exact versions in Git.

## Many things at once

| Your work | Use |
|---|---|
| Waits for many APIs | `asyncio`, or threads if the package can't do async |
| Waits for SSH | Threads, or `asyncssh` |
| Calculates a lot | `multiprocessing` |
| Everything else | Nothing. Keep it simple |

Always set a limit, such as 10 at a time. Otherwise you can overload the other system.

Sources: [uv](https://docs.astral.sh/uv/concepts/projects/layout/), [Poetry](https://python-poetry.org/docs/basic-usage/), [Pipenv](https://pipenv.pypa.io/en/latest/), [concurrent tasks](https://docs.python.org/3/library/concurrency.html).
