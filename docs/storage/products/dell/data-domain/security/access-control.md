---
tags:
  - dell
  - security
---
# Dell Data Domain Access Control

*Applies to: Dell EMC Storage*
![Dell Data Domain Access Control](../../../../../assets/storage-dell-data-domain-security-access-control.svg)


!!! danger "Commands that change users or sign-in settings removed"
    The old block mixed view-only commands with changes to users, passwords, roles or sign-in settings. Pasting it could have **added, changed or deleted an account, or given people access**. If someone used it, tell the backup and security teams. **Don't delete or recreate an account to undo it.** Check who has access and whether backups still work. Keep the logs, and ask Dell support what to do next.

    Use Dell's guide for your version, and make **one approved change at a time**. First, find out what uses the account or setting, and make sure another administrator can sign in. Never put passwords in commands. Afterwards, check sign-in, backups and monitoring. This is general safety guidance, not a Dell procedure.

```bash
# List current users and roles
user show
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

---

## See also

- [Data Domain — Authentication](../authentication/)
- [Data Domain — Hardening](../hardening/)
- [Data Domain — Encryption](../encryption/)
