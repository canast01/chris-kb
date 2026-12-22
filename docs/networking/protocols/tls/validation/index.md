---
tags:
  - networking
description: "Use these commands to verify TLS configuration on servers, check certificate validity, diagnose handshake failures, and confirm correct chain presentation."
---
# TLS Validation

<div class="kb-summary">
Use these commands to verify TLS configuration on servers, check certificate validity, diagnose handshake failures, and confirm correct chain presentation.
</div>

```d2
direction: down

quick_validation_live_endpoint: "Quick Validation — Live Endpoint" {shape: rectangle}
certificate_validity_checks: "Certificate Validity Checks" {shape: rectangle}
chain_validation: "Chain Validation" {shape: rectangle}
protocol_and_cipher_checks: "Protocol and Cipher Checks" {shape: rectangle}
curl_validation: "curl Validation" {shape: rectangle}
validating_a_certificate_file: "Validating a Certificate File" {shape: rectangle}

quick_validation_live_endpoint -> certificate_validity_checks: uses
certificate_validity_checks -> chain_validation: uses
chain_validation -> protocol_and_cipher_checks: uses
protocol_and_cipher_checks -> curl_validation: uses
curl_validation -> validating_a_certificate_file: uses
```

## Quick Validation — Live Endpoint

```bash
# Full TLS handshake details
openssl s_client -connect <hostname>:443 -servername <hostname>

# Key fields to check in output:
# Verify return code: 0 (ok)     ← chain verified
# Protocol: TLSv1.3              ← protocol version
# Cipher: TLS_AES_256_GCM_SHA384 ← cipher negotiated
# depth=2 CN=Root CA             ← chain depth (0=server, 1=intermediate, 2=root)
```

## Certificate Validity Checks

```bash
# Expiry date
openssl s_client -connect <hostname>:443 </dev/null 2>/dev/null \
  | openssl x509 -noout -dates

# Subject and SANs (verify hostname coverage)
openssl s_client -connect <hostname>:443 </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -ext subjectAltName

# Issuer (confirm correct CA)
openssl s_client -connect <hostname>:443 </dev/null 2>/dev/null \
  | openssl x509 -noout -issuer

# Full certificate text
openssl s_client -connect <hostname>:443 </dev/null 2>/dev/null \
  | openssl x509 -noout -text
```

## Chain Validation

```bash
# Show the full chain presented
openssl s_client -connect <hostname>:443 -showcerts </dev/null 2>/dev/null \
  | openssl x509 -noout -text | grep -E "Subject:|Issuer:"

# Verify chain against a specific CA bundle
openssl s_client -connect <hostname>:443 \
  -CAfile /etc/ssl/certs/ca-certificates.crt \
  -verify_return_error

# Expected: Verify return code: 0 (ok)
```

## Protocol and Cipher Checks

```bash
# Force specific TLS version (test what the server accepts)
openssl s_client -connect <hostname>:443 -tls1_2
openssl s_client -connect <hostname>:443 -tls1_3

# Confirm TLS 1.0/1.1 is rejected (should fail)
openssl s_client -connect <hostname>:443 -tls1_1
# Expected: alert handshake failure

# Enumerate all ciphers (nmap)
nmap --script ssl-enum-ciphers -p 443 <hostname>
```

## curl Validation

```bash
# Standard HTTPS request (uses system CA trust)
curl -sv https://<hostname>/

# Specify CA bundle (useful for internal CA)
curl --cacert /path/to/internal-ca.pem https://<hostname>/

# Show only TLS details
curl -sv https://<hostname>/ 2>&1 | grep -E "SSL|TLS|certificate|expire|issuer"

# Ignore certificate errors (testing only — never production)
curl -k https://<hostname>/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (51) Unable to communicate securely with peer: requested domain name does not match the server's certificate` | **Stop. Don't skip the certificate check, even for testing.** You may have reached the wrong server. Check the address, DNS and certificate with the server's owner and the security team. If the name or certificate is wrong, have its owner fix it. |

## Validating a Certificate File

```bash
# Check cert file is valid PEM
openssl x509 -in cert.pem -noout -text

# Check private key matches certificate
A=$(openssl x509 -in cert.pem -noout -pubkey) && B=$(openssl pkey -in key.pem -pubout) \
  && [ -n "$A" ] && [ "$A" = "$B" ] && echo "MATCH" \
  || echo "NOT CONFIRMED: the key and certificate don't match, or a file can't be read" >&2

# Check CSR matches certificate
A=$(openssl req -in request.csr -noout -pubkey) && B=$(openssl x509 -in cert.pem -noout -pubkey) \
  && [ -n "$A" ] && [ "$A" = "$B" ] && echo "MATCH" \
  || echo "NOT CONFIRMED: the CSR and certificate don't match, or a file can't be read" >&2

# Verify cert against CA
openssl verify -CAfile ca.crt -untrusted intermediate.crt cert.pem
```

## OCSP / Revocation Check

```bash
# Get OCSP URL from certificate
openssl x509 -in cert.pem -noout -ocsp_uri

# Query OCSP responder
openssl ocsp -issuer intermediate.crt -cert cert.pem \
  -url <ocsp-url> -resp_text

# Expected: "cert.pem: good"
```

## Comprehensive Scan — testssl.sh

```bash
# Install
git clone https://github.com/drwetter/testssl.sh
cd testssl.sh

# Full scan
./testssl.sh <hostname>:443

# Key output sections:
# - Protocol support (TLS versions)
# - Cipher categories (forward secrecy, AEAD, weak ciphers)
# - Certificate (expiry, chain, SAN)
# - Vulnerabilities (POODLE, BEAST, ROBOT, SWEET32, etc.)
```

## Validation Checklist

| Check | Command | Pass |
|---|---|---|
| Verify return code 0 | `openssl s_client` | `Verify return code: 0 (ok)` |
| Protocol TLS 1.2+ | `openssl s_client` | `Protocol: TLSv1.2` or `TLSv1.3` |
| Hostname in SAN | `openssl x509 -ext subjectAltName` | Hostname listed |
| Cert not expired | `openssl x509 -dates` | `notAfter` in the future |
| Chain complete | depth 0, 1, 2 in s_client | `depth=2` shows root |
| Key matches cert | `md5sum` comparison | Both hashes identical |
| TLS 1.0/1.1 rejected | `openssl s_client -tls1_1` | Connection fails |

## Common Errors

| Error | Meaning | Fix |
|---|---|---|
| `certificate has expired` | Past `notAfter` | Renew and deploy certificate |
| `certificate verify failed` | Chain untrusted | Install CA cert; check chain bundle |
| `hostname mismatch` | CN/SAN doesn't match | Reissue cert with correct SAN |
| `handshake failure` | No common cipher/protocol | Adjust cipher list or TLS version config |
| `key values mismatch` | Key and cert don't match | Use the key that was generated with this cert's CSR |
