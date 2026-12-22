---
tags:
  - github-actions
  - security
---
# GitHub Actions — Authentication

```yaml
# Default token usage
jobs:
  build:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v7
        with:
          token: ${{ secrets.GITHUB_TOKEN }}

      - name: Call GitHub API
        run: |
          curl -H "Authorization: Bearer ${{ secrets.GITHUB_TOKEN }}" \
               https://api.github.com/repos/${{ github.repository }}
```

```yaml
# Create a fine-grained PAT at:
# GitHub → Settings → Developer settings → Personal access tokens → Fine-grained tokens

# Store as a repository secret, then reference in workflows
- name: Cross-repo checkout
  uses: actions/checkout@v7
  with:
    repository: myorg/other-repo
    token: ${{ secrets.PAT_TOKEN }}
```
```d2
direction: right

gt: "GITHUB_TOKEN\nCreated for each job\nScoped to this repo" {shape: rectangle}
oidc: "OIDC token\nShort-lived\nNo stored secret" {shape: rectangle}
pat: "Fine-grained PAT\nStored as a secret\nSet an expiry date" {shape: rectangle}
old: "Classic PAT\nBroad access" {shape: rectangle}
gh: "This repo\nAPI, packages, releases" {shape: rectangle}
cl: "AWS / Azure / Google Cloud" {shape: rectangle}
oth: "Other repos" {shape: rectangle}
leg: "Only if nothing\nelse is supported" {shape: rectangle}

gt -> gh: "use first"
oidc -> cl: "best for cloud deploys"
pat -> oth: "best for cross-repo work"
old -> leg: "avoid"
```

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "User / Service" as USR
participant "GitHub Actions" as SVC
participant "Identity Provider\n(LDAP / OIDC / AD)" as IDP
participant "Token / Session Store" as TOKEN

USR -> SVC: Authentication request
SVC -> IDP: Validate credentials
IDP --> SVC: Identity confirmed
SVC -> TOKEN: Issue session token
TOKEN --> SVC: Token granted
SVC --> USR: Access allowed

@enduml
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

---

## See also

- [GitHub Actions — Access Control](../access-control/)
- [GitHub Actions — Hardening](../hardening/)
- [GitHub Actions — Encryption](../encryption/)
