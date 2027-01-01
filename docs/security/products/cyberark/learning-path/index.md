---
tags:
  - learning-path
  - security
  - cyberark
description: "Learn CyberArk PAM Self-Hosted in five stages: how it works, build one, run it, secure it and fix it."
---
# CyberArk — Learning Path

<div class="kb-summary">
The order to read the CyberArk pages in, and what you should be able to do after each stage.

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x. Not Privilege Cloud*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "1. How it works"
b: "2. Build one"
c: "3. Run it"
d: "4. Secure it"
e: "5. Fix it"
a -> b -> c -> d -> e
```

## Before you begin

**Practise only on a test system.** A mistake on the real one can lock everybody out. CyberArk has no free version for this, so ask your company or the vendor for a lab.

## Stage 1: how it works

**Read:** [How It Works](../architecture/how-it-works/index.md), [Design Standards](../architecture/design-standards/index.md), [Integrations](../architecture/integrations/index.md), [Ports](../architecture/ports.md)

**Remember:**

- The **Vault** stores, the **PVWA** shows, the **CPM** changes, and the **PSM** connects and records.
- You give rights for a whole **Safe**, not for one account.
- A **platform** says how the password of one type of system is changed.

**You're ready when** you can say what still works if the CPM is down, and what doesn't if the Vault is down.

## Stage 2: build one

**Read:** [Deploy](../deploy/index.md), [Install & Upgrade](../operations/install-upgrade/index.md)

**Remember:**

- The Vault has its own server, outside the domain, with nothing else on it.
- The order matters: each part needs the one before it.
- Look after the **Operator** and **Master** keys before you install anything.

**You're ready when** you can add an account, connect through the PSM and play the recording.

## Stage 3: run it

**Read:** [Health Checks](../operations/health-checks/index.md), [Procedures](../operations/procedures/index.md), [Backup & Restore](../operations/backup-restore/index.md), [CLI Reference](../operations/cli-reference/index.md), [Scripts](../operations/scripts/index.md)

**Remember:**

- Look every day for accounts where the password change failed.
- Before the CPM changes a service account, find everything that uses it.
- A backup without the keys is useless.

**You're ready when** you have switched to the DR Vault **and back** in a test system.

## Stage 4: secure it

**Read:** [Authentication](../security/authentication/index.md), [Access Control](../security/access-control/index.md), [Encryption](../security/encryption/index.md), [Hardening](../security/hardening/index.md)

**Remember:**

- Everybody signs in with MFA.
- *Use* is enough for most people. *Retrieve* shows the password.
- *Manage Safe members* is as strong as all other rights together.
- Send the logs to a system that CyberArk administrators can't change.

**You're ready when** you can explain who could read one password today, and how you would notice.

## Stage 5: fix it

**Read:** [Common Issues](../troubleshooting/common-issues/index.md), [Diagnostics](../troubleshooting/diagnostics/index.md), [Known Issues](../troubleshooting/known-issues.md), [Escalation](../troubleshooting/escalation/index.md)

**Remember:**

- Find out which **part** fails first. The person sees the same message for many causes.
- If a password change fails, check the target, the network and the rights of the account before you try again. **Many tries can lock the account.**
- Only one Vault may be active.

**You're ready when** you can find the cause of a failed password change from the log.

## See also

- [CyberArk — Release Notes](../release-notes.md)
- [Venafi — Learning Path](../../venafi/learning-path/index.md)

Source: [the vendor's documentation](https://docs.cyberark.com/pam-self-hosted/latest/en/content/resources/_topnav/cc_home.htm)
