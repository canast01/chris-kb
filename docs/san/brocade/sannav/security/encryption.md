---
tags:
  - san
  - security
---
# Brocade SANnav — Encryption

*Applies to: Brocade FOS 9.x*
![Brocade SANnav — Encryption](../../../../assets/san-brocade-sannav-security-encryption.svg)

## Replace a Certificate Safely

**Don't use the old certificate example.** It saved an unencrypted private key in `/tmp`. It also said that the reload wouldn't interrupt the service, but **that wasn't checked**.

1. Use Broadcom's guide for your **exact version**. If it can create the key and request
   itself, use that so the key doesn't need to be copied.
2. If you have to create the key elsewhere, use your security team's approved tool. Keep the
   key in a **protected place that only approved people can open**. Don't put it in `/tmp`,
   email, chat or a ticket.
3. **Don't put key or keystore passwords in commands, scripts or logs.**
4. Check that the key and certificate match. Check every name people and tools use to
   connect, the whole certificate chain and the dates. **Don't turn off certificate
   checks.**
5. Back up the current setup safely, **including its key**. Plan how to undo the change if
   the new certificate doesn't work. Find out which monitoring, backup and recovery tools
   connect.
6. Get approval for a maintenance window, because the service may need to restart. Keep
   another way to sign in, and follow the product's steps.
7. Afterwards, check the certificate and every tool that connects. Remove any extra copies
   of the key safely, using your security team's rules.

If you used the old example with a real key or password, **tell your security team**. They
can decide whether to replace the certificate and key, and how to do it without stopping
other tools.

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

---

## See also

- [Sannav — Hardening](../hardening/)
- [Sannav — Authentication](../authentication/)
- [Sannav — Access Control](../access-control/)
