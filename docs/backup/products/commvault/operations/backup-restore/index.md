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
direction: down

a: "Recovery request" {shape: rectangle}
w: "Agree what to restore, the point\nin time, and who approves it" {shape: rectangle}
o: "Restore to a different\nplace first" {shape: rectangle}
v: "Is the restored\ndata good?" {shape: diamond}
x: "Try another recovery point\nor contact support" {shape: rectangle}
q: "Must it replace\nthe original?" {shape: diamond}
u: "Use the restored copy" {shape: rectangle}
p: "Protect the current data first\nAn in-place restore overwrites it" {shape: rectangle}
i: "Restore in place\nwith written approval" {shape: rectangle}
c: "Check the application" {shape: rectangle}

a -> w
w -> o
o -> v
v -> x: "No"
x -> o
v -> q: "Yes"
q -> u: "No"
q -> p: "Yes"
p -> i
u -> c
i -> c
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
