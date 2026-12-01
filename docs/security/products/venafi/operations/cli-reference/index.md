---
tags:
  - operations
  - security
description: "Venafi is managed via the vcert CLI (Trust Protection Platform and Venafi as a Service), the TPP REST API, and PowerShell cmdlets. The vcert CLI is the..."
---
# Venafi CLI Reference

<div class="kb-summary">
Venafi is managed via the `vcert` CLI (Trust Protection Platform and Venafi as a Service), the TPP REST API, and PowerShell cmdlets. The `vcert` CLI is the primary tool for certificate request, renewal, and retrieval automation.

*Applies to: Venafi TLS Protect*
</div>

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## vcert CLI Workflow

```d2
direction: right

auth: "vcert getcred\n(authenticate to TPP or VaaS" {shape: rectangle}
action: "Operation" {shape: rectangle}
enroll: "vcert enroll\n--zone policy-folder --cn hostname" {shape: rectangle}
renew: "vcert renew\n--thumbprint or --id cert-DN" {shape: rectangle}
retrieve: "vcert retrieve\n--id cert-DN --format pkcs12" {shape: rectangle}
certFiles: "cert.pem + key.pem\n+ chain.pem on disk" {shape: rectangle}
deploy: "Deploy to target service\n(nginx / IIS / F5 / etc." {shape: rectangle}

auth -> action
action -> enroll
action -> renew
action -> retrieve
enroll -> certFiles
renew -> certFiles
retrieve -> certFiles
certFiles -> deploy
```

---

## vcert CLI — Authentication

Get a token with only the access it needs, and store it in a password vault. Don't type passwords or tokens in commands: other users may be able to see them. `vcert` can read them from these settings instead:

```bash
# Example: your password vault sets VCERT_TOKEN for this job only
export VCERT_URL="https://<server>"
export VCERT_TRUST_BUNDLE="<ca-file>"   # only needed for a private CA
: "${VCERT_TOKEN:?get a token from your password vault}"

vcert enroll -h
```

```text title="Expected output"
Output varies. See: https://github.com/Venafi/vcert/blob/master/README-CLI-PLATFORM.md
```

`--tpp-user` and `--tpp-password` are **deprecated**. Revoke a token as soon as it's no longer needed. See the [vcert guide](https://github.com/Venafi/vcert/blob/master/README-CLI-PLATFORM.md).

---

## Certificate Requests

```bash
# Request a certificate (TPP)
vcert enroll --platform tpp --url https://<tpp_fqdn>/vedsdk   -t <token>   --zone "\VED\Policy\Certificates\<policy_folder>"   --cn <common_name>   --san-dns <san1> --san-dns <san2>   --key-type rsa --key-size 2048   --cert-file cert.pem --key-file key.pem --chain-file chain.pem

# Request a certificate (VaaS)
vcert enroll --platform vaas --apiKey <key>   --zone "<application>\<issuing_template>"   --cn <common_name>   --cert-file cert.pem --key-file key.pem
```


```text title="Expected output"
Successfully enrolled certificate.
Certificate: cert.pem
Private Key: key.pem
Chain: chain.pem
Request ID: 550e8400-e29b-41d4-a716-446655440000
Status: ISSUED
Common Name: example.com
Subject Alternative Names: www.example.com, api.example.com
Key Algorithm: RSA
Key Size: 2048
Thumbprint: a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: failed to authenticate to TPP server: invalid token` | Verify the token is valid and has not expired by checking TPP token management settings. |
    | `Error: certificate request failed: policy path not found` | Confirm the zone path exists in TPP and matches the exact folder structure with correct escaping (e.g., `\\VED\\Policy\\Certificates\\<policy_folder>`). |
    | `Error: failed to write certificate file: permission denied` | Ensure the user running vcert has write permissions to the target directory where cert.pem, key.pem, and chain.pem will be created. |
---

## Certificate Renewal

```bash
# Renew a certificate by thumbprint
vcert renew --platform tpp --url https://<tpp_fqdn>/vedsdk   -t <token>   --thumbprint <sha1_thumbprint>   --cert-file renewed.pem --key-file renewed-key.pem

# Renew by certificate DN (TPP path)
vcert renew --platform tpp --url https://<tpp_fqdn>/vedsdk   -t <token>   --id "\VED\Policy\Certificates\<policy_folder>\<cn>"   --cert-file renewed.pem
```


```text title="Expected output"
Renewing certificate...
Successfully renewed certificate
Certificate saved to: renewed.pem
Private key saved to: renewed-key.pem
Renewal completed at: 2024-01-15T14:32:18Z
Certificate details:
  Subject: CN=app.example.com,O=Acme Corp,C=US
  Issuer: CN=Venafi Test CA,O=Venafi,C=US
  Valid from: 2024-01-15 to 2025-01-15
  Thumbprint: a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: invalid thumbprint format` | Ensure the thumbprint is a valid SHA-1 hash (40 hexadecimal characters) without spaces or special characters. |
    | `Error: authentication failed: invalid token` | Verify the token is current and has not expired by checking TPP token validity or regenerating a new authentication token. |
    | `Error: certificate not found at specified DN path` | Confirm the DN path exists in TPP by navigating to the policy folder in the Venafi console and verifying the exact certificate path. |
---

## Certificate Retrieval

Use `vcert pickup` to get a certificate, and run `vcert pickup -h` to see the options. If it includes a private key, let `vcert` ask for the password, or read it from a protected file. Protect the file until you can delete it safely. See the [vcert guide](https://github.com/Venafi/vcert/blob/master/README-CLI-PLATFORM.md).

---

## TPP REST API

The TPP REST API base URL is `https://<tpp_fqdn>/vedsdk`.

Use the API guide for your exact version. `vcert` sends the token as `Authorization: Bearer <token>`. Don't put passwords in commands, and **keep certificate checks on**. For a tested read-only example, see [Scripts](../../operations/scripts/).

---

## Certificate Inspection (openssl)

```bash
# Verify a retrieved certificate
openssl x509 -in cert.pem -noout -text | grep -E "Subject:|Issuer:|Not After"

# Check certificate matches the private key
A=$(openssl x509 -in cert.pem -noout -pubkey) && B=$(openssl pkey -in key.pem -pubout) \
  && [ -n "$A" ] && [ "$A" = "$B" ] && echo "MATCH" \
  || echo "NOT CONFIRMED: the key and certificate don't match, or a file can't be read" >&2

# Verify certificate chain
openssl verify -CAfile chain.pem cert.pem

# Test TLS with the certificate
openssl s_client -connect <host>:443 -servername <host>
```


```text title="Expected output"
Subject: CN = example.acme.com, O = ACME Corporation, C = US
Issuer: CN = DigiCert Global CA G2, O = DigiCert Inc, C = US
Not After : Dec 15 10:30:45 2025 GMT
MATCH
cert.pem: OK
depth=0 self signed certificate
verify return:1
---
Certificate chain
 0 s:CN = example.acme.com, O = ACME Corporation, C = US
   i:CN = DigiCert Global CA G2, O = DigiCert Inc, C = US
-----BEGIN CERTIFICATE-----
MIIFWTCCBEGgAwIBAgIQD8CSqAc+TEwrlXuwMlqWDDANBgkqhkiG9w0BAQsFADB
...
-----END CERTIFICATE-----
subject=CN = example.acme.com, O = ACME Corporation, C = US
issuer=CN = DigiCert Global CA G2, O = DigiCert Inc, C = US
---
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `unable to load certificate` | Verify the certificate file path is correct and the file contains valid PEM-formatted data. |
    | `unable to load Private Key` | Ensure the private key file exists, is readable, and matches the certificate's key pair. |
    | `error 20 at 0 depth lookup: unable to get local issuer certificate` | Add the complete certificate chain (intermediate and root CA) to the chain.pem file in the correct order. |
---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

## See also

- [Venafi — Procedures](../procedures/)
- [Venafi — Health Checks](../health-checks/)
- [Venafi — Scripts](../scripts/)
- [Venafi — Backup and Restore](../backup-restore/)
- [Venafi — Install and Upgrade](../install-upgrade/)
- [Venafi — Common Issues](../../troubleshooting/common-issues/)
