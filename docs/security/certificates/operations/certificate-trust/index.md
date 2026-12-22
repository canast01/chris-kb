---
tags:
  - operations
  - security
description: "Adding CA certificates to OS and application trust stores so that TLS connections to internal services succeed. Covers Linux (RHEL, Ubuntu/Debian)..."
---
# Certificate Trust Store Management

<div class="kb-summary">
Adding CA certificates to OS and application trust stores so that TLS connections to internal services succeed. Covers Linux (RHEL, Ubuntu/Debian), Windows (machine store and GPO), Java keystores, and verification commands.
</div>

```d2
direction: down

ubuntu_debian: "Ubuntu / Debian" {shape: rectangle}
rhel_rocky_almalinux: "RHEL / Rocky / AlmaLinux" {shape: rectangle}
windows_local_machine_store: "Windows — Local Machine Store" {shape: rectangle}
windows_gpo_domain_distribution: "Windows — GPO (Domain Distribution)" {shape: rectangle}
java_keystore: "Java Keystore" {shape: rectangle}
verification_commands: "Verification Commands" {shape: rectangle}

ubuntu_debian -> rhel_rocky_almalinux: uses
rhel_rocky_almalinux -> windows_local_machine_store: uses
windows_local_machine_store -> windows_gpo_domain_distribution: uses
windows_gpo_domain_distribution -> java_keystore: uses
java_keystore -> verification_commands: uses
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Ubuntu / Debian

```bash
cp internal-ca.crt /usr/local/share/ca-certificates/internal-ca.crt
update-ca-certificates
# Verify
openssl verify -CAfile /etc/ssl/certs/ca-certificates.crt server.crt
```

## RHEL / Rocky / AlmaLinux

```bash
cp internal-ca.crt /etc/pki/ca-trust/source/anchors/internal-ca.crt
update-ca-trust extract
# Verify
trust list | grep "internal-ca"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `trust list | grep "internal-ca"` returns no results | Confirm the certificate was successfully copied to /etc/pki/ca-trust/source/anchors/ and that update-ca-trust extract completed without errors. |

## Windows — Local Machine Store

```powershell
# Import CA cert to Trusted Root CA store on a single machine
certutil -addstore "Root" internal-ca.crt

# Verify
certutil -viewstore -enterprise Root | findstr "Corp"
```

## Windows — GPO (Domain Distribution)

1. Open **Group Policy Management** and create or edit a GPO linked to the domain.
2. Navigate to: `Computer Configuration → Windows Settings → Security Settings → Public Key Policies → Trusted Root Certification Authorities`
3. Right-click → **Import** → select the CA certificate file.
4. Apply the GPO and run `gpupdate /force` on a test machine.
5. Verify: open `certlm.msc` → Trusted Root Certification Authorities → check the CA appears.

This distributes the Root CA certificate to all domain-joined machines automatically at next Group Policy refresh.

## Java Keystore

```bash
# Import CA cert into JVM trust store
keytool -import \
  -alias internal-ca \
  -file internal-ca.crt \
  -keystore $JAVA_HOME/lib/security/cacerts \
  -storepass changeit \
  -noprompt

# Verify
keytool -list -keystore $JAVA_HOME/lib/security/cacerts -storepass changeit | grep internal-ca
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `keytool error: java.lang.Exception: Certificate already exists with alias <internal-ca>` | Compare both certificates' SHA-256 fingerprints first. If this is a new CA, import it under a **new** alias. Keep the old one until nothing uses it. |

---

## Verification Commands

### openssl Chain Verification

```bash
# Full chain verification
openssl verify -CAfile /etc/ssl/certs/ca-certificates.crt server.crt

# Verify chain from a specific CA file
openssl verify -CAfile internal-ca.crt -untrusted intermediate.crt server.crt

# Inspect certificate details
openssl x509 -in server.crt -noout -text | grep -E "Subject:|Issuer:|Not After|Not Before|DNS:"

# Check certificate fingerprint (compare with expected)
openssl x509 -in server.crt -noout -fingerprint -sha256

# Test live TLS trust from the OS
openssl s_client -connect <hostname>:443 -CAfile /etc/ssl/certs/ca-certificates.crt </dev/null 2>&1 | grep -E "Verify return|Certificate chain"
```

### TLS Debug

```bash
# Full TLS handshake trace
openssl s_client -connect <host>:443 -showcerts </dev/null

# Check what CA signed the certificate
openssl s_client -connect <host>:443 -servername <host> </dev/null 2>/dev/null | openssl x509 -noout -issuer

# curl verbose TLS debug
curl -v --cacert /path/to/internal-ca.crt https://<host>/endpoint

# Python — test with custom CA
REQUESTS_CA_BUNDLE=/path/to/internal-ca.crt python3 -c "import requests; print(requests.get('https://<host>').status_code)"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate in certificate chain` | **Stop. Don't skip the certificate check.** Get the CA certificate that signed the server certificate and pass it with `--cacert`. |

### Bulk Expiry Check

```bash
# Check expiry of a file
openssl x509 -in server.crt -noout -enddate

# Check expiry on a live endpoint
echo | openssl s_client -connect <host>:443 -servername <host> 2>/dev/null | openssl x509 -noout -enddate

# Bulk check for certs expiring within 30 days
for cert in /etc/ssl/certs/*.crt; do
  expiry=$(openssl x509 -in "$cert" -noout -enddate 2>/dev/null | cut -d= -f2)
  if openssl x509 -in "$cert" -noout -checkend 2592000 2>/dev/null; then :
  else echo "EXPIRING: $cert — $expiry"; fi
done
```

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

## See also

- [Certificates — Procedures](../procedures/)
- [Certificates — Health Checks](../health-checks/)
- [Certificates — CLI Reference](../cli-reference/)
- [Certificates — Scripts](../scripts/)
- [Certificates — Backup and Restore](../backup-restore/)
- [Certificates — Install and Upgrade](../install-upgrade/)
- [Certificates — Common Issues](../../troubleshooting/common-issues/)
