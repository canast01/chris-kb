---
tags:
  - veeam
  - security
description: "Protect a Veeam backup server: updates, separate network and accounts, MFA, locked backups, analyzer checks, malware detection and break-in steps."
---
# Veeam — Hardening

<div class="kb-summary">
What protects your backups best, in the right order?

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
a: "1. Update"
b: "2. Locked\ncopy"
c: "3. Own accounts,\nMFA"
d: "4. Own\nnetwork"
e: "5. Watch\nand test"
a -> b
b -> c
c -> d
d -> e
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

Attackers look for the backup server first. If they can delete the backups, you have to pay.

## Before you begin

- **Access:** Backup Administrator, and administrator of the server
- **Changes:** sign-in, network and services. Do one step at a time, and run a job after each
- **Names:** replace anything in `<angle_brackets>`, and `vbr.example.com`, with your own values

## 1. Update

**Run 13.2 or 13.1.2 or later, or 12.3.2 P5.** See [Release Notes](../../release-notes.md#security-fixes). Subscribe to [Veeam's security advisories](https://www.veeam.com/knowledge-base.html).

- 13.x: the **Veeam Updater** installs updates. Look at it every week
- The appliance also updates its Linux system this way
- Update Enterprise Manager and the agents, too

## 2. A Copy That Nobody Can Delete

A [hardened repository](../../architecture/design-standards/index.md#hardened-repository), object storage with a lock, or tape in a safe. **If you do only one thing today, do this.**

## 3. Accounts

- Backup server **outside** the production domain: a workgroup for small sites, a separate forest for large ones
- Single users with [MFA](../authentication/index.md#turn-on-mfa), no groups
- [Four-eyes authorization](../access-control/index.md#four-eyes-authorization)
- Automatic log-off when nobody works

## 4. Network and Server

- Own network for backup servers. Open only the [needed ports](../../architecture/ports.md)
- **No way in from the internet.** Out only to Veeam's update servers and to your object storage
- No other programs on the backup server, no mail, no web browsing
- Enterprise Manager on another server
- Turn off Remote Desktop, or allow it from one admin computer only
- Easiest: use the **Veeam Software Appliance**. Veeam has already locked it down

## 5. Security & Compliance Analyzer

Veeam checks its own settings, and those of the operating system.

1. **Home** view > **Security & Compliance** on the ribbon
2. Run the check, and look at each line that says **Not implemented**
3. Repair it. If you can't, click **Suppress**, and write down why
4. Click **Schedule**: run it each day, and send the result by mail

For Windows, Veeam has a script that applies the settings: see [the guide](https://helpcenter.veeam.com/docs/vbr/userguide/best_practices_analyzer.html). **Test it first.** It turns off old protocols that other programs might need.

## 6. Look for Malware

| Check | What it finds |
|---|---|
| During the backup (*inline scan*) | Data that suddenly looks encrypted, and ransom notes. **This is off until you [turn it on](../malware-detection/index.md#turn-it-on)** |
| File list (*indexing*) | Known bad files, and many deleted or renamed files |
| Scan of the backup | Viruses, with Veeam Threat Hunter or your own scanner |
| Before a restore (*secure restore*) | The same, before the machine goes back into use |

Veeam marks a machine as **Suspicious** or **Infected**. A mark is a hint, not a proof: big updates or your own encryption can cause it, too. **Look at each one, and don't just click it away.**

## If Someone Broke In

1. **Take the backup server off the network.** Don't turn it off, and don't delete anything
2. Check the locked copy. Protect the repository's remote control (iDRAC, iLO) and the account for object storage
3. Call your security team, and [open a case with Veeam](../../troubleshooting/escalation/index.md) as Severity 1
4. **Build a new backup server.** Don't trust the old one. Restore the configuration backup there
5. Change all passwords that Veeam stored: vCenter, Windows, Linux, storage, cloud
6. Find the last clean restore point. Restore into a **separate** network, and scan there
7. Only then connect the machines again

## Checklist

- [ ] Newest build, also for agents and Enterprise Manager
- [ ] One locked or offline copy, and a restore from it was tested
- [ ] Not in the production domain, MFA on, four-eyes on
- [ ] No access from the internet
- [ ] Configuration backup encrypted, on another server
- [ ] Events go to another system
- [ ] Analyzer runs each day, and every exception has a reason

## See also

- [Malware Detection](../malware-detection/index.md)
- [Authentication](../authentication/index.md)
- [Encryption](../encryption/index.md)
- [Ports](../../architecture/ports.md)
