---
tags:
  - python
  - security
description: "Give Python scripts passwords and tokens safely: systemd credentials, Vault, AWS roles, OAuth 2.0 and SSH keys, and what to do after a leak."
---
# Python Automation — Authentication

<div class="kb-summary">
Give your scripts passwords and tokens without writing them in the code.

*Applies to: Python 3.11 to 3.15*
</div>

```d2
direction: down
q: "Where does the script run?" {shape: diamond}
a: "In a cloud:\nuse a role, no password"
b: "On a server:\nsecrets manager\nor systemd"
c: "On your computer:\n.env file"
q -> a
q -> b
q -> c
```

!!! note "What was checked"
    The facts come from the [Python](https://docs.python.org/3/), [pip](https://pip.pypa.io/en/stable/) and [requests](https://requests.readthedocs.io/en/latest/) documentation, read in December 2026. Nothing here was run on a production server.

## Before you begin

- **Access:** an administrator of the server and of the target system
- **Changes:** a new password or token stops every script that still uses the old one. Find them all first
- **Names:** replace anything in `<angle_brackets>` with your own value. The examples use the folder `/opt/automation/<project>` and the account `automation`

## Choose the Best Way

From best to worst:

1. **No secret at all.** In AWS, Azure and Google Cloud, give the server or container a role. The cloud library finds it by itself.
2. **A short-lived token** from a secrets manager or OAuth.
3. **A secret that systemd gives to one job.**
4. **A `.env` file,** only on your own computer.

Never put a secret in the code, in Git, or on the command line. Other users of the server can see command lines with `ps`.

Environment variables are better, but not perfect: every program that the script starts gets them too.

## With systemd

This needs systemd 247 or newer, so not RHEL 8.

1. Store the secret so that only root can read it:

    ```bash
    install -d -m 700 /etc/automation
    install -m 600 /dev/null /etc/automation/api_token
    ```

    Then write it into the file with an editor.

2. Add it to the `[Service]` part of the job:

    ```ini
    LoadCredential=api_token:/etc/automation/api_token
    ```

3. Read it in the script:

    ```python
    import os
    from pathlib import Path


    def secret(name: str) -> str:
        return (Path(os.environ["CREDENTIALS_DIRECTORY"]) / name).read_text().strip()
    ```

Only this service can read it, and only while it runs.

## With HashiCorp Vault

```python
import os

import hvac

client = hvac.Client(url=os.environ["VAULT_ADDR"])
client.auth.approle.login(role_id=os.environ["ROLE_ID"], secret_id=secret("vault_secret_id"))
answer = client.secrets.kv.v2.read_secret_version(
    path="automation/<project>", mount_point="secret", raise_on_deleted_version=True
)
token = answer["data"]["data"]["api_token"]
```

`secret()` is the function from above. Give this role only the right to read this one path.

## With AWS

```python
import boto3

client = boto3.client("secretsmanager")
token = client.get_secret_value(SecretId="<name>")["SecretString"]
```

There's no password in this code. On AWS, the role of the server or container is used.

## OAuth 2.0 for Programs

Many web APIs give you a token for a short time:

```python
import requests


def get_token(url: str, client_id: str, client_secret: str, scope: str) -> str:
    answer = requests.post(
        url,
        data={"grant_type": "client_credentials", "scope": scope},
        auth=(client_id, client_secret),
        timeout=(5, 30),
    )
    answer.raise_for_status()
    return answer.json()["access_token"]
```

- Some servers want the ID and the secret in `data` instead of `auth`. Read the API's guide
- The token ends after a while, often one hour. In a long job, get a new one when you see error 401
- Ask for the smallest scope that works

## SSH with Paramiko

```python
import paramiko

client = paramiko.SSHClient()
client.load_system_host_keys()
client.connect("server1.example.com", username="automation",
               key_filename="/etc/automation/id_ed25519", timeout=10)
_, stdout, stderr = client.exec_command("uptime", timeout=30)
print(stdout.read().decode(), stdout.channel.recv_exit_status())
client.close()
```

Many examples add `AutoAddPolicy`. **Don't.** It trusts any new server, so an attacker in between can read everything. Add the server's key to `known_hosts` first, after you compared it.

## After a Leak

If a secret was in Git, in a log or in a ticket, treat it as stolen. Deleting the line doesn't help, because the history still has it.

1. Make a new secret, and give it to the job.
2. Check that the job works.
3. Turn off the old secret. If someone is already using it, do this **first**.
4. Look in the target's log for logins that aren't yours, since the day it leaked.

## Verify

```bash
git grep -nIiE "(password|secret|token|api_key) *[:=] *['\"]" -- '*.py' '*.yaml' '*.toml'
ps -eo args | grep -i "[p]assword"
```

- The first command finds no real secrets. For the whole history, use a tool such as [gitleaks](https://github.com/gitleaks/gitleaks)
- The second shows nothing
- The old secret no longer works. Test it

## See also

- [Access control](../access-control/index.md)
- [Encryption](../encryption/index.md)
- [Common issues](../../troubleshooting/common-issues/index.md)
