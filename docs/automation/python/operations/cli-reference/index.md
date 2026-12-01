---
tags:
  - operations
  - python
description: "CLI Reference reference covering Python Script Execution Pipeline, Package Management (pip), Common Infrastructure Packages, Environment Variables..."
---
# Python Automation — CLI Reference

<div class="kb-summary">
CLI Reference reference covering Python Script Execution Pipeline, Package Management (pip), Common Infrastructure Packages, Environment Variables, Running Scripts and 3 more sections.

*Applies to: Python 3.x*
</div>

## Before you begin

- **Access:** a supported Python release (3.11+ as of 2026-11-26) installed on the control host; `pip` or `pipx` available
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** virtual environment activated (`source venv/bin/activate`) before running scripts

---

## Python Script Execution Pipeline

```d2
direction: right

readEnv: "Read Environment\n(os.environ / .env" {shape: rectangle}
parseArgs: "Parse CLI Args\n(argparse" {shape: rectangle}
loadConfig: "Load Config\n(YAML / JSON / INI" {shape: rectangle}
runScript: "Run Script Logic\n(main function" {shape: rectangle}
exportOutput: "Export Output\n(CSV / JSON / Excel" {shape: rectangle}
sendReport: "Send Report\n(email / webhook" {shape: rectangle}
logResult: "Log Result\n(file / syslog" {shape: rectangle}

readEnv -> parseArgs
parseArgs -> loadConfig
loadConfig -> runScript
runScript -> exportOutput
exportOutput -> sendReport
runScript -> logResult
```

---

## Common Infrastructure Packages

| Package | Install | Purpose |
|---|---|---|
| `requests` | `pip install requests` | HTTP client for REST APIs |
| `paramiko` | `pip install paramiko` | SSH client for automation |
| `boto3` | `pip install boto3` | AWS SDK (S3, EC2, etc.) |
| `pyVmomi` | `pip install pyVmomi` | VMware vSphere API (Python) |
| `netapp-ontap` | `pip install netapp-ontap` | NetApp ONTAP REST API SDK |
| `py-pure-client` | `pip install py-pure-client` | Pure Storage FlashArray/FlashBlade/Pure1 SDK |
| `ansible` | `pip install ansible` | Ansible automation engine |
| `ansible-core` | `pip install ansible-core` | Ansible core only (lighter) |
| `python-dotenv` | `pip install python-dotenv` | Load `.env` files into environment |
| `pyyaml` | `pip install pyyaml` | YAML parsing |
| `jinja2` | `pip install jinja2` | Templating engine |
| `cryptography` | `pip install cryptography` | TLS, keys, certificates |
| `urllib3` | `pip install urllib3` | HTTP library (used by requests) |

```bash
# Install a typical infra automation environment
pip install requests paramiko boto3 pyVmomi netapp-ontap py-pure-client \
  python-dotenv pyyaml ansible-core
```


```text title="Expected output"
Output depends on package versions and platform wheels; see https://pip.pypa.io/en/stable/cli/pip_install/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR: Could not find a version that satisfies the requirement netapp-ontap` | Verify the package name is correct (it may be `netapp-lib` or require a private PyPI index) and check your pip index configuration. |
    | `error: Microsoft Visual C++ 14.0 or greater is required` | Install the Microsoft C++ Build Tools or use a pre-built wheel; on Linux/macOS this typically indicates a missing development headers package like `python3-dev`. |
    | `ERROR: pip's dependency resolver does not currently take into account all the packages that are installed` | This is a warning about conflicting transitive dependencies; verify the installation succeeded and test imports to confirm functionality. |
---

## Environment Variables

```bash
# Pass environment variables to a Python script
API_KEY=mykey python3 script.py
```

```text title="Expected output"
Output depends on script.py; see https://docs.python.org/3/library/os.html#os.environ
```

```python
# Read in Python
import os
api_key = os.environ["API_KEY"]                     # raises if missing
api_key = os.environ.get("API_KEY", "default")      # safe with fallback

# Using .env file (python-dotenv)
# .env file:
#   API_KEY=mykey
#   API_URL=https://api.example.com

from dotenv import load_dotenv
load_dotenv()
api_key = os.environ.get("API_KEY")
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `KeyError: 'API_KEY'` | Use `os.environ.get("API_KEY", "default")` instead of `os.environ["API_KEY"]` to provide a fallback value. |
    | Variables read as `None` although a `.env` file exists | `load_dotenv()` does not raise when it finds no file — it searches upward from the calling script's directory (not the shell's working directory) and silently loads nothing. Pass the path explicitly, `load_dotenv("/path/to/.env")`, or use `load_dotenv(verbose=True)` to log a missing file ([python-dotenv](https://github.com/theskumar/python-dotenv)). |
---

## Running Scripts

```bash
# Standard run
python3 script.py

# Pass arguments
python3 script.py --host 10.0.0.1 --port 443 --verbose

# Run as a module (script lives in a package)
python3 -m mypackage.script

# Pipe JSON into a script
curl -s https://api.example.com/data | python3 parse.py

# One-liner to pretty-print JSON from a file
python3 -m json.tool data.json

# One-liner to pretty-print JSON from curl
curl -s https://api.example.com/status | python3 -m json.tool
```


```text title="Expected output"
Output depends on your scripts and data (`python3 -m json.tool` indents with 4 spaces by default); see https://docs.python.org/3/library/json.html#module-json.tool
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `python3: No such file or directory` | Use `python` instead if Python 3 is the default, or verify Python 3 is installed with `which python3`. |
    | `ModuleNotFoundError: No module named 'mypackage'` | Ensure the package is in PYTHONPATH or install it with `pip install -e .` from the package directory. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1` | Verify the API endpoint is returning valid JSON and check the curl response with `curl -s https://api.example.com/status | head -c 200`. |
---

## Debugging

```bash
# Run with pdb (Python debugger) — breaks at first line
python3 -m pdb script.py

# Embed a breakpoint in code (Python 3.7+): add this line to the script itself
#   breakpoint()     # drops into pdb at this line

# Post-mortem: inspect state after an unhandled exception
python3 -c "
import pdb, traceback
try:
    exec(open('script.py').read())
except Exception:
    traceback.print_exc()
    pdb.post_mortem()
"

# Verbose import errors (find why a module is missing)
python3 -v script.py 2>&1 | grep -i "error\|fail\|not found"

# Check if a module is importable
python3 -c "import netapp_ontap; print('OK')"

# Find where a module is installed
python3 -c "import netapp_ontap; print(netapp_ontap.__file__)"
```


```text title="Expected output"
Output depends on the script being debugged; see https://docs.python.org/3/library/pdb.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ModuleNotFoundError: No module named 'netapp_ontap'` | Install the missing module with `pip3 install netapp-ontap` or verify the correct package name. |
    | `(Pdb) command not found` | Ensure you are inside the pdb interactive session; type `help` to see available commands or `c` to continue execution. |
    | `SyntaxError: invalid syntax` | Check that `breakpoint()` is only used in Python 3.7+; for earlier versions, use `import pdb; pdb.set_trace()` instead. |
### Logging vs print

```python
# Prefer logging over print() for production scripts
import logging
import os

# Enable debug level via environment. Call basicConfig() once: a second call
# does nothing once the root logger has handlers (unless force=True).
level = logging.DEBUG if os.environ.get("DEBUG") else logging.INFO
logging.basicConfig(level=level,
                    format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

logger.info("Connecting to %s", host)
logger.warning("Capacity above 90%%")
logger.error("Connection failed: %s", err)
```

---

## Windows-Specific

On Windows, the Python Launcher (`py`) is the preferred way to invoke Python when multiple versions are installed.

```powershell
# Check installed versions
py -0

# Run with a specific version
py -3 script.py
py -3.11 script.py

# Invoke pip via the launcher (avoids PATH conflicts)
py -3 -m pip install requests
py -3 -m pip list

# Create venv
py -3 -m venv venv

# Activate venv (PowerShell)
.\venv\Scripts\Activate.ps1

# If script execution is blocked, allow PS scripts (run as admin once)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Activate venv (cmd.exe)
venv\Scripts\activate.bat
```

### Common Windows Issues

```powershell
# python not found — use py instead
py script.py

# pip not found — use module syntax
py -m pip install requests

# SSL errors on corporate proxy
py -m pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org requests

# Behind proxy
$env:HTTPS_PROXY = "http://proxy.example.com:8080"
py -m pip install requests

# Line endings causing issues (scripts from Linux)
# In Git, set: git config --global core.autocrlf input
```

---

## requirements.txt Best Practices

```bash
# Pin exact versions for reproducible deployments
pip freeze > requirements.txt

# Or maintain a hand-crafted file with minimum versions:
# requirements.txt
# requests>=2.32.0
# netapp-ontap>=9.13.1.0
# boto3>=1.34.0
# paramiko>=3.4.0
# pyyaml>=6.0.1

# Separate dev dependencies
pip freeze > requirements-dev.txt   # full dev environment
# Keep requirements.txt lean for production

# Install and test in a clean venv
python3 -m venv venv-test
source venv-test/bin/activate
pip install -r requirements.txt
python3 -c "import requests, boto3, paramiko; print('All imports OK')"
deactivate
rm -rf venv-test
```


```text title="Expected output"
`pip freeze > file` and `python3 -m venv` print nothing; pip install output depends on package versions; see https://pip.pypa.io/en/stable/cli/pip_install/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR: Could not find a version that satisfies the requirement netapp-ontap==<version>` | Verify the package name and version exist on PyPI, or use a version available in your organization's private repository. |
    | `ModuleNotFoundError: No module named 'requests'` | Ensure pip install completed successfully and the virtual environment is activated before running the import test. |
---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Python — Procedures](../procedures/)
- [Python — Scripts](../scripts/)
- [Python — Health Checks](../health-checks/)
