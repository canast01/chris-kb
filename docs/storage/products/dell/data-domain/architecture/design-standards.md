---
tags:
  - architecture
  - dell
description: "Our naming, space limit and retention lock rules for Dell PowerProtect Data Domain, with a build checklist."
---
# Data Domain — Standards

<div class="kb-summary">
Our own rules for naming, space limits and retention lock, plus a checklist for new systems. These are local rules, not Dell requirements.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>
![Data Domain — Standards](../../../../../assets/storage-dell-data-domain-architecture-design-standards.svg)

## Sizing

Use Dell's sizing tool with your own data: how much you back up, how often it changes and how long you keep it. **Don't use a fixed savings ratio.** The ratios and speeds that were here had no source.

## Names

```d2
direction: right

r: "Data Domain\n/data/col1" {shape: rectangle}
a: "su-veeam-prod\nuser: ddboost-veeam" {shape: rectangle}
b: "su-netbackup-ora\nuser: ddboost-netbackup" {shape: rectangle}
c: "su-commvault-sql\nuser: ddboost-commvault" {shape: rectangle}
m: "mtree-generic-prod" {shape: rectangle}

r -> a: "DD Boost storage unit"
r -> b: "DD Boost storage unit"
r -> c: "DD Boost storage unit"
r -> m: "MTree shared over NFS"
```

| Item | Pattern | Example |
|---|---|---|
| Storage unit | `su-<backup tool>-<use>` | `su-veeam-prod` |
| DD Boost user | `ddboost-<backup tool>` | `ddboost-veeam` |
| Replication | `<source>-to-<target>-<MTree>` | `dd-prod-to-dd-dr-su-veeam-prod` |

Give each backup application its own DD Boost user. If they share one, changing its password can stop several backup systems at once.

## Space limits

Give every MTree a soft limit that warns you and a hard limit that stops writes. We use 80% of the expected size for the soft limit and 100 to 110% for the hard limit.

**Reaching a hard limit makes backups fail.** Make sure someone gets the soft limit warning.

## Retention lock

| Mode | What it's for |
|---|---|
| Governance | Internal rules. An authorized administrator may still be able to remove the lock |
| Compliance | Legal rules. Plan as if **nobody can delete the data early**, including administrators |

!!! danger "Decide on retention lock with the data owners first"
    A wrong setting can keep data for years and fill the system. The commands that were here weren't checked, and our pages didn't agree on them. Use Dell's guide, and test on an MTree with no real backups. Get approval from the backup, legal and security teams first.

## Checklist for a new system

- [ ] The backup software supports this DD OS version. See [Install & Upgrade](../operations/install-upgrade.md#backup-software)
- [ ] The name is in DNS, and the time is synced
- [ ] The first administrator password has been changed and stored safely
- [ ] Alerts, logs and Dell support connections work
- [ ] Encryption has been decided **before** the first backup. See [Encryption](../security/encryption.md)
- [ ] Every MTree has a soft and a hard limit
- [ ] Each backup application has its own DD Boost user
- [ ] Replication works, and the second copy is up to date
- [ ] A test backup **and** a test restore worked

---

## See also

- [Data Domain — How It Works](../how-it-works/)
- [Data Domain — Integrations](../integrations/)
