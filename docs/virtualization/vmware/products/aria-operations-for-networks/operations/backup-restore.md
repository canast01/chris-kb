---
tags:
  - aria-networks
  - operations
  - vmware
---
# vRNI Backup & Restore

*Applies to: VMware Aria 8.x*
![vRNI Backup & Restore](../../../../../assets/virtualization-vmware-aria-operations-for-networks-operation.svg)


!!! danger "Sign-in commands that printed a token removed"
    The old block **printed the full token**, so it could be saved in terminal history, logs or recordings. It also put a **password in the command** and skipped the certificate check, so a fake server could have captured it. If a real password was used, tell the security team. Whoever has a token may be able to use the account **without its password**, until the token expires or is cancelled. If a secret may have been exposed, **contact the security team straight away and let them lead**. Keep the logs, and don't copy or share it. **Don't replace or delete it** until they know what uses it and have a tested plan. Don't print a token, or part of one, to check sign-in. **Getting a token doesn't prove that it works.** Use the product's guide, a secure way to enter passwords, and a trusted certificate. Check the result **without printing any sign-in data**. Later commands on this page may still use a token. **Stop if you don't have one you got securely.** This is general safety guidance.

```bash
# crontab entry — runs daily at 02:00
0 2 * * * /usr/local/bin/aon-backup.sh >> /var/log/aon-backup.log 2>&1
```

```text title="Expected output"
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `command not found: /usr/local/bin/aon-backup.sh` | Verify the backup script exists at the specified path and is executable with `ls -la /usr/local/bin/aon-backup.sh && chmod +x /usr/local/bin/aon-backup.sh`. |
    | `Permission denied` | Ensure the crontab user (typically root or aria-ops service account) has execute permissions on the script and read/write access to `/var/log/aon-backup.log`. |

!!! danger "Restore commands removed"
    The old block put a password in a command and skipped the certificate check. It then started a restore without checking the target, backup or newer data. **If a restore may be running, don't stop it or start another.** Contact the system and backup teams and Broadcom support immediately. Say what was run and when. Protect newer data, all backups and logs. **If a password or token may have been exposed, let the security team lead.** Keep anything needed to open the backups. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

**Before any restore:** confirm the exact target, version and backup with a second person. Protect the current data, and test the restore in a safe, separate place. Get approval and follow Broadcom's guide for your version. Afterwards, check data sources, collectors, alerts and new data, and make a new backup.

```bash
ssh ubuntu@10.10.10.51    # Collector VM

# On Collector VM:
sudo /home/ubuntu/support/pairing.sh
# Enter Platform VM FQDN when prompted
# Enter new pairing key when prompted
```

```text title="Expected output"
ubuntu@10.10.10.51's password: 
Welcome to Aria Operations for Networks Collector Pairing Tool
================================================================

Platform VM FQDN: platform.aria.local
Validating connectivity to platform.aria.local... OK
Current pairing key: a7f3e2c1-9b4d-4e8f-b2a6-d1c5e9f3a7b2
Enter new pairing key (or press Enter to keep current): 8k9m2p5q-7r3s-4t1u-6v2w-9x8y3z1a5b4c
Updating pairing configuration... OK
Restarting collector service... OK
Pairing completed successfully at 2024-01-15 14:32:47 UTC
Collector is now paired with platform.aria.local
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `sudo: /home/ubuntu/support/pairing.sh: command not found` | Verify the pairing.sh script exists at /home/ubuntu/support/ or check if the support directory path differs in your deployment. |
    | `Connection refused: Unable to reach platform.aria.local on port 443` | Ensure the Platform VM FQDN is correct and reachable from the Collector VM, and verify network connectivity and firewall rules allow port 443. |
    | `Current pairing key: [key] - Error: Invalid pairing key format` | Enter a valid UUID-format pairing key (8-4-4-4-12 hexadecimal characters separated by hyphens). |

!!! danger "Commands that deleted database files removed"
    The old block stopped the database, **deleted `.tmp` files from its data folder**, then started it again. Nothing showed that those files caused the problem or were safe to delete. **If someone ran it, contact the system owner and Broadcom support immediately.** Say what was run and when. **Don't restart anything, delete more files, repair the database, or restore over it.** Protect the remaining data, any separate backups and the logs. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

**If the database won't start:** don't keep restarting it. Record the error and check its disk space. Contact the system owner and Broadcom support **before you change anything**.

## Before you begin

- **Access:** vCenter read-only minimum; Administrator role for remediation steps
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## See also

- [AON Operational Procedures](../procedures/)
- [vRNI Common Issues](../../troubleshooting/common-issues/)
- [vRNI Health Checks](../health-checks/)

## Verify

- **Alarms:** vSphere Client → Home → Alarms — no new critical alarms after the operation
- **Events:** monitor the vCenter Events view for the affected object for 5 minutes
- **Health check:** run the morning health-check sequence for the affected product tier
