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
```bash
sudo vi /etc/ssh/sshd_config

# Recommended settings:
Protocol 2
PermitRootLogin no
PasswordAuthentication yes     # or 'no' if using SSH key auth
PubkeyAuthentication yes
PermitEmptyPasswords no
MaxAuthTries 3
LoginGraceTime 30
ClientAliveInterval 300        # disconnect idle sessions after 5 minutes
ClientAliveCountMax 2
X11Forwarding no
AllowTcpForwarding no
AllowUsers admin sannav        # restrict SSH to specific local accounts

sudo systemctl restart sshd

# Verify
sudo sshd -T | grep -E "permitrootlogin|passwordauthentication|protocol|maxauthtries"
```

```text title="Expected output"
permitrootlogin no
passwordauthentication yes
protocol 2
maxauthtries 3
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `sshd: no hostkeys available -- exiting.` | Ensure `/etc/ssh/ssh_host_*_key` files exist; regenerate with `sudo ssh-keygen -A` if missing. |
    | `Job for sshd.service failed because the control process exited with error code.` | Check syntax errors in sshd_config with `sudo sshd -t` before restarting the service. |
    | `sshd_config: line X: Bad configuration option: "AllowUsers"` | Verify the directive name is correct (should be `AllowUsers`, not `AllowUser`) and check for typos in usernames. |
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
```bash
sudo vi /etc/issue.net
# Add:
# WARNING: Authorized access only. All activities are monitored and logged.

sudo vi /etc/ssh/sshd_config
# Banner /etc/issue.net
sudo systemctl restart sshd
```


```text title="Expected output"
(no output — command completes silently)
(no output — command completes silently)
(no output — command completes silently)
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `E325: ATTENTION` | Close the existing vim swap file with `rm /etc/issue.net.swp` before editing, or use `vim -r` to recover. |
    | `sshd[12345]: error: /etc/ssh/sshd_config line 50: Bad configuration option: "banner"` | Change `Banner` to use correct capitalization in sshd_config (capital B). |
    | `Job for ssh.service failed because the control process exited with error code.` | Validate sshd_config syntax with `sudo sshd -t` before restarting to identify configuration errors. |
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
