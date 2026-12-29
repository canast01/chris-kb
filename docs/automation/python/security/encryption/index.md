---
tags:
  - python
  - security
description: "Use encryption correctly in Python: check certificates with your company CA, encrypt files with Fernet, and store passwords and keys safely."
---
# Python Automation — Encryption

<div class="kb-summary">
Protect data on the network and on disk, without inventing your own encryption.

*Applies to: Python 3.11 to 3.15*
</div>

```d2
direction: down
q: "What do you protect?" {shape: diamond}
a: "Data on the network:\nTLS with checks on"
b: "A file:\nFernet"
c: "A user's password:\nhash it"
q -> a
q -> b
q -> c
```

!!! note "What was checked"
    The facts come from the [Python](https://docs.python.org/3/), [pip](https://pip.pypa.io/en/stable/) and [requests](https://requests.readthedocs.io/en/latest/) documentation, read in December 2026. Nothing here was run on a production server.

## Before you begin

- **Access:** an account that can change the script. Adding a CA to the system needs an administrator
- **Changes:** if you lose the key, you lose the data. Store the key before you encrypt anything
- **Names:** replace anything in `<angle_brackets>` with your own value. The examples use the folder `/opt/automation/<project>` and the account `automation`

## Check Certificates

By default, `requests` checks the server's certificate. Leave it that way. With `verify=False`, anyone in between can read your password.

`requests` brings its **own** list of trusted CAs. So your company's CA fails even when the browser and `curl` accept it.

**For one script:** point it to your company's CA:

```python
import requests

session = requests.Session()
session.verify = "/etc/automation/company-ca.pem"
answer = session.get("https://vcenter.example.com/", timeout=(5, 30))
```

The script then trusts **only** the CAs in this file, and no public ones.

**For a whole service:** add your CA to the system, then tell `requests` to use the system's list.

```bash
cp company-ca.pem /etc/pki/ca-trust/source/anchors/ && update-ca-trust          # RHEL, Rocky
cp company-ca.pem /usr/local/share/ca-certificates/company-ca.crt && update-ca-certificates   # Ubuntu
```

```ini
[Service]
Environment=REQUESTS_CA_BUNDLE=/etc/pki/ca-trust/extracted/pem/tls-ca-bundle.pem
```

On Ubuntu, the file is `/etc/ssl/certs/ca-certificates.crt`.

Which CA do you need? See who signed the certificate:

```bash
openssl s_client -connect <server>:443 -servername <server> -showcerts </dev/null 2>/dev/null | grep -E "^ *[0-9]* ?[si]:"
```

Get the CA file from your PKI team, and not from this connection. Otherwise you trust whoever answers.

## Encrypt a File

Use `Fernet` from the [`cryptography`](https://cryptography.io/en/latest/fernet/) package. It also notices if someone changed the file.

```python
from pathlib import Path

from cryptography.fernet import Fernet


def encrypt(source: Path, target: Path, key: bytes) -> None:
    target.write_bytes(Fernet(key).encrypt(source.read_bytes()))


def decrypt(source: Path, key: bytes) -> bytes:
    return Fernet(key).decrypt(source.read_bytes())
```

Make the key **once**, and put it into your secrets manager:

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

- A key next to the file protects nothing
- `InvalidToken` means a wrong key or a changed file
- The whole file goes into memory. For large files, use a tool such as [age](https://github.com/FiloSottile/age), or encrypt the disk
- To change the key, use `MultiFernet`: it reads with the old key, and writes with the new one

## Store Passwords of Users

Never encrypt them, and never use plain SHA-256. Use a slow hash that's made for this, such as Argon2 from [`argon2-cffi`](https://argon2-cffi.readthedocs.io/). Better still, let people log in through your company's login service.

For your script's **own** password to another system, use a secrets manager. See [Authentication](../authentication/index.md).

## Random Values

For tokens and passwords, use `secrets`. The values from `random` can be guessed:

```python
import secrets

print(secrets.token_urlsafe(32))
```

## Verify

```bash
grep -rnE --include='*.py' --exclude-dir=.venv "verify *= *False|CERT_NONE|_create_unverified_context|disable_warnings" .
```

- It finds nothing
- You decrypted a test file with the key **from the secrets manager**
- The script refuses a server with a wrong certificate. Test it with `https://self-signed.badssl.com/`

## See also

- [Authentication](../authentication/index.md)
- [Hardening](../hardening/index.md)
- [Check certificates](../../operations/scripts/index.md#check-certificates)
