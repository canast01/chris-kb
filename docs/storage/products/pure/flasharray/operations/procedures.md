---
description: "FlashArray procedures: volumes, hosts, replication and File Services, from Everpure's public documentation."
tags:
  - operations
  - pure

---
# FlashArray — Procedures

<div class="kb-summary">
Common FlashArray tasks with commands from Everpure's public documents: create and connect volumes, set host personality, add volumes to protection groups, set ActiveCluster preferences, run ActiveDR promote and demote, and set up File Services.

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
n_v: "Volume"
n_h: "Host"
n_p: "Protection group"
n_r: "Replication"
n_v -> n_h
n_h -> n_p
n_p -> n_r
```

- Check the change against your change process; replication commands affect both sites.

## Volumes and Hosts

```bash
purevol create --size 1T db01
purehost create --wwnlist 21:00:00:24:ff:00:00:01 sql01
purehost setattr --personality esxi esx01
purehost connect --vol db01 sql01
purevol disconnect --host sql01 db01
```

```text title="What to look for"
Each command shows the object. Set --personality only when Everpure's host guide calls for it
(for example ESXi). Disconnecting removes host access at once.
```

## Replication

| Task | Command |
|---|---|
| Prefer the local array (ActiveCluster) | `purehost setattr --preferred-array` |
| Pod failover preference | `purepod setattr --failover-preference` |
| ActiveDR promote or demote | `purepod promote`, `purepod demote --quiesce` |

## File Services

On Purity//FA 6.8.2 and later File Services is on by default. Use the Server Creation Wizard (file VIF,
file DNS, Active Directory), then create file systems, managed directories and export policies.
Active Directory serves NFS and SMB; LDAP serves NFS only.

## Verify

- Hosts see the volume, and replication shows the expected state

---

## See also

- [FlashArray — Health Checks](../health-checks/)
- [FlashArray — CLI Reference](../cli-reference/)
- [FlashArray — Common Issues](../../troubleshooting/common-issues/)
