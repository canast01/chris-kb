---
tags:
  - aria-networks
  - security
  - vmware
---
# vRNI Security Hardening

*Applies to: VMware Aria 8.x*
![vRNI Security Hardening](../../../../../assets/virtualization-vmware-aria-operations-for-networks-security-.svg)


!!! danger "SSH settings and restart steps removed"
    The old block turned off password sign-ins and only allowed one account. It then restarted SSH **without first testing that account's key**. **If someone used it, keep every working session open, even if sign-ins still work.** Contact the Aria and security teams, and check approved console access. From a **separate** session, test an allowed account, emergency access and important services. **Don't restart SSH or the system, turn off the firewall, or keep changing settings.** Keep the logs. If people or services have lost access, treat it as an outage. **Contact vendor support before changing anything else.** This is general safety guidance. It wasn't checked against a vendor guide.

**Use the vendor's current guide for your exact version.** Standard Linux changes may be unsupported, replaced by an update, or stop the product from working.

1. Get the product owner and vendor support to confirm which sign-in settings you can change.
2. List every account and system that connects, including management, backup, monitoring, cluster and support access.
3. Back up the settings and test the recovery plan. Keep a session open and check approved console access.
4. Test allowed keys or accounts from a **separate** session. Make sure blocked accounts can't sign in.
5. Get approval and follow the vendor's plan for **one system at a time**. Check all services and connections before changing another.
6. If anything fails, stop and contact support. **Don't rebuild keys, create accounts, restart services or weaken security to clear an error.**

```bash
# On Platform VM, if no external firewall:
sudo iptables -A INPUT -p tcp --dport 443 -s 10.10.10.0/24 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 443 -j DROP
sudo iptables-save > /etc/iptables/rules.v4
```

```text title="Expected output"
(no output — command completes silently)
(no output — command completes silently)
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `iptables v1.8.7 (nf_tables): Could not fetch rule set generation id: Permission denied` | Run commands with `sudo` or as root user. |
    | `iptables-save: command not found` | Install iptables-persistent package with `sudo apt-get install iptables-persistent` on Debian/Ubuntu systems. |
```bash
sudo vim /etc/nginx/nginx.conf
# Set:
ssl_protocols TLSv1.2 TLSv1.3;
ssl_ciphers ECDHE-RSA-AES256-GCM-SHA384:ECDHE-RSA-AES128-GCM-SHA256;
ssl_prefer_server_ciphers on;

sudo nginx -t && sudo systemctl reload nginx
```
```yaml
Settings → Notifications → Syslog
  Protocol: TCP
  Host: siem.example.local
  Port: 514
  Format: RFC 5424
Enable: Audit events, Alert notifications
```
```bash
# Check current expiry
echo | openssl s_client -connect vrni.example.local:443 2>/dev/null \
  | openssl x509 -noout -enddate

# Renew 30 days before expiry via Settings → SSL Certificate → Upload
```


```text title="Expected output"
notAfter=Jan 15 12:34:56 2025 GMT
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `unable to load certificate` | Ensure the certificate file path is correct and the file contains valid PEM-encoded certificate data. |
    | `SSL: CERTIFICATE_VERIFY_FAILED` | This is expected for self-signed certificates; the command still extracts the expiry date successfully despite the verification warning. |
## Before you begin

- **Access:** vCenter Administrator role
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## See also

- [Aria Operations for Networks — Access Control](../access-control/)
- [Aria Operations for Networks — Authentication](../authentication/)
- [vRNI Health Checks](../../operations/health-checks/)
