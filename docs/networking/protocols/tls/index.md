---
title: TLS
tags:
  - networking
description: "TLS explained: how a secure connection starts, which versions to allow, server settings for nginx, Apache and HAProxy, and the first commands."
---

# TLS

<div class="kb-summary">
TLS encrypts a connection and proves that you've reached the right server. Allow versions 1.2 and 1.3, send the complete certificate chain, and renew certificates automatically.

*Applies to: TLS 1.2 and 1.3 · OpenSSL 3 · nginx · Apache 2.4 · HAProxy*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="certificates/"><strong>Certificates</strong><span>Contents, requests, formats and key sizes.</span></a>
<a class="kb-card" href="chains/"><strong>Chains</strong><span>From the server to a trusted root.</span></a>
<a class="kb-card" href="expiration/"><strong>Expiration</strong><span>The new short lifetimes, alarms, renewal.</span></a>
<a class="kb-card" href="ciphers/"><strong>Cipher suites</strong><span>What to allow, and server settings.</span></a>
<a class="kb-card" href="validation/"><strong>Validation</strong><span>Check a server or a certificate file.</span></a>
<a class="kb-card" href="troubleshooting/"><strong>Troubleshooting</strong><span>Find the reason for a failed connection.</span></a>
</div>

## In one picture

```d2
shape: sequence_diagram

c: "Client"
s: "Server"

c -> s: "Hello, I want www.example.com (SNI). I can do these versions and ciphers"
s -> c: "TLS 1.3, this cipher"
s -> c: "My certificate and the intermediate"
c -> c: "Name right? Date right? Do I trust the CA?"
c -> s: "Finished"
c -> s: "Encrypted data" {style.bold: true}
s -> c: "Encrypted data" {style.bold: true}
```


## Versions

| Version | Judgement |
|---|---|
| SSL 2 and 3 | Broken. Never |
| TLS 1.0 and 1.1 | Officially retired in 2021 (RFC 8996). Turn them off |
| TLS 1.2 | Good with modern ciphers |
| TLS 1.3 | Best. Faster, and without unsafe options |

## What TLS doesn't do

- It doesn't say that a website is **honest**, only that it belongs to the name in the address.
- It doesn't check **who the user is**. For that, you need a sign-in or a client certificate (mTLS).
- It ends where it's decrypted. Behind a load balancer, the data is readable unless you encrypt that part too.

## First commands

```bash
# Version, cipher and result of the check
openssl s_client -connect www.example.com:443 -servername www.example.com -verify_hostname www.example.com -brief </dev/null

# Certificate: names, issuer, dates
openssl s_client -connect www.example.com:443 -servername www.example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
```

Always give `-servername`. Without it, a server with several websites may show you the wrong certificate.

## Two changes to know about

- **Shorter lifetimes.** New public certificates are valid for at most 200 days, 100 from March 2027, and 47 from March 2029. See [Expiration](expiration/index.md).
- **Public certificates are only for servers.** Public CAs are removing the use as a client certificate. Let's Encrypt already did in 2026. For mTLS, use your own CA.

## Sources

- [RFC 8446: TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446)
- [RFC 8996: TLS 1.0 and 1.1 are retired](https://www.rfc-editor.org/rfc/rfc8996)
- [Let's Encrypt: End of client certificates](https://letsencrypt.org/2025/05/14/ending-tls-client-authentication/)
