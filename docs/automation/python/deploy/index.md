---
tags:
  - deployment
  - python
search:
  boost: 1.5
description: "Set up Python for automation: install it, create a virtual environment, pin the packages, keep secrets out of the code, and test every change."
---
# Python Automation — Environment Setup

<div class="kb-summary">
Set up a clean place for your Python scripts, on your computer and on a server.

*Applies to: Python 3.11 to 3.15*
</div>

```d2
direction: right
a: "Install Python"
b: "Create a\nvirtual environment"
c: "Install pinned\npackages"
d: "Add secrets"
e: "Test"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from the [Python](https://docs.python.org/3/), [pip](https://pip.pypa.io/en/stable/) and [requests](https://requests.readthedocs.io/en/latest/) documentation, read in December 2026. Nothing here was run on a production server.

## Before you begin

- **Access:** an administrator account to install Python. The rest works with your own account
- **Changes:** test on a test server first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value. The examples use the folder `/opt/automation/<project>` and the account `automation`

## Install Python

Use a version that still gets fixes. In December 2026, these are 3.11 to 3.15. See the [list of versions](https://devguide.python.org/versions/).

=== "RHEL and Rocky"

    ```bash
    dnf install python3
    ```

=== "Ubuntu and Debian"

    ```bash
    apt install python3 python3-venv
    ```

=== "macOS"

    ```bash
    brew install python
    ```

=== "Windows"

    Get the Python install manager from [python.org](https://www.python.org/downloads/) or the Microsoft Store. Then:

    ```powershell
    py install 3.14
    py list
    ```

Your Linux version may come with an older Python, such as 3.9 on RHEL 9. Red Hat keeps fixing that one, but new packages may not support it. See [Install and upgrade](../operations/install-upgrade/index.md) to add a newer one.

!!! warning "Leave the system's Python alone"
    Linux tools such as `dnf` need it. Don't replace it, don't change where `/usr/bin/python3` points, and don't use `sudo pip install`.

## Create a Virtual Environment

This is a folder with its own packages. Make one for each project, so that projects can't break each other:

```bash
cd <project>
python3 -m venv .venv
source .venv/bin/activate
```

On Windows, use `py -m venv .venv` and `.venv\Scripts\Activate.ps1`.

You can't move or copy this folder. If you need it somewhere else, create it again there.

## Install the Packages

1. Write the packages that you use in `requirements.in`:

    ```text
    requests
    paramiko
    ```

2. Turn that into a full list with exact versions and checksums:

    ```bash
    python -m pip install pip-tools
    pip-compile --generate-hashes requirements.in
    ```

3. Install from the list:

    ```bash
    python -m pip install --require-hashes -r requirements.txt
    ```

Now every server gets the same versions, and pip refuses a file that was changed. Run `pip-compile` with the same Python version and system that the server has.

[uv](https://docs.astral.sh/uv/) does the same with one tool, and is much faster. Choose one way for the whole team.

## Keep Secrets Out of the Code

For your own computer, a `.env` file is fine. Tell Git to ignore it **before** you create it:

```bash
printf '%s\n' '.venv/' '.env' >> .gitignore
```

```bash
install -m 600 /dev/null .env
```

Then add your values, such as `API_TOKEN=...`, with an editor.

On a server, use a secrets manager or systemd. See [Authentication](../security/authentication/index.md).

## Put It in Git

Commit the code, `requirements.in`, `requirements.txt` and `.gitignore`. Never commit `.venv` or `.env`.

## Test Every Change

This runs on GitHub for each change. Save it as `.github/workflows/python.yml`:

```yaml
name: Python
on: [push, pull_request]
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: "3.14"
      - run: python -m pip install --require-hashes -r requirements.txt
      - run: python -m pip install pytest ruff
      - run: ruff check .
      - run: python -m pytest
```

Then require this check in the repository's branch rules. Without that, people can still merge a change that failed.

## Set Up VS Code

1. Install the **Python** and **Ruff** extensions.
2. Press `Ctrl+Shift+P`, or `Cmd+Shift+P` on a Mac, and choose **Python: Select Interpreter**.
3. Choose the one in `.venv`.

## Verify

```bash
python -c "import sys; print(sys.version); print(sys.prefix)"
python -m pip check
python -c "import requests; print(requests.__version__)"
git status --short
```

- The version is the one you want, and `sys.prefix` ends in `.venv`
- `pip check` says `No broken requirements found.`
- Git doesn't show `.env` or `.venv`

## See also

- [Procedures](../operations/procedures/index.md): put it on a server and run it on a schedule
- [Script template](../operations/scripts/index.md)
- [Common issues](../troubleshooting/common-issues/index.md)
