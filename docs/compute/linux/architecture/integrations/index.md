---
tags:
  - architecture
  - linux
description: "Linux integration patterns: LDAP/AD authentication via SSSD, PAM configuration, NFS/CIFS mount management, Ansible automation hooks, and syslog forwarding to SIEM."
---
# Linux — Integrations

<div class="kb-summary">
Linux integration patterns: LDAP/AD authentication via SSSD, PAM configuration, NFS/CIFS mount management, Ansible automation hooks, and syslog forwarding to SIEM.

*Applies to: RHEL 8.x / 9.x · Ubuntu 22.04 / 24.04*
</div>

## Active Directory Authentication Flow

```mermaid
sequenceDiagram
    participant user as User (SSH)
    participant pam as PAM
    participant sssd as SSSD
    participant krb as Kerberos (KDC)
    participant ad as Active Directory

    user->>pam: SSH login attempt
    pam->>sssd: Authenticate user@domain
    sssd->>krb: Request TGT
    krb->>ad: Validate credentials
    ad-->>krb: Credential OK
    krb-->>sssd: TGT issued
    sssd-->>pam: Authentication success
    pam-->>user: Shell granted
```

**Troubleshoot AD authentication:**

```bash
# Test user lookup
id <user>@<domain>
getent passwd <user>@<domain>

# Check SSSD logs
journalctl -u sssd -n 100
cat /var/log/sssd/sssd_<domain>.log | tail -100

# Clear SSSD cache (forces re-fetch from AD)
sss_cache -E
systemctl restart sssd

# Test Kerberos ticket acquisition
kinit <user>@<DOMAIN.FQDN>
klist
```

---

## Sudo Configuration for AD Groups

```text
# /etc/sudoers.d/ad-groups — allow AD group full sudo access
%linux\ admins@domain.fqdn ALL=(ALL) ALL

# Allow passwordless sudo for a specific AD group
%linux\ ops@domain.fqdn ALL=(ALL) NOPASSWD: ALL
```

Note: AD group names with spaces require escaping the space with a backslash.

---

## Backup Agent Integration

**Veeam Agent for Linux:**

Follow the [Veeam Agent for Linux installation guide](https://helpcenter.veeam.com/docs/agentforlinux/userguide/installation_process.html).

Registration to the Veeam Backup & Replication server is done from the VBR console: Protection Groups → Add Group → select the server by hostname.

---

## Monitoring Integration

**node_exporter (Prometheus metrics):**

```bash
# Install node_exporter (RHEL — via binary or package)
dnf install golang-github-prometheus-node-exporter  # EPEL repo required

# Or via binary
useradd -r -s /bin/false node_exporter
curl -L https://github.com/prometheus/node_exporter/releases/latest/download/node_exporter-*.linux-amd64.tar.gz | tar xz
mv node_exporter-*/node_exporter /usr/local/bin/
systemctl enable --now node_exporter

# Default listen port
ss -tlnp | grep 9100
```

**Verify Prometheus can scrape the node:**

```bash
curl http://<server-ip>:9100/metrics | head -20
```

---

## iSCSI Storage Connectivity

```bash
# Install iSCSI initiator (RHEL)
dnf install iscsi-initiator-utils
systemctl enable --now iscsid

# Set initiator IQN (unique per server — set before first login)
cat /etc/iscsi/initiatorname.iscsi
# Format: InitiatorName=iqn.YYYY-MM.reverse-domain:unique-name

# Discover targets on a storage portal
iscsiadm --mode discovery --type sendtargets --portal <storage-ip>

# Login to a specific target
iscsiadm --mode node --targetname <iqn> --portal <storage-ip> --login

# Check active sessions
iscsiadm --mode session -P 3

# Rescan for new LUNs
iscsiadm --mode session --rescan
```

---

## SAN Multipath Data Path

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "App"
m: "Multipath device:\n/dev/mapper/mpatha"
1: "/dev/sdb\nover HBA 0"
2: "/dev/sdc\nover HBA 1"
f: "Fabric A"
g: "Fabric B"
s: "Storage"
a -> m
m -> 1
m -> 2
1 -> f -> s
2 -> g -> s
```

## Multipath Configuration

```bash
# Install and enable multipathd (RHEL)
dnf install device-mapper-multipath
systemctl enable --now multipathd

# Switch it on. Linux has the right settings for most arrays
mpathconf --enable --with_multipathd y

# Check multipath device map
multipath -l
multipath -ll  # verbose

# Check path states
multipath -v3 2>&1 | grep -E "checker|faulty|active"

# Don't flush or reload maps on a live host. Follow your vendor's steps.
```

**Don't set path rules for all disks at once.** Linux already knows the right settings for most arrays, and they differ. An older version of this page set every path to *multibus*, which treats good and bad paths as equal. That makes many arrays slow.

```bash
# Show the settings that are really in use. Only reading
multipathd show config local
```

If your vendor asks for other settings, put them in a `device` section for **that array only**, as its host guide says.

---

## See also

- [Linux — Design Standards](../design-standards/)
