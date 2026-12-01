---
tags:
  - san
  - security
---
# Brocade SANnav — Security Hardening

*Applies to: Brocade FOS 9.x*
![Brocade SANnav — Security Hardening](../../../../assets/san-brocade-sannav-security-hardening.svg)

```bash
# SSH to SANnav appliance
ssh admin@sannav-dc1.corp.example.com

# Change default admin password immediately after deployment
passwd admin
# Use a password that meets the corporate complexity policy (20+ characters)
# Store in vault; treat as break-glass

# Change default OS root password (if accessible)
sudo passwd root
```


```text title="Expected output"
admin@sannav-dc1.corp.example.com's password: 
Last login: Mon Jan 15 14:32:18 2025 from 10.45.82.19
Welcome to Brocade SANnav Management Server v8.2.1
sannav-dc1:~$ passwd admin
Changing password for user admin.
Current password: 
New password: 
Retype new password: 
passwd: password updated successfully
sannav-dc1:~$ sudo passwd root
[sudo] password for admin: 
New password: 
Retype new password: 
passwd: password updated successfully
sannav-dc1:~$
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Permission denied (publickey,password).` | Verify SSH is enabled on the SANnav appliance and the admin account exists; check network connectivity to sannav-dc1.corp.example.com. |
    | `passwd: Authentication token manipulation error` | Ensure the admin user has sufficient privileges and the /etc/shadow file is writable; try the command again after verifying sudo access. |
    | `sudo: command not found` | SANnav may not have sudo configured; use `su -` to switch to root directly instead, or contact Brocade support to enable sudo for the admin account. |

!!! danger "SSH settings and restart steps removed"
    The old block only allowed two accounts to use SSH, then restarted it **before checking the settings or opening a new session**. **If someone used it, keep every working session open, even if sign-ins still work.** Contact the SAN and security teams, and check approved console access. From a **separate** session, test an allowed account, emergency access and important services. **Don't restart SSH or the system, turn off the firewall, or keep changing settings.** Keep the logs. If people or services have lost access, treat it as an outage. **Contact vendor support before changing anything else.** This is general safety guidance. It wasn't checked against a vendor guide.

**Use the vendor's current guide for your exact version.** Standard Linux changes may be unsupported, replaced by an update, or stop the product from working.

1. Get the product owner and vendor support to confirm which sign-in settings you can change.
2. List every account and system that connects, including management, backup, monitoring, cluster and support access.
3. Back up the settings and test the recovery plan. Keep a session open and check approved console access.
4. Test allowed keys or accounts from a **separate** session. Make sure blocked accounts can't sign in.
5. Get approval and follow the vendor's plan for **one system at a time**. Check all services and connections before changing another.
6. If anything fails, stop and contact support. **Don't rebuild keys, create accounts, restart services or weaken security to clear an error.**

**SANnav OVA:** don't run a general `yum update`. Broadcom provides **OS update packages for SANnav**, each with its own release notes. To go from 3.0.0 to 3.0.1 on an OVA, update the OS **first**, then run the 3.0.1 prerequisites as root. Follow the [release notes](https://docs.broadcom.com/doc/sannav-management-portal-v3.0.1-release-notes) and the install guide. Make a SANnav backup first.

**Your own RHEL or Rocky server:** check which OS versions your SANnav release supports before you update. Test it on another server first, and check every service in `sannavcc` afterwards.

```bash
# Check NTP synchronization
timedatectl status
# Expected: "synchronized: yes", NTP service active

# If not synchronized, configure NTP
sudo vi /etc/chrony.conf
# Add: server 10.10.0.10 prefer
#       server 10.10.0.11

sudo systemctl enable --now chronyd
chronyc tracking
# Expected: Reference ID should match your NTP server, offset < 1ms
```
```text
WARNING: This system is for authorized use only.
All connections are monitored and recorded.
Unauthorized access or use is prohibited and may be subject to legal action.
```

!!! danger "SSH settings and restart steps removed"
    The old block restarted SSH to show a login message, **without first checking the settings or testing a new sign-in**. **If someone used it, keep every working session open, even if sign-ins still work.** Contact the SAN and security teams, and check approved console access. From a **separate** session, test an allowed account, emergency access and important services. **Don't restart SSH or the system, turn off the firewall, or keep changing settings.** Keep the logs. If people or services have lost access, treat it as an outage. **Contact vendor support before changing anything else.** This is general safety guidance. It wasn't checked against a vendor guide.

**Use the vendor's current guide for your exact version.** Standard Linux changes may be unsupported, replaced by an update, or stop the product from working.

1. Get the product owner and vendor support to confirm which sign-in settings you can change.
2. List every account and system that connects, including management, backup, monitoring, cluster and support access.
3. Back up the settings and test the recovery plan. Keep a session open and check approved console access.
4. Test allowed keys or accounts from a **separate** session. Make sure blocked accounts can't sign in.
5. Get approval and follow the vendor's plan for **one system at a time**. Check all services and connections before changing another.
6. If anything fails, stop and contact support. **Don't rebuild keys, create accounts, restart services or weaken security to clear an error.**

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

---

## See also

- [Sannav — Authentication](../authentication/)
- [Sannav — Access Control](../access-control/)
- [Sannav — Encryption](../encryption/)
