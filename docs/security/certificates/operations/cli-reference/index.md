---
tags:
  - operations
  - security
description: "Windows certificate operations use certutil for verification, revocation, and store management. Linux operations rely on openssl for inspection..."
---
# Certificates CLI Reference

<div class="kb-summary">
Windows certificate operations use `certutil` for verification, revocation, and store management. Linux operations rely on `openssl` for inspection, verification, and TLS connectivity testing.
</div>

 PowerShell provides `Get-ChildItem Cert:\` for the Windows certificate store and `Test-Certificate` for chain validation.

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Tool Selection by Task

```d2
direction: right

q: "What do you\nneed to do?" {shape: diamond}
a: "openssl x509 -text" {shape: rectangle}
b: "Compare public keys\nopenssl x509, openssl pkey" {shape: rectangle}
c: "openssl s_client" {shape: rectangle}
e: "openssl verify" {shape: rectangle}
f: "certutil or\nGet-ChildItem Cert:" {shape: rectangle}
g: "openssl req -new" {shape: rectangle}

q -> a: "read a certificate"
q -> b: "match a key to a certificate"
q -> c: "test a live server"
q -> e: "check the chain"
q -> f: "use the Windows store"
q -> g: "create a request"
```

---

## openssl — Inspection

Inspect certificates, keys, and chains before deploying or renewing.

```bash
# View all certificate fields
openssl x509 -in cert.pem -noout -text

# Show subject, issuer, and expiry only
openssl x509 -in cert.pem -noout -subject -issuer -dates

# Show SANs (Subject Alternative Names)
openssl x509 -in cert.pem -noout -text | grep -A1 "Subject Alternative"

# Compute SHA-1 thumbprint
openssl x509 -in cert.pem -noout -fingerprint -sha1

# Compute SHA-256 fingerprint
openssl x509 -in cert.pem -noout -fingerprint -sha256

# Inspect a PKCS#12 bundle
openssl pkcs12 -info -in cert.p12 -noout

# View a CSR
openssl req -in request.csr -noout -text
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `no start line:PEM routines:PEM_read_bio:no start line:../crypto/pem/pem_lib.c` | Convert the certificate to PEM format using `openssl x509 -inform DER -in cert.der -out cert.pem`, then retry with the PEM file. |

---

## openssl — Verification

```bash
# Verify certificate matches the private key (compares the public keys)
A=$(openssl x509 -in cert.pem -noout -pubkey) && B=$(openssl pkey -in key.pem -pubout) \
  && [ -n "$A" ] && [ "$A" = "$B" ] && echo "MATCH" \
  || echo "NOT CONFIRMED: the key and certificate don't match, or a file can't be read" >&2

# Verify certificate against a CA bundle
openssl verify -CAfile ca-bundle.pem cert.pem

# Verify full chain (intermediate + root)
openssl verify -CAfile root.pem -untrusted intermediate.pem cert.pem

# Check days until expiry
openssl x509 -enddate -noout -in cert.pem |   awk -F= '{print $2}' | xargs -I{} date -d "{}" +%s |   awk -v now=$(date +%s) '{print int(($1-now)/86400)" days remaining"}'
```

---

## openssl — TLS Testing

```bash
# Test TLS handshake and show server certificate
openssl s_client -connect <host>:443 -servername <host>

# Check specific TLS version support
openssl s_client -connect <host>:443 -tls1_2
openssl s_client -connect <host>:443 -tls1_3

# Show full certificate chain from a live endpoint
openssl s_client -connect <host>:443 -servername <host> 2>/dev/null |   openssl x509 -noout -text

# Test LDAPS
openssl s_client -connect <ldap_host>:636

# Test SMTPS
openssl s_client -connect <smtp_host>:465 -servername <smtp_host>
# Port 587 starts unencrypted, so it needs STARTTLS
openssl s_client -connect <smtp_host>:587 -servername <smtp_host> -starttls smtp
```

---

## certutil — Windows

```bash
# Verify a certificate file
certutil -verify cert.pem

# Display certificate detail
certutil -dump cert.pem

# Check revocation (CRL/OCSP)
certutil -verify -urlfetch cert.pem

# Add a certificate to the Trusted Root store
certutil -addstore Root ca.crt

# Remove a certificate from the store by thumbprint
certutil -delstore My <thumbprint>

# List all certs in the Personal store
certutil -store My
```

---

## PowerShell — Windows Certificate Store

```powershell
# List all certs in the Personal (My) store
Get-ChildItem Cert:\LocalMachine\My | Select Subject, Thumbprint, NotAfter

# Find certificates expiring within 30 days
$cutoff = (Get-Date).AddDays(30)
Get-ChildItem Cert:\LocalMachine\My | Where-Object { $_.NotAfter -lt $cutoff }

# Find by thumbprint
Get-ChildItem Cert:\LocalMachine\My | Where-Object { $_.Thumbprint -eq "<thumbprint>" }

# Validate certificate chain
Get-ChildItem Cert:\LocalMachine\My | Test-Certificate

# Export certificate to PEM
$cert = Get-ChildItem Cert:\LocalMachine\My | Where-Object { $_.Subject -like "*<cn>*" }
[System.IO.File]::WriteAllBytes("C:\cert.cer", $cert.Export([System.Security.Cryptography.X509Certificates.X509ContentType]::Cert))
```

---

## Key & CSR Generation

```bash
# Generate a 2048-bit RSA private key
openssl genrsa -out key.pem 2048

# Generate a 4096-bit RSA key
openssl genrsa -out key.pem 4096

# Generate an EC key (P-256)
openssl ecparam -name prime256v1 -genkey -noout -out ec-key.pem

# Create a CSR from an existing key
openssl req -new -key key.pem -out request.csr   -subj "/CN=<common_name>/O=<org>/C=<country>"

# Create a CSR with SANs (using a config file)
openssl req -new -key key.pem -out request.csr -config <(cat <<EOF
[req]
distinguished_name = dn
req_extensions = v3_req
prompt = no
[dn]
CN = <common_name>
[v3_req]
subjectAltName = DNS:<san1>,DNS:<san2>
EOF
)
```

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

## See also

- [Certificates — Procedures](../procedures/)
- [Certificates — Health Checks](../health-checks/)
- [Certificates — Scripts](../scripts/)
- [Certificates — Backup and Restore](../backup-restore/)
- [Certificates — Install and Upgrade](../install-upgrade/)
- [Certificates — Common Issues](../../troubleshooting/common-issues/)
