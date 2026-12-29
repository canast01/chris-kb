---
tags:
  - cyberark
  - faq
  - operations
description: "Common questions about CyberArk PAM operations, configuration, and troubleshooting. For step-by-step procedures, see the Operations section."
---
# CyberArk PAM — Frequently Asked Questions

*Applies to: CyberArk (Idira) PAM Self-Hosted 14.x and 15.x*

<div class="kb-summary">
Common questions about CyberArk PAM operations, configuration, and troubleshooting. For step-by-step procedures, see the <a href="../">Operations</a> section.
</div>
![CyberArk PAM — Frequently Asked Questions](../../../../assets/security-cyberark-operations-faq.svg)

## General

**Q: What CyberArk version is recommended for new deployments?**
A: A long-term version: 15.2 or 14.6 (December 2026). See [which versions are supported](install-upgrade/index.md#supported-versions).

**Q: How do I check the current CyberArk PAM version?**
A: Open **System Health** in the PVWA, and click a part.

## Configuration

**Q: What is the default Master Policy setting for session recording?**
A: Recording is **on**, but the rule that sessions must go through the PSM is **off**. Without the PSM, there is nothing to record. So turn on that rule in **Policies > Master Policy**. See [the defaults](../security/access-control/index.md#the-master-policy).

**Q: How do I enable CyberArk PSM for SSH session recording?**
A: Install PSM for SSH on its own Linux server with the [vendor guide](https://docs.cyberark.com/pam-self-hosted/latest/en/content/pas%20inst/installing-the-psmp.htm). Then test a session with a test account, and play the recording.

## Operations

**Q: How do I upgrade CyberArk Vault without downtime?**
A: Follow the vendor's upgrade guide for your exact versions and setup, including its upgrade order. Make a backup, test restoring it, and plan how to go back **before** you start. Don't assume there will be no downtime.

**Q: What is the correct procedure to onboard a new privileged account?**
A: In PVWA, go to Accounts → Add Account. Select the Safe, Platform, and enter credentials. Configure reconcile account if needed. CPM will manage the password automatically per the Platform policy.

## Troubleshooting

**Q: CyberArk shows 'Dual Control request pending'. What does it mean?**
A: A privileged account retrieval requires approval from a second authorised user (Dual Control is enabled on the Safe or Platform). The requester is waiting. The approver signs in to the PVWA and opens the incoming requests.

**Q: PVWA login is slow — where do I start?**
A: Check PVWA server IIS application pool health. Verify Vault connectivity from PVWA. Check Windows event logs on PVWA server. Verify LDAP/AD integration response time. Check CyberArk Vault log (`italog.log`) for errors.

## Backup and Recovery

**Q: How often should I back up the CyberArk Vault?**
A: Base it on how much data you can afford to lose, and use the vendor's backup method for your version. **Replication isn't a backup.** Test restores in an isolated environment. See [Backup and Restore](../backup-restore/).

**Q: Can I restore a single account's password history without a full Vault restore?**
A: You can restore **one Safe** under a new name, while the Vault is running. The old versions of the password are in it. See [the steps](backup-restore/index.md#restore-one-safe).

## See Also

- [CyberArk PAM Operations](index.md)
- [CyberArk PAM Troubleshooting](../../../troubleshooting/index.md)
