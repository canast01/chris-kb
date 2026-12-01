---
tags:
  - operations
  - san
---
# Brocade SANnav — Install and Upgrade

*Applies to: Brocade FOS 9.x*
![Brocade SANnav — Install and Upgrade](../../../../assets/san-brocade-sannav-operations-install-upgrade.svg)

```bash
# After VM powers on, access the console or SSH with default credentials
# Use the login from your own setup. Never leave a default password in place
ssh admin@<sannav-ip>

# Verify network connectivity
ping 8.8.8.8       # or internal NTP/DNS server
hostname           # should return configured FQDN

# Check service startup: cd <install_home>/bin && ./sannavcc (as sannavmgr)
# Wait 5-10 minutes for all services to start on first boot

# Change default admin password
passwd admin
```


```text title="Expected output"
Output varies. See: https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal-installation-and-migration/3-0-1x/managing-the-sannav-server---sannav-command-center.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ssh: connect to host <sannav-ip> port 22: Connection refused` | Wait 2–3 minutes for SSH daemon to start after VM powers on, then retry. |
    | `Permission denied (publickey,password)` | Check the login from your own setup and that the admin account has not been locked; reset via console if needed. |
```bash
# On each switch (FOS CLI)
snmpconfig --set trapdest -index <n> -trapdest 0.0.0.0   # clear trap destination
userconfig --delete sannav_svc
```


```text title="Expected output"
Trap destination at index 1 cleared successfully.
User sannav_svc deleted successfully.
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Invalid index <n>` | Replace `<n>` with a valid integer (typically 1–4) matching your switch's trap destination configuration. |
    | `User sannav_svc does not exist` | Verify the exact username with `userconfig --show` before deletion; the service account name may differ per environment. |
## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Sannav — Procedures](../procedures/)
- [Sannav — Health Checks](../health-checks/)
- [Sannav — Deploy](../../deploy/)
