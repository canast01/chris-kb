---
tags:
  - architecture
  - python
description: "Python script standards: project layout, types, errors, logging, fixed versions, checks and tests."
---
# Python — Design Standards

<div class="kb-summary">
Rules for Python scripts that others can read, test and run safely.

*Applies to: Python 3.11 and later*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24

a: "Write the code"
b: "ruff: style and\ncommon mistakes"
c: "mypy: types"
d: "pytest: does it work?"
e: "Another person\nreads it"
a -> b -> c -> d -> e
```

The [job template](../../operations/scripts/index.md#job-template) already follows these rules. Start from it.

## Folders

```text
certcheck/
  pyproject.toml          settings, and the packages it needs
  requirements.txt        exact versions, for the server
  src/certcheck/          the code
  tests/                  the tests
  README.md               what it does, who owns it, how to run it
```

## Code

- Names: `lower_case` for functions and variables, `CapWords` for classes
- One function does one thing. Keep reading, deciding and changing apart: then you can test the deciding part alone
- Write types. They tell the reader what goes in and out
- Use `pathlib` for files, not text with slashes
- Don't start work when the file is only imported: use `if __name__ == "__main__":`

```python
from datetime import UTC, datetime


def days_left(end: datetime, now: datetime | None = None) -> int:
    """Return the number of full days until `end`. Negative if it is over."""
    now = now or datetime.now(UTC)
    return (end - now).days
```

`now` is a parameter, so a test can choose the day.

## Scripts That Change Something

- Offer `--dry-run`, or better: only show the changes unless someone adds `--apply`
- Set a limit, such as "never more than 10 objects"
- Make it safe to run twice

## Errors

- Catch only errors that you expect and can handle. `except Exception: pass` hides faults
- Always set a time limit for network calls: `requests.get(url, timeout=30)`. Without it, a script can wait forever
- Call `raise_for_status()`. Otherwise `requests` treats an error page as a good answer
- End with an exit code that isn't 0 if something failed

## Logs

Use `logging`, not `print`:

```python
import logging

log = logging.getLogger(__name__)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    log.info("checked %d servers", 12)


if __name__ == "__main__":
    main()
```

Never log passwords, tokens or whole answers from a login service.

## Packages

- One virtual environment for each project
- Exact versions in `requirements.txt`, so that the server gets what you tested
- Fewer packages mean fewer security updates. Look in the standard library first
- [Update the packages](../../operations/install-upgrade/index.md#update-the-packages) regularly

## Checks

In `pyproject.toml`:

```toml
[tool.ruff]
line-length = 100
target-version = "py311"

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP", "S"]

[tool.ruff.lint.per-file-ignores]
"tests/*" = ["S101"]

[tool.pytest.ini_options]
testpaths = ["tests"]
```

| Letters | What `ruff` looks for |
|---|---|
| `E`, `F` | Style, unused and unknown names |
| `I` | Order of the imports |
| `B` | Common mistakes |
| `UP` | Old ways of writing things |
| `S` | Unsafe code. `S101` is off for tests, because tests need `assert` |

```bash
python -m pip install ruff mypy pytest
ruff check .
ruff format --check .
mypy src
pytest
```

Run the same commands in your pipeline. See [Test every change](../../deploy/index.md#test-every-change).

## Tests

```python
from datetime import UTC, datetime

from certcheck.dates import days_left


def test_days_left() -> None:
    now = datetime(2027, 1, 1, tzinfo=UTC)
    assert days_left(datetime(2027, 1, 31, tzinfo=UTC), now) == 30


def test_already_over() -> None:
    now = datetime(2027, 1, 10, tzinfo=UTC)
    assert days_left(datetime(2027, 1, 1, tzinfo=UTC), now) < 0
```

Test the edges first: an empty list, a wrong value, a server that doesn't answer. Tests must never touch real systems.

## See also

- [Job template](../../operations/scripts/index.md#job-template)
- [Hardening](../../security/hardening/index.md)
- [Procedures](../../operations/procedures/index.md)
