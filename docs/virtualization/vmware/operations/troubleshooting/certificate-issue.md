---
tags:
  - operations
  - troubleshooting
search:
  boost: 1.5
description: "Diagnosing and resolving certificate errors across the VMware platform — VCSA certificate expiry, ESXi thumbprint mismatches, NSX certificate chains, and..."
---
# Certificate Issues

<div class="kb-summary">
Diagnosing and resolving certificate errors across the VMware platform — VCSA certificate expiry, ESXi thumbprint mismatches, NSX certificate chains, and Aria certificate rotation.

*Applies to: vSphere 7.x / 8.x*
</div>

---

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
quick_diagnosis: "Quick Diagnosis" {shape: rectangle}
browser_certificate_warning_on_vcent: "Browser Certificate Warning on vCenter Login" {shape: rectangle}
login_failure_after_certificate_rene: "Login Failure After Certificate Renewal" {shape: rectangle}
product_integration_broken_after_cer: "Product Integration Broken After Certificate Change" {shape: rectangle}
nsx_certificate_thumbprint_mismatch: "NSX Certificate Thumbprint Mismatch" {shape: rectangle}
esxi_host_certificate_issues: "ESXi Host Certificate Issues" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> quick_diagnosis: investigate
symptom -> browser_certificate_warning_on_vcent: investigate
symptom -> login_failure_after_certificate_rene: investigate
symptom -> product_integration_broken_after_cer: investigate
symptom -> nsx_certificate_thumbprint_mismatch: investigate
symptom -> esxi_host_certificate_issues: investigate
quick_diagnosis -> resolution
browser_certificate_warning_on_vcent -> resolution
login_failure_after_certificate_rene -> resolution
product_integration_broken_after_cer -> resolution
nsx_certificate_thumbprint_mismatch -> resolution
esxi_host_certificate_issues -> resolution
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Quick Diagnosis

```bash
# Check vCenter certificate expiry (run from VCSA shell)
for store in MACHINE_SSL_CERT VMCA_ROOT data-encipherment; do
  echo "=== $store ==="
  /usr/lib/vmware-vmafd/bin/vecs-cli entry list --store $store --text | grep -E "Subject:|Not After"
done

# Check current Machine SSL cert expiry via OpenSSL
openssl s_client -connect <vcenter-fqdn>:443 -showcerts </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -dates
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Connection refused` | Verify vCenter is running and accessible on port 443 by testing with `curl --cacert "$CA" https://<vcenter-fqdn>` first. |

---

## Browser Certificate Warning on vCenter Login

**Symptom:** Browser shows `NET::ERR_CERT_AUTHORITY_INVALID` or an untrusted certificate warning when opening the vCenter FQDN.

**Likely cause:** Machine SSL certificate is self-signed, expired, or the CA is not trusted by the browser.

**Step 1 — Check expiry:**

```bash
openssl s_client -connect <vcenter-fqdn>:443 -showcerts </dev/null 2>/dev/null \
  | openssl x509 -noout -dates
```

**Step 2 — Renew via VAMI if expired:**

1. Browse to `https://<vcenter-fqdn>:5480`
2. Go to **Certificate Management**
3. Under Machine SSL Certificate, click **Renew** (VMCA-signed certs) or **Import and Replace** (custom CA)

**Step 3 — If using custom CA**, push the trusted root to client browsers via GPO or add to the OS trust store.

---

## Login Failure After Certificate Renewal

Renewing the Machine SSL cert can break SSO if the STS (Security Token Service) certificate is also expired or not updated.

```bash
# Check STS signing certificate expiry
/usr/lib/vmware-vmafd/bin/vecs-cli entry list --store TRUSTED_ROOTS --text | grep "Not After"

# Restart all vCenter services after cert changes
service-control --stop --all && service-control --start --all
```

**If the STS signing certificate has expired:**

1. Take a powered-off snapshot of vCenter, or make sure you have a good backup. If you use Enhanced Linked Mode, do this for **every** linked vCenter at the same time.
2. Download **vCert** from [Broadcom KB 385107](https://knowledge.broadcom.com/external/article/385107) and copy it to vCenter.
3. Sign in to vCenter over SSH as root and run it.
4. Use its menu to check the certificates, then replace the STS signing certificate.
5. Restart the services when vCert asks, then test a sign-in.

See [Certificate Chain](../../../internals/certificate-chain/) for how the certificates fit together.

---

## Product Integration Broken After Certificate Change

**Affected integrations:** Aria Operations, Aria Ops for Logs, Veeam, SRM, NSX, Horizon.

When the Machine SSL cert is replaced, products registered against the old thumbprint will fail.

**Step 1 — Get current cert thumbprint:**

```bash
openssl s_client -connect <vcenter-fqdn>:443 </dev/null 2>/dev/null \
  | openssl x509 -fingerprint -sha256 -noout
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `unable to load certificate` | The server is not responding with a valid SSL certificate; check that vCenter is running and accessible with `curl -v --cacert "$CA" https://<vcenter-fqdn>`. |

**Step 2 — Re-register or accept the new certificate in each product:**

| Product | Where to update |
|---|---|
| Aria Operations | Admin → Solutions → Cloud Accounts → Edit vCenter → Accept new certificate |
| Veeam B&R | Managed Servers → vCenter → Rescan → accept new fingerprint |
| SRM | SRM plugin → re-pair sites → accept new certs on both sides |
| NSX | Infrastructure → vCenter Server → Actions → Resync |

---

## NSX Certificate Thumbprint Mismatch

```bash
# Check compute manager status via NSX API
GET /api/v1/fabric/compute-managers
# Look for connection_status — should be "UP"
```

If the thumbprint mismatch persists after resync:
1. Remove the compute manager from NSX Manager (Infrastructure → vCenter Server → Delete).
2. Re-add it — NSX will prompt to accept the new certificate.
3. Allow time for transport node re-sync before making any NSX fabric changes.

---

## ESXi Host Certificate Issues

ESXi host certificates can expire independently. An expired host cert causes vCenter warnings, breaks vSAN encryption, and can disrupt HA heartbeats.

```bash
# Check ESXi host cert expiry from the host CLI
openssl s_client -connect <esxi-fqdn>:443 </dev/null 2>/dev/null \
  | openssl x509 -noout -dates
```

**Renew from vCenter UI:**
- Select host → Configure → Certificate → Renew

**Bulk renewal via VCSA certificate-manager:**

```bash
# On VCSA — renew all host certificates (re-issues via VMCA)
/usr/lib/vmware-vmca/bin/certificate-manager
# Choose option 3 — Replace Machine SSL certificate with VMCA Certificate
# Or option 8 — Reset all certificates (use only in break-glass scenarios)
```

---

## Certificate Expiry Monitoring

Key lead times:

| Timeline | Action |
|---|---|
| 60 days out | Plan renewal, raise change ticket |
| 30 days out | Schedule maintenance window |
| 7 days out | Treat as P2 — renew immediately |
| Expired | Emergency procedure — services may already be failing |

```powershell
# PowerCLI — quick check on vCenter Machine SSL expiry
$certBytes = (Connect-VIServer -Server <vcenter-fqdn>).ExtensionData.Config.Certificate
$cert = [System.Security.Cryptography.X509Certificates.X509Certificate2]::new([byte[]]$certBytes)
$cert | Select Subject, NotBefore, NotAfter
```

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

## See also

- [Datastore Issues](datastore-inaccessible.md)
- [Host Disconnected / Not Responding](host-disconnected.md)
- [Known Issues and Fix Patterns](known-issues.md)
- [Virtualization Troubleshooting](index.md)
