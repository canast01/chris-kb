---
tags:
  - operations
  - python
description: "Add a newer Python next to the system one, move a project to it safely, update packages one at a time, and go back if it fails."
---
# Python — Install & Upgrade

<div class="kb-summary">
Add a newer Python, move your projects to it, and update packages safely.

*Applies to: Python 3.11 to 3.15*
</div>

```d2
direction: down
a: "Install the new Python\nnext to the old one"
b: "New environment"
q: "Tests pass?" {shape: diamond}
c: "Switch"
d: "Stay on the old one"
a -> b -> q
q -> c: "Yes"
q -> d: "No"
```

!!! note "What was checked"
    The facts come from the [Python](https://docs.python.org/3/), [pip](https://pip.pypa.io/en/stable/) and [requests](https://requests.readthedocs.io/en/latest/) documentation, read in December 2026. Nothing here was run on a production server.

## Before you begin

- **Access:** an administrator account to install Python, and the project's Git repository
- **Changes:** test on a test server first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value. The examples use the folder `/opt/automation/<project>` and the account `automation`

## Which Version?

| Version | Gets | Ends |
|---|---|---|
| 3.15 | All fixes | October 2031 |
| 3.14 | All fixes | October 2030 |
| 3.13 | Security fixes only | October 2029 |
| 3.12 | Security fixes only | October 2028 |
| 3.11 | Security fixes only | October 2027 |

From the [Python project](https://devguide.python.org/versions/), December 2026. For servers, the second newest is a good choice, because most packages already support it.

The Python that comes with your Linux gets its fixes from the maker of that Linux, also after these dates.

## Add a Newer Python

**RHEL and Rocky:** see what's there. Then install it next to the system's own:

```bash
dnf list 'python3.*'
dnf install python3.12
python3.12 --version
```

**Ubuntu:** each release has one version. If you need another, use `uv` below or a container.

**Any Linux or Mac, for your own account:**

```bash
uv python install 3.14
uv venv --python 3.14 .venv
```

See [how to install uv](https://docs.astral.sh/uv/getting-started/installation/). You then have to install Python fixes yourself, because `dnf` and `apt` don't know about this one.

**Windows:** `py install 3.14`.

!!! warning "Leave the system's Python alone"
    Don't remove it, and don't change where `/usr/bin/python3` points. You can lose `dnf` or `apt`, and with them the way to repair the server.

## Move a Project to a New Version

An environment belongs to one Python version. You don't upgrade it, you create a new one next to it.

1. Read [what's new](https://docs.python.org/3/whatsnew/) for **each** version in between. Look at "Removed".
2. On the old version, look for warnings:

    ```bash
    python -W error::DeprecationWarning -m pytest
    ```

3. On a test server, create the new environment. Make the list of packages again with the new version:

    ```bash
    python3.14 -m venv .venv-new
    .venv-new/bin/python -m pip install pip-tools pytest
    .venv-new/bin/pip-compile --generate-hashes requirements.in
    .venv-new/bin/python -m pip install --require-hashes -r requirements.txt
    .venv-new/bin/python -m pip check
    .venv-new/bin/python -m pytest
    ```

4. In production, stop the timer, and wait until a running job has ended:

    ```bash
    systemctl stop <job>.timer
    systemctl is-active <job>.service
    ```

5. Create `.venv-new` there too. Change the path in the service file, then:

    ```bash
    systemctl daemon-reload
    systemctl start <job>.service
    journalctl -u <job>.service -n 50 --no-pager
    systemctl start <job>.timer
    ```

6. Keep the old environment for a few weeks. **To go back,** change the path again.

Don't rename `.venv-new` to `.venv`. The programs inside contain the old path, and stop working.

## Update the Packages

1. See what's old, and what has a security problem:

    ```bash
    python -m pip list --outdated
    pip-audit -r requirements.txt
    ```

2. Update one package, or all of them:

    ```bash
    pip-compile --generate-hashes --upgrade-package <package> requirements.in
    pip-compile --generate-hashes --upgrade requirements.in
    ```

3. Look at the difference, and read the release notes if the first number changed:

    ```bash
    git diff requirements.txt
    ```

4. Run the tests, commit, and install it on the servers.

Small updates every month are easier than one large one each year.

## Old Python 2 Code

Python 2 has had no fixes since 2020. The converter `2to3` was removed in Python 3.13. For a small script, write it again and test it. That's often faster and safer than converting it.

## Verify

```bash
systemctl cat <job>.service | grep ExecStart
<path_from_ExecStart> -c "import sys; print(sys.version)"
```

- The service uses the new environment
- `pip check` finds no problems
- The next scheduled run worked, and its result is right
- `dnf` or `apt` still works

## See also

- [Environment setup](../../deploy/index.md)
- [Backup and restore](../backup-restore/index.md)
- [Health checks](../health-checks/index.md)
