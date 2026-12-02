---
tags:
  - commvault
  - operations
---
# Commvault Backup and Restore — Procedures

```bash
# Password must be Base64 UTF-8 encoded; since Platform Release 2024E use commandcenter/api
read -rsp 'admin password: ' PW; echo   # typed, not saved in shell history or the command line
curl -s -X POST "https://commandcenter.example.com/commandcenter/api/Login" \
  -H "Accept: application/json" \
  -H "Content-Type: application/json" \
  --data @<(printf '{"username":"admin","password":"%s"}' "$PW") | jq '.token'
unset PW
```

```text title="Expected output"
Output varies; the token value starts with "QSDK ". See
https://documentation.commvault.com/11.46/software/rest_api_authentication_post_login.html
```

```text
Subclient → Restore → In-Place → Overwrite existing data: Yes
```
```text
Subclient → Restore → Out-of-Place → Specify destination client and path
```
```d2
direction: right

B: "B" {shape: rectangle}
C: "Entire VM" {shape: rectangle}
D: "Specific files/folders" {shape: rectangle}
E: "Application data\nExchange / SQL / AD" {shape: rectangle}
F: "F" {shape: rectangle}
G: "Original location\nIn-Place Restore" {shape: rectangle}
H: "Alternate host/DS\nOut-of-Place Restore" {shape: rectangle}
I: "I" {shape: rectangle}
J: "File-Level Recovery\nvia live browse" {shape: rectangle}
K: "Mount backup as\nvirtual volume\nthen browse" {shape: rectangle}
L: "L" {shape: rectangle}
M: "Exchange → Mailbox\nor Item Restore" {shape: rectangle}
N: "SQL → DB Restore\nor Table-level" {shape: rectangle}
O: "AD → Authoritative\nor Non-authoritative" {shape: rectangle}
P: "Validate services post-restore" {shape: rectangle}
Q: "Q" {shape: rectangle}
R: "Recovery Complete" {shape: rectangle}
S: "Escalate /\nRestore alternate point" {shape: rectangle}
A: "Recovery Request" {shape: rectangle}

B -> C
B -> D
B -> E
F -> G
F -> H
I -> J
I -> K
L -> M
L -> N
L -> O
G -> P
H -> P
J -> P
K -> P
M -> P
N -> P
O -> P
Q -> R
Q -> S
```

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

participant "Source\n(Commvault)" as SRC
participant "Backup Engine" as ENG
participant "Target / Vault" as TGT

SRC -> ENG: Verify
ENG -> TGT: Write
TGT --> ENG: Confirmed
ENG --> SRC: Done

@enduml
```

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- **Job status:** confirm backup job completed with status Success (not Warning)
- **Recovery test:** test a restore on a separate, isolated system that can't reach live systems. Never restore over the original as a test. This is a general safety rule
- **Retention:** verify old recovery points are expiring per the configured retention policy

---

## See also

- [Commvault — Procedures](../procedures/)
- [Commvault — Health Checks](../health-checks/)
- [Commvault — Common Issues](../../troubleshooting/common-issues/)
