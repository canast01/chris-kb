---
tags:
  - python
  - troubleshooting
search:
  boost: 1.5
description: "Fix common Python automation errors: missing modules, scripts that fail only on a schedule, certificates, timeouts, bad API answers and pip."
---
# Python Automation — Common Issues

<div class="kb-summary">
Find out why your script fails, and fix the cause.

*Applies to: Python 3.11 to 3.15*
</div>

```d2
direction: down
q: "What do you see?" {shape: diamond}
a: "ModuleNotFoundError"
b: "Works by hand,\nfails on a schedule"
c: "Certificate error"
d: "Timeout or\nbad answer"
q -> a
q -> b
q -> c
q -> d
```

!!! note "What was checked"
    The facts come from the [Python](https://docs.python.org/3/), [pip](https://pip.pypa.io/en/stable/) and [requests](https://requests.readthedocs.io/en/latest/) documentation, read in December 2026. Nothing here was run on a production server.

## Before you begin

- **Access:** the account that runs the script, and its log
- **Changes:** most steps only read. Get approval, and agree on a time, before you change anything
- **Names:** replace anything in `<angle_brackets>` with your own value. The examples use the folder `/opt/automation/<project>` and the account `automation`

## Read the Error

Python prints a list of calls. **Start at the bottom.** The last line says what went wrong. Then go up, to the last line that's in **your** code.

```bash
journalctl -u <job>.service -n 100 --no-pager
git -C /opt/automation/<project> log -3 --format='%h %ad %s'
```

Did it work yesterday? Then look for what changed: the code, a package, a password, a certificate, or the target system.

Before you run it again: is it safe to run twice?

## `ModuleNotFoundError`

The package isn't in **this** Python's environment.

1. Which Python runs?

    ```bash
    systemctl cat <job>.service | grep ExecStart
    ```

2. Is the package there? Use the Python from step 1:

    ```bash
    /opt/automation/<project>/.venv/bin/python -m pip show <package>
    ```

3. If it isn't in `requirements.in`, add it there, and install the list again.

Also check:

- **Your own file has the same name** as a package, such as `requests.py`. Rename it
- **The package has another name:** `import yaml` comes from `PyYAML`
- **The environment was moved** or Python was upgraded. Create it again

## It Works by Hand, but Not on a Schedule

The job has another account, folder and settings. Compare them:

| Different | Fix |
|---|---|
| The Python version | Write the full path to `.venv/bin/python` |
| The folder | Set `WorkingDirectory`, or use `Path(__file__).parent` in the code |
| Environment variables | Set them for the service. Your `.bashrc` isn't read |
| The rights | Give the account what it needs. **Don't** switch to root |
| The proxy | Set `HTTPS_PROXY` for the service |

Test it the same way as the schedule does:

```bash
systemctl start <job>.service; systemctl status <job>.service --no-pager
```

## `CERTIFICATE_VERIFY_FAILED`

| The message says | Do this |
|---|---|
| `unable to get local issuer certificate` | [Add your company's CA](../../security/encryption/index.md#check-certificates). Or the server doesn't send the middle certificate: fix the server |
| `self-signed certificate` | Put a certificate from your CA on the server |
| `certificate has expired` | Renew it. Check the clock of both computers too |
| `Hostname mismatch` | Use the name that's in the certificate, and not the IP address |

Don't use `verify=False`. It hides the error, and lets others read your passwords.

## The Script Hangs or Times Out

`requests` has no time limit unless you set one. So a script can hang forever:

```python
answer = requests.get(url, timeout=(5, 30))
```

The first number is for the connection. The second is the longest wait **between** two pieces of the answer.

| Error | Means | Check |
|---|---|---|
| `ConnectTimeout` | Nobody answers | Firewall, address, or the server is off |
| `Connection refused` | The server is there, but the service isn't | Is the service running? Is the port right? |
| `ReadTimeout` | Connected, but too slow | The target's load. Ask for less data at once |
| `Name or service not known` | DNS | The name, and `getent hosts <name>` |
| `ProxyError` | The proxy | `HTTPS_PROXY` and `NO_PROXY` |

What does a script that hangs do right now? This doesn't stop it, but may need root:

```bash
py-spy dump --pid <process_id>
```

`py-spy` is an extra package.

## The API Gives a Strange Answer

Look at it before you read the JSON:

```python
answer = requests.get(url, timeout=(5, 30))
print(answer.status_code, answer.headers.get("Content-Type"))
print(answer.text[:300])
answer.raise_for_status()
data = answer.json()
```

Don't leave this in the code: the answer can hold private data.

| Code | Means | Do this |
|---|---|---|
| 401 | Not logged in | The token ended or is wrong |
| 403 | Logged in, but not allowed | Check the account's rights |
| 404 | Not there | Address, API version or ID. Some APIs also say this when you have no rights |
| 429 | Too many calls | Wait as long as `Retry-After` says |
| 500 to 504 | The server has a problem | Look at the server. Try again later |

- **`JSONDecodeError`:** you often got a web page, such as a login or proxy page
- **`KeyError`:** the answer looks different from what you expect. Did the API change? Don't just use `.get()`: that can hide the problem
- **Only some of the data:** the API sends pages. Read all of them

## pip Doesn't Work

| Message | Do this |
|---|---|
| `externally-managed-environment` | The system's Python is protected, and that's good. [Create a virtual environment](../../deploy/index.md#create-a-virtual-environment) |
| `Could not find a version that satisfies the requirement` | Wrong name, no internet, or the package doesn't support your Python version |
| `THESE PACKAGES DO NOT MATCH THE HASHES` | **Stop.** The file is different from the one in your list. Find out why before you go on |
| `Failed building wheel` | There's no ready package for your system. Try a newer pip, or another Python version |
| A certificate error | Give pip your company's CA: `python -m pip config set global.cert <file>` |

## `PermissionError`

See which account it is, and which folder stops it:

```bash
systemctl show <job>.service -p User
namei -l <file>
```

If the rights look right, the service may be limited by `ProtectSystem`, or by SELinux: `ausearch -m avc -ts recent`.

## Verify

- The job ran on its own schedule, and not only by hand
- Its result is right, and not only its exit code
- The fix is in Git, with a test if possible

## See also

- [Known issues](../known-issues.md)
- [Health checks](../../operations/health-checks/index.md)
- [CLI reference](../../operations/cli-reference/index.md#find-a-mistake)
