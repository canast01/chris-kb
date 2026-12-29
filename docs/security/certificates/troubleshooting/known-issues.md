---
tags:
  - security
  - troubleshooting
search:
  boost: 1.5
description: "What certificate error codes mean: OpenSSL, AD CS and Windows, browsers and Let's Encrypt, with the fix for each."
---
# Certificates / PKI — Known Issues and Error Codes

<div class="kb-summary">
Look up an error code, and see what it means and what to do.

*Applies to: OpenSSL 3, AD CS on Windows Server, common browsers, and Let's Encrypt*
</div>

```d2
direction: right
c: "Error code"
o: "OpenSSL"
w: "Windows, AD CS"
b: "Browser"
l: "Let's Encrypt"
c -> o
c -> w
c -> b
c -> l
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** none, to read. To fix it, administrator of the server or the CA
- **Changes:** see the page behind each link
- **Names:** replace anything in `<angle_brackets>` with your own value

## OpenSSL Errors

We made the errors marked with ✓ with test certificates.

| Error | What it means | What to do |
|---|---|---|
| 10 `certificate has expired` | It ended, or the clock is wrong | [Renew](common-issues/index.md#the-certificate-has-ended) |
| 12 `CRL has expired` | The CRL is too old | [New CRL](common-issues/index.md#everything-fails-at-once) |
| 18 `self-signed certificate` ✓ | Not from a CA | Get a real certificate |
| 19 `self-signed certificate in certificate chain` | You don't have this root | [Trust stores](../operations/certificate-trust/index.md) |
| 20 `unable to get local issuer certificate` ✓ | The intermediate is missing, or you don't have the root | [Intermediate](common-issues/index.md#the-intermediate-is-missing) |
| 23 `certificate revoked` ✓ | It's on the CRL | Ask why. Then get a new one |
| 62 `hostname mismatch` ✓ | The name isn't in the certificate | [Name](common-issues/index.md#the-name-is-wrong) |
| `tlsv1 alert protocol version` ✓ | The client and the server have no common TLS version | [TLS versions](../security/encryption/index.md#tls-versions) |

`curl` says `(60) SSL certificate problem`, with the same text behind it.

## AD CS and Windows Errors

| Code | What it means | What to do |
|---|---|---|
| `0x80094800` | [The CA doesn't offer this template](https://learn.microsoft.com/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/ca-cant-use-certificate-template) | Offer it. Check that the CA can read the template |
| `0x80094012` | No permission for this template | *Read* and *Enroll* for the right account |
| `0x800706BA` | The CA can't be reached (RPC) | [Ports](../architecture/ports.md), or the CA is off |
| `0x80092013` | The revocation server can't be reached | [Revocation](common-issues/index.md#the-revocation-check-fails) |
| `0x80092012` | It couldn't check the revocation | The same. Mostly there's no good CRL link |
| `0x800B0109` | The root isn't trusted | [Trust stores](../operations/certificate-trust/index.md) |
| `0x800B0101` | It ended, or isn't valid yet | [Date](common-issues/index.md#the-certificate-has-ended) |
| `0x800B010F` | The name doesn't fit | [Name](common-issues/index.md#the-name-is-wrong) |
| `0x80090016` | [The key can't be found](https://learn.microsoft.com/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/cs-cant-start-computer) | HSM, or the link between the key and the certificate |

Windows explains a code that isn't here:

```powershell
certutil -error 0x80094800
```

## Browser Errors

| Chrome and Edge | Firefox | What it means |
|---|---|---|
| `ERR_CERT_DATE_INVALID` | `SEC_ERROR_EXPIRED_CERTIFICATE` | It ended, or the clock is wrong |
| `ERR_CERT_AUTHORITY_INVALID` | `SEC_ERROR_UNKNOWN_ISSUER` | Not trusted, or no intermediate |
| `ERR_CERT_COMMON_NAME_INVALID` | `SSL_ERROR_BAD_CERT_DOMAIN` | The name isn't in the SAN |
| `ERR_CERT_REVOKED` | `SEC_ERROR_REVOKED_CERTIFICATE` | Revoked |
| `ERR_SSL_PROTOCOL_ERROR` | `SSL_ERROR_RX_RECORD_TOO_LONG` | The port mostly answers with normal HTTP, not TLS |

## Let's Encrypt

These [limits](https://letsencrypt.org/docs/rate-limits) are the ones that people reach most:

| Limit | How many | When is there room again? |
|---|---|---|
| The same set of names | 5 in 7 days | One each 34 hours |
| Certificates for one domain | 50 in 7 days | One each 202 minutes |
| New orders for one account | 300 in 3 hours | Slowly, all the time |

- **You don't have to wait a full week.** Room comes back bit by bit.
- A renewal that uses *ARI* doesn't count. Certbot 4.1 and newer can do that.
- Always test with `--dry-run`. Revoking a certificate doesn't give room back.

## Changes That Surprise People

| Since | What stopped working |
|---|---|
| February 2025 | Windows sign-in with certificates without a [strong link](../security/authentication/index.md#sign-in-to-windows-with-a-certificate) |
| August 2025 | OCSP checks for Let's Encrypt |
| July 2026 | Let's Encrypt certificates used to **sign in** as a client |

All dates: [Limits and dates](../release-notes.md).

## See also

- [Common issues](common-issues/index.md)
- [Diagnostics](diagnostics/index.md)
- [Venafi errors](../../products/venafi/troubleshooting/known-issues.md)
