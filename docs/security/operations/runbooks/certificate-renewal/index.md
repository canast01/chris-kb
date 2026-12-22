---
tags:
  - operations
  - security
description: "| Field | Value | |---|---| | Risk | Medium | | Approval | Standard change for planned renewals; emergency change if < 7 days to expiry | | Estimated time..."
---
# Certificate Renewal Runbook

<div class="kb-summary">
| Field | Value | |---|---| | Risk | Medium | | Approval | Standard change for planned renewals; emergency change if < 7 days to expiry | | Estimated time | 30–60 minutes | | Impact | Brief service interruption during hot-swap (seconds); expired cert causes full outage |
</div>

| Field | Value |
|---|---|
| Risk | Medium |
| Approval | Standard change for planned renewals; emergency change if < 7 days to expiry |
| Estimated time | 30–60 minutes |
| Impact | Brief service interruption during hot-swap (seconds); expired cert causes full outage |

```d2
direction: down

renewal_timeline: "Renewal Timeline" {shape: rectangle}
step_2_generate_private_key_and_csr: "Step 2 — Generate Private Key and CSR" {shape: rectangle}
step_3_submit_to_ca: "Step 3 — Submit to CA" {shape: rectangle}
step_4_install_certificate: "Step 4 — Install Certificate" {shape: rectangle}
step_5_postrenewal_validation: "Step 5 — Post-Renewal Validation" {shape: rectangle}
rollback: "Rollback" {shape: rectangle}

renewal_timeline -> step_2_generate_private_key_and_csr: uses
step_2_generate_private_key_and_csr -> step_3_submit_to_ca: uses
step_3_submit_to_ca -> step_4_install_certificate: uses
step_4_install_certificate -> step_5_postrenewal_validation: uses
step_5_postrenewal_validation -> rollback: uses
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Renewal Timeline

**Capture:** CN, SANs, issuing CA, expiry date, key algorithm.

## Step 2 — Generate Private Key and CSR

```bash
# RSA 2048 (minimum); prefer RSA 4096 or ECDSA P-256 for new certs
openssl req -new -newkey rsa:4096 -nodes \
    -keyout <hostname>.key \
    -out <hostname>.csr \
    -subj "/CN=<hostname>/O=<org>/C=GB"

# With SANs (required for modern browsers)
openssl req -new -newkey rsa:4096 -nodes \
    -keyout <hostname>.key \
    -out <hostname>.csr \
    -config <(cat /etc/ssl/openssl.cnf <(printf "\n[SAN]\nsubjectAltName=DNS:<hostname>,DNS:<alias>")) \
    -reqexts SAN
```

## Step 3 — Submit to CA

**Internal (ADCS):**
```powershell
# Submit CSR via PowerShell
certreq -submit -attrib "CertificateTemplate:<TemplateName>" <hostname>.csr <hostname>.cer
```

**Venafi:**
- Upload CSR in Aperture → Request Certificate → Paste CSR

**External / Let's Encrypt (ACME):**
```bash
certbot certonly --manual --preferred-challenges dns -d <hostname>
```

## Step 4 — Install Certificate

**Linux (nginx / apache):**
```bash
cp <hostname>.crt /etc/ssl/certs/<hostname>.crt
cp <hostname>.key /etc/ssl/private/<hostname>.key
cp <ca-chain>.pem /etc/ssl/certs/<ca-chain>.pem

# Test config before reload
nginx -t
systemctl reload nginx
```

**VMware vCenter:**
- vSphere Client → Administration → Certificate Management → Replace Certificate

**NetApp ONTAP:**
```bash
security certificate install -vserver <svm> -type server
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: A certificate of type 'server' already exists on this vserver` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

**Windows IIS:**
```powershell
Import-PfxCertificate -FilePath <cert.pfx> -CertStoreLocation Cert:\LocalMachine\My
# Then bind in IIS Manager → Site → Bindings → Edit → Select new cert
```

## Step 5 — Post-Renewal Validation

```bash
# Confirm new expiry date is live
echo | openssl s_client -connect <hostname>:443 -servername <hostname> 2>/dev/null \
    | openssl x509 -noout -dates

# Verify chain is valid
openssl verify -CAfile <ca-chain.pem> <hostname>.crt

# Test from client
curl -sv https://<hostname>/ 2>&1 | grep -i "SSL\|expire\|valid"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Get the CA certificate that signed the server certificate and pass it with `--cacert`. |

Expected: `notAfter` should show the new expiry date (typically 1–2 years out).

## Rollback

Keep the old certificate and key until the new cert is confirmed working:

```bash
# Restore old cert if new cert causes issues
cp <hostname>.crt.bak /etc/ssl/certs/<hostname>.crt
cp <hostname>.key.bak /etc/ssl/private/<hostname>.key
systemctl reload nginx
```

## Common Issues

| Issue | Check | Action |
|---|---|---|
| Certificate chain incomplete | Intermediate CA missing | Include full chain in cert file |
| CN / SAN mismatch | `openssl x509 -noout -text` | Reissue with correct SANs |
| Private key mismatch | Compare the public keys: `openssl x509 -in <cert> -noout -pubkey` and `openssl pkey -in <key> -pubout`. **Both must work**, and their output must match. | Find the right key. If it's lost, create a new key and CSR, then get a new certificate |
| Service still showing old cert | Service not reloaded | Reload / restart service; check if cert path is correct in config |
| Browser shows warning after install | Intermediate CA not installed | Append CA chain to cert file |

## Checklist

- [ ] Expiry date and service confirmed
- [ ] CN and SANs documented
- [ ] New private key and CSR generated
- [ ] CSR submitted to correct CA
- [ ] Signed cert and chain downloaded
- [ ] Old cert backed up
- [ ] New cert installed
- [ ] Service reloaded
- [ ] New expiry date confirmed via openssl
- [ ] Cert inventory updated (Venafi / spreadsheet)
- [ ] Ticket closed

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

## See also

- [Account Unlock](../account-unlock/)
- [Chris Kb — Overview](../)
