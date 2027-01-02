---
tags:
  - python
  - troubleshooting
description: "A Python script fails? Read the traceback, check which Python runs, find the line with the debugger, and see why it is slow or stuck."
---
# Python — Diagnostics

<div class="kb-summary">
A script fails? Four steps, from the error to the line that causes it.

*Applies to: Python 3.10 and later*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Read the\ntraceback"
b: "2. Which Python\nruns?"
c: "3. Find the line"
d: "4. Slow or stuck?"
a -> b -> c -> d
```
## Before you begin

- **Access:** the **same user** and the same computer as the script that fails
- **Ask:** did it ever work? What was changed? A package, a certificate, a password?
- **Does the script change things?** Then don't just run it again. Use a test system

## 1. Read the Traceback

```text
Traceback (most recent call last):
  File "/opt/app/sync.py", line 87, in main      <- your code
    data = load(url)
  File ".../site-packages/x/api.py", line 12     <- a package
KeyError: 'name'                                 <- what went wrong
```

1. Read the **last line** first: what went wrong.
2. Go up to the **last line that is your own file**. Start there.
3. Is there *During handling of the above exception*? Then the **first** error, at the top, is often the real one.

## 2. Which Python Runs?

It works for you, but not in cron or as a service? Compare these in both places:

```bash
python3 -c "import sys; print(sys.executable, sys.version); print(*sys.path, sep='\n')"
python3 -m pip check
python3 -m pip show <package>
```

- **`ModuleNotFoundError`:** usually another Python runs. In cron and services, write the full path: `/opt/app/venv/bin/python`
- **Your file has the name of a package,** such as `requests.py`? Python then takes your file. Give it another name

## 3. Find the Line

```python
breakpoint()      # Put this before the line. The script stops there
```

| Key | Does |
|---|---|
| `p name` | shows a value |
| `n` / `s` | next line / go into the function |
| `w` | where am I? |
| `c` / `q` | go on / stop |

Without changing the script: `python3 -m pdb script.py`. After an error, it stays at the line that failed.

!!! warning "Debug logging can show secrets"
    `http.client.HTTPConnection.debuglevel = 1` and the debug log of boto3 write **keys and passwords** too. Use them only for a short test, and never in a log that others read.

## 4. Slow or Stuck?

```bash
# What does it do right now? It doesn't stop the script
sudo py-spy dump --pid <pid>
# Which part takes the time?
python3 -m cProfile -s cumulative script.py | head -40
```

- **Stuck at a web request:** `requests` waits **for ever** if you don't give it a `timeout`
- **Needs more and more memory:** [tracemalloc](https://docs.python.org/3/library/tracemalloc.html) is part of Python, and shows where

`py-spy` is an extra package: `pip install py-spy`.

## Verify resolution

- The script runs to the end, **started the same way as normally**
- The result is right, not only without an error
- No `breakpoint()` and no debug logging is left

Sources: [pdb](https://docs.python.org/3/library/pdb.html), [requests](https://requests.readthedocs.io/en/latest/user/quickstart/#timeouts).

## See also

- [Python — Common Issues](../common-issues/index.md)
- [Python — Escalation](../escalation/index.md)
