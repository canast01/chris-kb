---
tags:
  - linux
  - security
---
# Linux — Authentication

```bash
# Create a service account (no login shell, no home directory)
useradd -r -s /sbin/nologin -M svcaccount

# Create an interactive user with home directory
useradd -m -s /bin/bash -c "Jane Smith" jsmith

# Lock an account immediately
passwd -l username

# Expire an account on a specific date
usermod --expiredate 2026-06-01 username

# Check account status (L=locked, P=password set, NP=no password)
passwd -S username

# List all accounts with UID >= 1000 (non-system)
awk -F: '$3 >= 1000 { print $1, $3, $7 }' /etc/passwd
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `useradd: user 'svcaccount' already exists` | Something may be using this account, so keep it. Find out what uses it, then reuse it if it's the right one, or choose a new name. |

```bash
# /etc/security/pwquality.conf
minlen = 14
minclass = 3
maxrepeat = 3
maxsequence = 4
dcredit = -1
ucredit = -1
lcredit = -1
ocredit = -1
dictcheck = 1
```

```bash
# /etc/pam.d/system-auth — add pwquality to password section
password    requisite     pam_pwquality.so try_first_pass local_users_only retry=3
```

```bash
# Don't edit /etc/pam.d/system-auth by hand: authselect manages it.
# Keep a root session open and test a new login before you close it.
authselect current
authselect enable-feature with-faillock
authselect enable-feature without-nullok    # no blank-password logins

# Set the lockout policy in /etc/security/faillock.conf:
#   deny = 5
#   unlock_time = 900
```

```text title="Expected output"
Output varies. See: https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/configuring_authentication_and_authorization_in_rhel/configuring-user-authentication-using-authselect_configuring-authentication-and-authorization-in-rhel
```

```bash
# View failed attempt count for a user
faillock --user jsmith

# Manually unlock an account
faillock --user jsmith --reset
```

```text title="Expected output"
Output varies. See: https://man7.org/linux/man-pages/man8/faillock.8.html
```

```bash
# /etc/ssh/sshd_config — recommended hardened settings
# Before reloading sshd: confirm key login works, run "sshd -t", and keep a session open.
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
AuthorizedKeysFile .ssh/authorized_keys
PermitEmptyPasswords no
MaxAuthTries 4
LoginGraceTime 60
X11Forwarding no
AllowTcpForwarding no
ClientAliveInterval 300
ClientAliveCountMax 2
Banner /etc/issue.net

# Restrict to specific groups
AllowGroups sshusers domain\ users@CORP.LOCAL

# Use only strong algorithms
KexAlgorithms curve25519-sha256,diffie-hellman-group14-sha256
Ciphers aes256-gcm@openssh.com,aes128-gcm@openssh.com
MACs hmac-sha2-512,hmac-sha2-256
HostKeyAlgorithms ecdsa-sha2-nistp256,ssh-ed25519
```

```bash
# Validate config and reload
sshd -t && systemctl reload sshd
```

```bash
# Generate an Ed25519 key (preferred) with passphrase
ssh-keygen -t ed25519 -C "jsmith@corp.local" -f ~/.ssh/id_ed25519

# Deploy public key to a server
ssh-copy-id -i ~/.ssh/id_ed25519.pub jsmith@server01

# Manually append key (when ssh-copy-id not available)
cat ~/.ssh/id_ed25519.pub | ssh jsmith@server01 "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"

# Correct permissions — SSH refuses keys with wrong permissions
chmod 700 ~/.ssh
chmod 600 ~/.ssh/authorized_keys
chmod 600 ~/.ssh/id_ed25519
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ssh-copy-id: command not found` | Use the manual append method with `cat ~/.ssh/id_ed25519.pub | ssh jsmith@server01 "mkdir -p ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"` instead. |

```bash
# Install required packages (RHEL)
dnf install -y realmd sssd oddjob oddjob-mkhomedir adcli samba-common

# Discover the domain
realm discover CORP.LOCAL

# Join — prompts for an AD admin account
realm join --user=Administrator CORP.LOCAL

# Verify membership
realm list
id administrator@corp.local
```
```ini
# /etc/sssd/sssd.conf (chmod 600)
[sssd]
domains = corp.local
config_file_version = 2
services = nss, pam

[domain/corp.local]
ad_domain = corp.local
krb5_realm = CORP.LOCAL
realmd_tags = manages-system joined-with-samba
cache_credentials = True
id_provider = ad
auth_provider = ad
access_provider = ad
krb5_store_password_if_offline = True
default_shell = /bin/bash
use_fully_qualified_names = False
fallback_homedir = /home/%u

# Restrict login to specific AD group
ad_access_filter = memberOf=CN=LinuxAdmins,OU=Groups,DC=corp,DC=local
```
```bash
systemctl restart sssd
# Test lookup
id jsmith
getent passwd jsmith
```

```bash
# /etc/pam.d/system-auth — session section
session     optional      pam_oddjob_mkhomedir.so umask=0077

systemctl enable --now oddjobd
```

```bash
visudo
```

```text
# /etc/sudoers — safe baseline
Defaults    requiretty
Defaults    use_pty
Defaults    logfile=/var/log/sudo.log
Defaults    log_input, log_output
Defaults    passwd_timeout=1
Defaults    timestamp_timeout=5

# Wheel group — full sudo with password
%wheel  ALL=(ALL) ALL

# Domain admins group from AD — specific commands only
%linuxadmins@corp.local  ALL=(ALL) /usr/bin/systemctl, /usr/sbin/useradd, /usr/sbin/userdel

# WARNING: package managers run install scripts as root, so this gives full root access.
# Protect this account like root.
svcansible  ALL=(root) NOPASSWD: /usr/bin/apt, /usr/bin/dnf
```

```bash
# Add a user to the wheel group
usermod -aG wheel jsmith

# Verify sudo access
sudo -l -U jsmith

# Check sudo log
tail -f /var/log/sudo.log
```

```bash
# Place overrides in /etc/sudoers.d/ — avoids editing main sudoers
cat > /etc/sudoers.d/99-linuxadmins << 'EOF'
%linuxadmins ALL=(ALL) ALL
EOF
chmod 0440 /etc/sudoers.d/99-linuxadmins
visudo -c -f /etc/sudoers.d/99-linuxadmins
```

```bash
# Install
dnf install -y google-authenticator   # RHEL
apt install -y libpam-google-authenticator   # Ubuntu

# Each user runs this to generate their TOTP seed
google-authenticator --time-based --disallow-reuse --force --rate-limit=3 --rate-time=30 --window-size=3
```

```bash
# /etc/pam.d/sshd — add TOTP requirement
# nullok lets users who have not set up TOTP log in without a code.
# Remove it once everyone is enrolled.
auth    required    pam_google_authenticator.so nullok
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `sshd[1234]: fatal: /etc/pam.d/sshd: line 5: unknown module type: pam_google_authenticator.so` | **Don't restart SSH to clear this error.** Keep a session open and check approved console access. Check the PAM file and the module's location against your Linux version's guide. Test every sign-in method on a test server first, and get approval before any change. |

!!! danger "These settings could lock people out"
    **Don't copy this example straight to a live server.** It can stop anyone who hasn't set up both a key and a code. It can also stop automation, backups and emergency access. Test each allowed sign-in from a separate session. Keep a session open and check approved console access. Run `sudo sshd -t`, get approval, and plan how to undo the change. This is general safety guidance. It wasn't checked against a vendor guide.

```bash
# /etc/ssh/sshd_config — require both key and TOTP
AuthenticationMethods publickey,keyboard-interactive
# On OpenSSH older than 8.7, use: ChallengeResponseAuthentication yes
KbdInteractiveAuthentication yes
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `sshd[12847]: error: Unsupported AuthenticationMethods 'publickey,keyboard-interactive'` | **Don't restart SSH to clear this error.** Keep a session open and check approved console access. Check which settings your OpenSSH version supports, then run `sudo sshd -t`. Test every sign-in method on a test server first, and get approval before any change. |

**This check only covers SSH settings, not PAM or sign-in codes.** Set up and test each user, emergency account and automation account on a test server first. **Only run this after testing every needed sign-in method, with a session open and approved console access checked.** `&&` stops the next command if the settings check fails. **Settings with no errors can still lock people out.** Straight afterwards, test each allowed account in a **new** session, including automation and emergency access:

```bash
sudo sshd -t && sudo systemctl reload sshd
```

```bash
# /etc/pam.d/sshd — Duo PAM integration
auth    sufficient    /lib64/security/pam_duo.so

# /etc/duo/pam_duo.conf
[duo]
ikey = DIXXXXXXXXXXXXXXXXXX
skey = xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
host = api-XXXXXXXX.duosecurity.com
failmode = safe    # 'safe' allows login if Duo is unreachable; 'secure' blocks
```

```bash
# Configure SSH to accept certificate-signed keys
# /etc/ssh/sshd_config
TrustedUserCAKeys /etc/ssh/ca.pub

# Sign a user's public key with the CA
ssh-keygen -s ca_key -I "jsmith@corp.local" -n jsmith -V +52w ~/.ssh/id_ed25519.pub
# This creates id_ed25519-cert.pub

# The user presents both the key and certificate automatically
ssh -i ~/.ssh/id_ed25519 server01
```

```bash
# Failed SSH logins
journalctl _SYSTEMD_UNIT=sshd.service | grep "Failed password\|Invalid user" | tail -30

# Successful logins
last -n 20

# All authentication events (PAM) via auditd
ausearch -m USER_AUTH --start today

# Currently logged-in users
w
who

# Failed sudo attempts
grep "FAILED" /var/log/sudo.log | tail -20
# or
ausearch -m USER_CMD --success no --start today
```

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "User / Service" as USR
participant "Linux" as SVC
participant "Identity Provider\n(LDAP / OIDC / AD)" as IDP
participant "Token / Session Store" as TOKEN

USR -> SVC: Authentication request
SVC -> IDP: Validate credentials
IDP --> SVC: Identity confirmed
SVC -> TOKEN: Issue session token
TOKEN --> SVC: Token granted
SVC --> USR: Access allowed

@enduml
```

## Before you begin

- **Access:** root or sudo-capable account on target hosts
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

---

## See also

- [Linux — Access Control](../access-control/)
- [Linux — Hardening](../hardening/)
- [Linux — Encryption](../encryption/)
