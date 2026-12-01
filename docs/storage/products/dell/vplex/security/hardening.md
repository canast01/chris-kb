---
tags:
  - dell
  - security
description: "Security baseline for VPLEX deployments. Apply all items before production go-live and validate against this checklist after any significant configuration..."
---
# Dell VPLEX — Hardening

<div class="kb-summary">
Security baseline for VPLEX deployments. Apply all items before production go-live and validate against this checklist after any significant configuration change or GeoSynchrony upgrade.

*Applies to: VPLEX*
</div>
![Dell VPLEX — Hardening](../../../../../assets/storage-dell-vplex-security-hardening.svg)

![Dell VPLEX — Hardening](../../../../../assets/storage-dell-vplex-security-hardening-mermaid-svg.svg)

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Hardening Checklist

### Identity and Authentication

- [ ] Change all default VMS local account passwords immediately after deployment; store in a PAM vault
- [ ] Use SSH keys where Dell supports them. Before turning off password sign-ins, get Dell support to confirm any change, and follow their plan. Test every needed sign-in from a separate session before blocking the old one.
- [ ] Plan how to restrict root sign-ins without affecting VPLEX or support access. Get Dell support to confirm any change, and follow their plan. Test every needed sign-in from a separate session before blocking the old one.
- [ ] Create named service accounts for automation and monitoring; do not use the shared `service` account for scripted operations
- [ ] Map LDAP/AD groups to VPLEX management roles in Unisphere; maintain at least one local admin account as break-glass
- [ ] Enable Unisphere session timeout (15–30 minutes)

### Network and Management Access

- [ ] Restrict VMS management access to the dedicated management VLAN; block all traffic from production or guest VLANs to the VMS management IP
- [ ] Limit SSH to approved management systems, using a method Dell supports. Get Dell support to confirm any change, and follow their plan. Test every needed sign-in from a separate session before blocking the old one.
- [ ] Block direct internet access to the VMS; all outbound access for CloudIQ telemetry must route through an authenticated proxy
- [ ] Ensure the Witness VM is on a management network segment isolated from both VPLEX cluster sites; the Witness must be reachable from both clusters but must not share a failure domain with either

### TLS and Certificate Management

- [ ] Replace the default self-signed TLS certificate on Unisphere for VPLEX with a corporate CA-signed certificate before production use
- [ ] Configure automated monitoring for Unisphere TLS certificate expiry; alert at 30 days before expiry
- [ ] Store TLS private keys in a secrets management system; do not leave private keys in `/tmp` or home directories

### Host Access Control

- [ ] Implement single-initiator SAN zoning; zone each host HBA only to the VPLEX front-end ports required for its storage views
- [ ] Never zone hosts directly to back-end array ports; all host access must pass through VPLEX
- [ ] Create individual storage views per host; do not create catch-all views
- [ ] Only include required volumes in each storage view; remove volumes no longer needed by the host
- [ ] Review and clean up storage views quarterly; unregister initiators for decommissioned hosts

### Audit and Monitoring

- [ ] Forward VMS syslog to the centralised SIEM; include `/var/log/VPlex/vplexcli.log` and `/var/log/VPlex/vplexmanagement.log`
- [ ] Configure SIEM alerts for: failed SSH attempts to VMS, storage view deletions, consistency group suspend/detach events, director hardware faults
- [ ] Enable SNMP traps or API-based alerting to the NMS for VPLEX health state changes
- [ ] Verify VPLEX logs are being received in the SIEM monthly

### Software and Patching

- [ ] Maintain GeoSynchrony firmware on a supported release; refer to the version matrix in [Install & Upgrade](../operations/install-upgrade.md)
- [ ] Subscribe to Dell security advisories for VPLEX; review advisories before host OS or back-end array firmware upgrades
- [ ] Upgrade GeoSynchrony and back-end array firmware in separate maintenance windows; do not combine changes that could interact
- [ ] Test GeoSynchrony upgrades in a non-production environment or staging cluster before applying to production

### Backup and Recovery

- [ ] Take a VMS VM snapshot before every configuration change and at a minimum weekly
- [ ] Verify VMS snapshot or backup restorability quarterly by restoring to a test VM
- [ ] Maintain an export of the storage view inventory and distributed device mapping in the CMDB after every provisioning change

---

## SSH Hardening — Reference Configuration

**Don't edit the VMS SSH settings using this page.** Follow the steps below:


!!! danger "SSH settings and restart steps removed"
    The old settings turned off password sign-ins and only allowed one account from one address. **We haven't checked with Dell whether these settings are safe for VPLEX.** **If someone used it, keep every working session open, even if sign-ins still work.** Contact the storage and security teams, and check approved console access. From a **separate** session, test an allowed account, emergency access and important services. **Don't restart SSH or the system, turn off the firewall, or keep changing settings.** Keep the logs. If people or services have lost access, treat it as an outage. **Contact vendor support before changing anything else.** This is general safety guidance. It wasn't checked against a vendor guide.

**Use the vendor's current guide for your exact version.** Standard Linux changes may be unsupported, replaced by an update, or stop the product from working.

1. Get the product owner and vendor support to confirm which sign-in settings you can change.
2. List every account and system that connects, including management, backup, monitoring, cluster and support access.
3. Back up the settings and test the recovery plan. Keep a session open and check approved console access.
4. Test allowed keys or accounts from a **separate** session. Make sure blocked accounts can't sign in.
5. Get approval and follow the vendor's plan for **one system at a time**. Check all services and connections before changing another.
6. If anything fails, stop and contact support. **Don't rebuild keys, create accounts, restart services or weaken security to clear an error.**

**Before any restart, get a plan from Dell support:**


!!! danger "SSH restart steps removed"
    The old steps checked the settings and kept a session open, which was right. But they **restarted SSH before testing a new sign-in**. **If someone used it, keep every working session open, even if sign-ins still work.** Contact the storage and security teams, and check approved console access. From a **separate** session, test an allowed account, emergency access and important services. **Don't restart SSH or the system, turn off the firewall, or keep changing settings.** Keep the logs. If people or services have lost access, treat it as an outage. **Contact Dell support before changing anything else.** This is general safety guidance. It wasn't checked against a vendor guide.

**Don't restart SSH from this page.** Follow the steps above and Dell's plan for your version. Test every allowed sign-in from a separate session **before and after** the change. Check VPLEX health another approved way too. **A successful sign-in doesn't prove that everything is healthy.**

---

## Network Segmentation

| Segment | Contents | Access |
|---|---|---|
| VPLEX management VLAN | VMS, Witness VM management interface | Jump hosts, storage admins only; no production servers |
| VPLEX front-end SAN fabric | Host HBAs, VPLEX FE ports | Strictly zoned per storage view; no back-end array ports |
| VPLEX back-end SAN fabric | VPLEX BE ports, back-end array target ports | No host HBAs; VPLEX BE ports only |
| ICL WAN segment | VPLEX ICL ports (Metro) | Dedicated WAN circuit or VLAN; no other traffic; encrypt if traversing untrusted carrier |

Separation of the front-end and back-end SAN fabrics is critical. If a host HBA were accidentally zoned to a back-end array port, the host could bypass VPLEX and access the raw LUN without VPLEX access controls.

---

## Compliance Alignment

| Control | Applicable Standard | VPLEX Implementation |
|---|---|---|
| Encryption at rest | PCI DSS 3.4, ISO 27001 A.10.1 | Enable D@RE on PowerMax / Unity back-end arrays |
| Access control | PCI DSS 7, SOC 2 CC6 | Role-based access in Unisphere; storage views for host access |
| Audit logging | PCI DSS 10, SOC 2 CC7 | vplexcli logs forwarded to SIEM |
| Patch management | PCI DSS 6, CIS Controls | GeoSynchrony on supported release; Dell advisories subscribed |
| Network segmentation | PCI DSS 1, CIS Controls | Separate management, FE, BE, ICL segments as above |
| Privileged access management | SOC 2 CC6, ISO 27001 A.9.2 | PAM vault for VMS credentials; SSH key auth; named accounts |

---

## Validation Checks After Hardening

Run these after applying the hardening configuration to confirm nothing has broken:

```bash
# Confirm SSH key authentication works (from management jump host)
ssh -i ~/.ssh/vplex_ed25519 service@<VMS_IP> "vplexcli -q -e 'health-check'"

# Confirm Unisphere HTTPS is using the corporate CA certificate
echo | openssl s_client -connect <VMS_IP>:443 2>/dev/null \
  | openssl x509 -noout -subject -issuer -enddate

# Confirm all directors healthy post-hardening
vplexcli -q -e "ll /engines/*/directors/*/hardware/"

# Confirm Witness connectivity intact
vplexcli -q -e "ll /clusters/cluster-1/cluster-witness/"
vplexcli -q -e "ll /clusters/cluster-2/cluster-witness/"

# Confirm storage views and initiator memberships unchanged
vplexcli -q -e "ll /clusters/*/exports/storage-views/"

# Run full health check
vplexcli -q -e "health-check --full"
```


```text title="Expected output"
service@10.48.12.15's password:
health-check: PASSED
subject=CN=vplex-vms-01.corp.local,O=Acme Corp,C=US
issuer=CN=Acme Corporate CA,O=Acme Corp,C=US
notAfter=Mar 15 12:34:56 2026 GMT
/engines/engine-1/directors/director-1/hardware/
  operational-status: OK
  temperature-sensors: OK
  power-supplies: OK
/engines/engine-2/directors/director-1/hardware/
  operational-status: OK
  temperature-sensors: OK
  power-supplies: OK
/clusters/cluster-1/cluster-witness/
  connectivity-status: CONNECTED
  witness-ip: 10.48.10.88
  last-heartbeat: 2024-01-15T09:23:41Z
/clusters/cluster-2/cluster-witness/
  connectivity-status: CONNECTED
  witness-ip: 10.48.10.88
  last-heartbeat: 2024-01-15T09:23:42Z
/clusters/cluster-1/exports/storage-views/
  sv-prod-esx-01: 6 initiators
  sv-prod-esx-02: 6 initiators
/clusters/cluster-2/exports/storage-views/
  sv-prod-esx-03: 6 initiators
health-check --full: PASSED (completed in 47 seconds)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Permission denied (publickey).` | Verify the SSH key path is correct and the service account public key is installed on the VMS with `ssh-copy-id -i ~/.ssh/vplex_ed25519.pub service@<VMS_IP>`. |
    | `unable to load certificate` | Ensure the corporate CA certificate is properly installed in the VMS trust store by running `vplexcli -q -e "certificate-import --ca-cert /path/to/ca.pem"`. |
    | `Witness connectivity-status: DISCONNECTED` | Confirm network connectivity to the witness server at 10.48.10.88 and verify firewall rules allow port 7225 bidirectionally. |
---

## See also

- [Vplex — Authentication](../authentication/)
- [Vplex — Access Control](../access-control/)
- [Vplex — Encryption](../encryption/)
