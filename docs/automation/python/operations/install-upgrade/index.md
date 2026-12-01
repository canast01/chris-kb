---
tags:
  - operations
  - python
---
# Python — Install & Upgrade

```bash
# Install pyenv (Linux/macOS)
curl https://pyenv.run | bash

# Add to shell profile (~/.bashrc or ~/.zshrc)
export PYENV_ROOT="$HOME/.pyenv"
export PATH="$PYENV_ROOT/bin:$PATH"
eval "$(pyenv init -)"
eval "$(pyenv virtualenv-init -)"

# Reload shell
exec "$SHELL"

# List available Python versions
pyenv install --list | grep '3\.12'

# Install a specific version
pyenv install 3.12.3

# List installed versions
pyenv versions

# Set global default
pyenv global 3.12.3

# Set version for a specific project (writes .python-version)
cd /opt/automation/my-project
pyenv local 3.12.3

# Verify
python --version
which python   # Should point to ~/.pyenv/shims/python
```


```text title="Expected output"
Output depends on the pyenv release and the Python build; see https://github.com/pyenv/pyenv#readme
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to pyenv.run port 443: Connection timed out` | Verify network connectivity and retry, or manually clone pyenv from https://github.com/pyenv/pyenv.git to ~/.pyenv. |
    | `pyenv: command not found` | Ensure the shell profile edits were saved and run `exec "$SHELL"` to reload the shell with updated PATH. |
    | `ERROR: The Python ssl extension was not compiled. Missing the OpenSSL lib?` | Install required build dependencies with `sudo apt-get install libssl-dev libffi-dev python3-dev` (Ubuntu/Debian) or `brew install openssl` (macOS). |
```bash
# 1. Inventory all automation using Python on this host
find /opt /home -name "*.py" -not -path "*/.venv/*" -not -path "*/__pycache__/*" 2>/dev/null
find /etc/cron* /etc/systemd/system -name "*.service" -exec grep -l python {} \;

# 2. Document current Python version used by each automation
for venv in /opt/automation/*/venv /opt/automation/*/.venv; do
    echo "=== $venv ==="
    $venv/bin/python --version 2>/dev/null
done

# 3. Check for Python-version-specific packages
pip list | grep -i 'python2\|py2\|six'   # py2 compat libraries signal migration risk

# 4. Test against new Python version before upgrading production
pyenv install 3.12.3
pyenv local 3.12.3
python -m venv /tmp/test-venv-312
source /tmp/test-venv-312/bin/activate
pip install -r requirements.txt
pytest tests/
```

```text title="Expected output"
Output depends on the scripts and venvs on the host; see https://docs.python.org/3/library/venv.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `pyenv: command not found` | Install pyenv with `curl https://pyenv.run \| bash` and add it to your PATH as shown in the [pyenv README](https://github.com/pyenv/pyenv#readme). |
    | `ERROR: Could not open requirements file: [Errno 2] No such file or directory: 'requirements.txt'` | Ensure you are in the correct project directory containing requirements.txt before running pip install. |
    | `FAILED tests/integration/test_deploy.py::test_api_connection - ConnectionError: Failed to connect to localhost:8080` | Start required test services (database, API mock server) or mark integration tests as skipped with `@pytest.mark.skip` before running in isolated environments. |
```bash
# Step 1: Install new Python version (alongside existing)
pyenv install 3.12.3  # Does NOT replace existing

# Step 2: Test in a temporary venv
python3.12 -m venv /tmp/upgrade-test
source /tmp/upgrade-test/bin/activate
pip install -r requirements.txt
pytest tests/ -v
deactivate
rm -rf /tmp/upgrade-test

# Step 3: Update .python-version in project
cd /opt/automation/my-project
pyenv local 3.12.3

# Step 4: Recreate the project venv
rm -rf .venv
python -m venv .venv                     # Now uses 3.12.3
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip check                                # Verify no conflicts

# Step 5: Run tests
pytest tests/ -v

# Step 6: Update scheduled task to point to new venv (if absolute path used)
# Check service files
grep -r 'python\|\.venv' /etc/systemd/system/my-automation.service

# Step 7: Restart service
sudo systemctl restart my-automation.service
journalctl -u my-automation.service -f   # Watch logs
```

```text title="Expected output"
Output depends on the project (on success `pip check` prints `No broken requirements found.`); see https://pip.pypa.io/en/stable/cli/pip_check/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `pyenv: command not found` | Install pyenv (`brew install pyenv` on macOS, or `curl https://pyenv.run \| bash`) and add it to your PATH as shown in the [pyenv README](https://github.com/pyenv/pyenv#readme). |
    | `ERROR: Could not find a version that satisfies the requirement <package>==X.Y.Z` | Check requirements.txt for version pins incompatible with Python 3.12; update or remove version constraints and re-run pip install. |
    | `ModuleNotFoundError: No module named 'pytest'` | Add pytest to requirements.txt and re-run pip install -r requirements.txt in the activated venv. |
```bash
# pip-audit — checks PyPI advisory database
pip install pip-audit
pip-audit -r requirements.txt

# safety — alternative vulnerability checker (Safety CLI 3.x)
pip install safety
safety scan   # scans the project in the current directory; prompts for a Safety account login on first use
```

```text title="Expected output"
Output depends on the dependencies and the current advisory data; see https://github.com/pypa/pip-audit#readme and https://pypi.org/project/safety/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR: Could not find a version that satisfies the requirement pip-audit` | Ensure pip is up to date with `pip install --upgrade pip` and check your PyPI index connectivity. |
    | `ERROR: pip-audit: command not found` | Add the pip user bin directory to PATH with `export PATH="$HOME/.local/bin:$PATH"` or reinstall with `pip install --user pip-audit`. |
```bash
# Check outdated packages
pip list --outdated

# Upgrade a single package (test before committing)
pip install --upgrade requests
pytest tests/

# Upgrade all packages (risky — test thoroughly)
pip install --upgrade $(pip list --outdated --format=columns | awk 'NR>2 {print $1}')
pytest tests/

# Freeze new versions
pip freeze > requirements.txt

# Review the diff carefully before committing
git diff requirements.txt
```

```text title="Expected output"
Output depends on installed and latest package versions; see https://pip.pypa.io/en/stable/cli/pip_list/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR: Could not find a version that satisfies the requirement requests==2.32.3` | Check PyPI connectivity and verify the package version exists with `pip index versions requests`. |
    | `FAILED tests/ — AssertionError: expected 200 but got 404` | Revert the upgrade with `pip install -r requirements.txt.bak` and investigate breaking API changes in the upgraded package. |
    | `awk: command not found` | Install awk with your system package manager (`apt-get install gawk` on Ubuntu or `brew install gawk` on macOS) or use Python's built-in tools instead. |
```bash
# Show outdated dependencies
poetry show --outdated

# Update a specific package
poetry update requests

# Update all (within version constraints in pyproject.toml)
poetry update

# Show what would be updated without applying
poetry update --dry-run

# Bump constraint and update (for major version upgrades)
poetry add requests@^2.31
poetry update requests

# After upgrades, run tests and commit the lock file
pytest tests/
git add poetry.lock pyproject.toml
git commit -m "chore: upgrade dependencies May 2026"
```
```yaml
# .github/workflows/security.yml
name: Security Audit
on:
  schedule:
    - cron: '0 6 * * 1'  # Every Monday 06:00 UTC
  push:
    paths: ['requirements*.txt', 'poetry.lock', 'pyproject.toml']

jobs:
  audit:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: '3.12' }
      - run: pip install pip-audit
      - run: pip-audit -r requirements.txt --format json --output audit-results.json
      - uses: actions/upload-artifact@v4
        if: always()
        with:
          name: audit-results
          path: audit-results.json
```
```bash
# 2to3 — automated syntax conversion. Shipped with CPython only up to 3.12
# (deprecated in 3.11, removed in 3.13 — run it from a 3.11/3.12 interpreter)
2to3 --list-fixes                        # Show available fixers
2to3 -l -d legacy_script.py             # Diff without modifying
2to3 -w legacy_script.py                # Write converted file (.bak backup created)

# pylint's Python 3 porting checker (--py3k) was removed in pylint 2.11;
# use 2to3 above, then pyupgrade below

# pyupgrade — modernise Python 3 syntax further
pip install pyupgrade
pyupgrade --py311-plus script.py
```

```text title="Expected output"
Output depends on the source files; see https://docs.python.org/3.12/library/2to3.html and https://github.com/asottile/pyupgrade#readme
```
```python
# six provided Python 2/3 compatibility — remove after full migration to Python 3
import six

# Before (with six)
if six.PY2:
    string_types = (str, unicode)
else:
    string_types = (str,)

# After (Python 3 only)
string_types = (str,)
```
```bash
# WRONG — do not upgrade Python inside an existing venv
# The venv still links to old Python

# CORRECT procedure:
# 1. Deactivate current venv
deactivate

# 2. Remove old venv
rm -rf .venv

# 3. Create new venv with upgraded Python
python3.12 -m venv .venv      # or: pyenv local 3.12.3 && python -m venv .venv

# 4. Install dependencies from lock file
source .venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

# 5. Verify
pip check
python --version
pytest tests/

# 6. Update any absolute paths in service files
grep -r '/.venv/bin/python' /etc/systemd/system/
# Update to point to new .venv if path changed
sudo systemctl daemon-reload
sudo systemctl restart my-automation.service
```

```d2
direction: right

plan: "Plan" {shape: oval}
verify: "Verify" {shape: rectangle}
validate: "Validate" {shape: oval}

plan -> verify
verify -> validate
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Python — Deploy](../../deploy/)
