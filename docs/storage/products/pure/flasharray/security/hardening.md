---
description: "FlashArray hardening checklist from Everpure's public documentation."
tags:
  - pure
  - security

---
# FlashArray — Hardening

<div class="kb-summary">
Hardening a FlashArray from Everpure's public guidance: directory login over LDAPS with role mapping, short-lived API tokens, remote syslog, NTP, MFA or SSO where available, SafeMode snapshots against ransomware, and keeping Purity//FA current.

*Applies to: Everpure (formerly Pure Storage) FlashArray, Purity//FA 6.x (documented through 6.12.4, REST API 2.59)*
</div>

## Before you begin

<!-- b1-fa -->
Facts come from Everpure's (formerly Pure Storage) public documentation at [support.everpuredata.com](https://support.everpuredata.com) and the official FlashArray REST API specification ([PureStorage-OpenConnect/swagger](https://github.com/PureStorage-OpenConnect/swagger)). The full Purity//FA user guide and CLI reference need a support login, so only commands shown in public Everpure documents are used. Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_i: "Identity:\nLDAPS, roles"
n_l: "Logging:\nsyslog, NTP"
n_s: "SafeMode"
n_u: "Updates"
n_i -> n_l
n_l -> n_s
n_s -> n_u
```

- Earlier versions of this page used syslog, SNMP-trap and global admin-settings commands that don't
  exist or aren't documented; they've been replaced.

## Checklist

| Area | Action |
|---|---|
| Identity | Directory services over LDAPS with `--checkpeer`, role-mapped groups ([Authentication](authentication.md)) |
| Tokens | Remove unused API tokens; prefer OAuth API clients for automation |
| MFA, SSO | Everpure documents MFA and SSO for FlashArray; check support for your version |
| Logging | Send logs to a remote syslog server |
| Time | Set NTP so logs and snapshots line up |
| Ransomware | Turn on SafeMode for protection groups ([Backup and Restore](../operations/backup-restore.md)) |
| Software | Stay on a supported Purity//FA release ([Install and Upgrade](../operations/install-upgrade.md)) |

```bash
purelog create --uri tcp://syslog01.example.local:514 syslog01
purearray setattr --ntpserver ntp1.example.local,ntp2.example.local
```

```text title="What to look for"
The syslog target and NTP servers are listed afterwards (purearray list shows NTP). Check that the syslog
server receives messages.
```

## Verify

- Logs arrive at the syslog server, and no one shares accounts

---

## See also

- [FlashArray — Authentication](../authentication/)
- [FlashArray — Access Control](../access-control/)
- [FlashArray — Encryption](../encryption/)
