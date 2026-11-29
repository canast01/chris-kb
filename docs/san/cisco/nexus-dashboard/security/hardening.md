---
tags:
  - san
  - security
---
# Cisco Nexus Dashboard — Security Hardening

*Applies to: Cisco MDS / NX-OS*
![Cisco Nexus Dashboard — Security Hardening](../../../../assets/san-cisco-nexus-dashboard-security-hardening.svg)

Change the admin password in the web interface, and keep it in a password vault. By default, this also changes the `rescue-user` password. To use a different one for `rescue-user`, log in to the node as that user and run:

```bash
acs passwd
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html
```

   ```text
3. Click **Save**. The banner appears below the login form.

---

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## 7. Backup Encryption

Enable backup encryption to protect backup archives at rest on the remote backup server:

1. Navigate to **Admin Console > Operations > Backup > Settings**.
2. Enable **Encrypt Backups**.
3. Set a strong passphrase (20+ characters).
4. Store the passphrase in vault immediately.

Without backup encryption, backup archives contain all ND configuration including switch credentials in their encrypted form — still sensitive and should not be stored in plain text on a backup server.

---

## 8. Audit Logging

Ensure audit logging is enabled and forwarded to the SIEM:

1. **Admin Console > Operations > Audit Logs** — confirm events are being recorded.
2. Configure syslog forwarding to forward audit events to the SIEM:
```
   ```bash
   # Add the syslog server in the web interface (see System Settings)
   ```
3. Set up SIEM alerts for:
   - Multiple failed logins (> 5 in 5 minutes)
   - Admin account login events
   - Configuration changes (zone changes, user additions)
   - Login from unexpected source IP

---

## 9. Kubernetes Security Baseline

ND's Kubernetes control plane has several security defaults that should be verified:

Cisco manages the Kubernetes settings on Nexus Dashboard, so don't change them. Install supported releases, and follow Cisco's security notices.

As `rescue-user`, you can use **read-only** `kubectl` commands. Pod names and namespaces can differ between versions, so list them first:

```bash
kubectl get pods -A
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html
```

Log in to a node as `rescue-user`, then run:

```bash
acs ntp show
```

```text title="Expected output"
Output varies. See: https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/troubleshooting.html
```

Change NTP settings in the web interface. See [System Settings](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/articles-431/working-with-system-settings.html).

---

## See also

- [Nexus Dashboard — Authentication](../authentication/)
- [Nexus Dashboard — Access Control](../access-control/)
- [Nexus Dashboard — Encryption](../encryption/)
