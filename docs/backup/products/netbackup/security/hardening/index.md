---
tags:
  - netbackup
  - security
description: "A checklist to protect NetBackup against attackers: locked backups, separate network, multifactor, roles, patches and malware scans."
---
# NetBackup — Hardening

<div class="kb-summary">
A list to make it hard for an attacker to destroy your backups.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: down
a: "Attacker with\nadmin rights"
b: "Wants to delete\nthe backups"
c: "Locked storage\nsays no"
d: "Second person\nsays no"
e: "Copy in a separate\nnetwork stays"
a -> b
b -> c
b -> d
b -> e
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** the Administrator role, and root on the servers
- **Changes:** **some settings can stop backups or lock people out.** Do one at a time, and check the jobs after it
- **Names:** replace anything in `<angle_brackets>`, and `primary.example.com`, with your own values
- **Paths:** commands are for Linux. On Windows, `/usr/openv/netbackup/bin/` is `install_path\NetBackup\bin\`

## The Five Most Important

- [ ] **One copy is locked** (WORM), so nobody can delete it before its time
- [ ] **Multifactor** for everybody who can sign in
- [ ] **Two people** must agree before backups are deleted
- [ ] **One copy is in another place**, with other passwords
- [ ] **The recovery package and passphrases are outside** the backup system

## See Your Risk

The **Dashboard** has a score for the security configuration. A high score means that many settings are still open. Click it, and work through the list. See [Security configuration risk](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v166435732-174078201).

## Locked Storage

| Mode | Who can remove the lock? |
|---|---|
| Compliance | Nobody, before the time is over |
| Enterprise | People with special rights can |

**Start with a short time**, such as 7 days, on a test policy. **In compliance mode, a mistake stays**: with too long a time, the storage fills up and you can't clean it. Look at [WORM storage](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v143250065-173135000).

`bpexpdate` with `-try_expire_worm_copy` can remove the entry from the **catalog**, but not the locked data. See [details](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v143394540-174078201).

## Servers

- [ ] The servers do nothing else. No mail, no browser
- [ ] The services run as a [service user](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v149824635-174078201), not as root
- [ ] Sign-in as administrator only through a jump server
- [ ] The accounts are **not** in the same AD that you must restore after an attack
- [ ] The firewall opens only the [needed ports](../../architecture/ports.md)
- [ ] The management ports of the hardware (iDRAC, iLO) are in their own network
- [ ] Antivirus runs, with the exclusions that [Cohesity lists](https://support.cohesity.com/s/article/article-100004864)
- [ ] The time comes from your time server

## NetBackup

- [ ] AD groups with [small roles](../access-control/index.md), few administrators
- [ ] [Multiperson authorization](../access-control/index.md#two-people-for-dangerous-steps) is on
- [ ] Certificate level is *High* or *Very high*
- [ ] Data on the network: [Enforced](../encryption/index.md#on-the-network), or *Preferred on*
- [ ] Storage is encrypted, and [the keys are safe](../encryption/index.md#dont-lose-the-keys)
- [ ] Sessions end after some minutes, accounts lock after wrong tries
- [ ] No old hosts: remove clients and servers that no longer exist
- [ ] Audit records go to your log system

## Find an Attack

**Anomaly detection** looks for backups that are suddenly much bigger, or that deduplicate badly. Both can be a sign of ransomware. Look at **Detection and reporting > Anomaly detection**. See [Backup anomalies](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v149894961-174078201).

**Malware detection** scans backups with a scanner on another host. Set it up under **Detection and reporting > Malware detection > Malware detection settings**.

**Send alerts to people**, not only to the dashboard.

The steps for both are in [Detection and Isolation](../detection-isolation/index.md). **On a new installation, VMware and database backups may not be watched.** Check it there.

## Updates

- [ ] Look at the [security advisories](https://github.com/cohesity/SecAdvisory) each month
- [ ] Read [NetBackup security vulnerabilities](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v13460930-174078201)
- [ ] Install fixes for critical problems within days, first on the primary server
- [ ] Update the operating system each month

## A Separate Copy

An **isolated recovery environment** is a second place with locked storage. Its network connection is closed, except for short times when it fetches copies itself. See [the guide](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v155628796-173135000).

## Prove It

Once a year, on a test system: **sign in as administrator, and try to delete a locked backup.** Write down what happened. Then restore a system without your normal AD.

## See also

- [Detection, Locked Backups and Isolation](../detection-isolation/index.md)
- [Restore after an attack](../../operations/backup-restore/index.md#restore-after-an-attack)
- [Design Standards](../../architecture/design-standards/index.md)
- [Health Checks](../../operations/health-checks/index.md)
