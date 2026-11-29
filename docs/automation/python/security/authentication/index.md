---
tags:
  - python
  - security
description: "Authentication reference covering Credential Flow — API Authentication, .env Files with python-dotenv, OAuth 2.0 (Client Credentials), Credential..."
---
# Python Automation — Authentication

<div class="kb-summary">
Authentication reference covering Credential Flow — API Authentication, .env Files with python-dotenv, OAuth 2.0 (Client Credentials), Credential Management Reference.

*Applies to: Python 3.x*
</div>

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "User / Service" as USR
participant "Python" as SVC
participant "Identity Provider\n(LDAP / OIDC / AD)" as IDP
participant "Token / Session Store" as TOKEN

USR -> SVC: Authentication request
SVC -> IDP: Validate credentials
IDP --> SVC: Identity confirmed
SVC -> TOKEN: Issue session token
TOKEN --> SVC: Token granted
SVC --> USR: Access allowed

note over SVC
  Credential Flow  API Authentication
  OAuth 2.0 (Client Credentials)
  Credential Management Reference
end note

@enduml
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Credential Flow — API Authentication

```d2
direction: right

script: "Python Script" {shape: rectangle}
envVar: "Environment Variable\n(os.environ" {shape: rectangle}
dotenv: ".env File\n(python-dotenv" {shape: rectangle}
secretsMgr: "Secrets Manager\n(AWS / HashiCorp Vault" {shape: rectangle}
apiKey: "API Key / Token" {shape: rectangle}
bearerHeader: "Authorization: Bearer\nheader" {shape: rectangle}
apiEndpoint: "API Endpoint\n(requests.get/post" {shape: rectangle}

script -> envVar
script -> dotenv
script -> secretsMgr
envVar -> apiKey
dotenv -> apiKey
secretsMgr -> apiKey
apiKey -> bearerHeader
bearerHeader -> apiEndpoint
```

```python
from dotenv import load_dotenv
import os

load_dotenv()   # finds .env by searching upward from this script's directory

api_key = os.environ.get("API_KEY")
api_url = os.environ.get("API_URL", "https://api.example.com")
```

```ini
# .env file contents — add .env to .gitignore
API_KEY=mykey
API_URL=https://api.example.com
DB_PASSWORD=s3cr3t
```

If `.env` was already committed, `git rm --cached .env` stops tracking it, but the secret stays in history — rotate it.

## OAuth 2.0 (Client Credentials)

Used for machine-to-machine authentication where no user interaction is needed.

```python
import os
import requests

def get_access_token(token_url: str, client_id: str, client_secret: str, scope: str) -> str:
    resp = requests.post(
        token_url,
        data={
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret,
            "scope": scope,
        },
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]

token = get_access_token(
    token_url="https://auth.example.com/oauth/token",
    client_id=os.environ["CLIENT_ID"],
    client_secret=os.environ["CLIENT_SECRET"],
    scope="read:servers write:servers",
)

headers = {"Authorization": f"Bearer {token}"}
```

## Credential Management Reference

| Method | Use case | Store secret in |
|---|---|---|
| Environment variable | Any script | Shell, CI/CD secrets, systemd unit |
| `.env` file | Local development | Not in version control |
| AWS Secrets Manager | AWS-hosted scripts | IAM role, not hardcoded |
| HashiCorp Vault | Multi-cloud / on-prem | Vault token via env var |
| Python keyring | Interactive desktop tools | OS keychain |

---

## See also

- [Python — Access Control](../access-control/)
- [Python — Hardening](../hardening/)
- [Python — Encryption](../encryption/)
