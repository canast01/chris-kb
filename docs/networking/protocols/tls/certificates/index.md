---
tags:
  - networking
description: "TLS certificates explained: contents, public or internal CA, key types, a certificate request with OpenSSL, file formats, and safe handling of keys."
---
# TLS Certificates

<div class="kb-summary">
A certificate connects a name with a public key, and a CA signs it. Clients only look at the names in the field Subject Alternative Name (SAN). The common name (CN) no longer counts.

*Applies to: X.509 certificates for servers · OpenSSL 3*
</div>

```d2
direction: right

k: "1. Private key\nstays on the server"
r: "2. Request (CSR)\nnames and public key"
ca: "3. CA checks\nand signs"
c: "4. Certificate"
s: "5. Server uses\ncertificate and key"

k -> r -> ca -> c -> s
k -> s
```

## Important fields

| Field | Meaning |
|---|---|
| Subject Alternative Name | All names and IP addresses that it's valid for |
| Issuer | The CA that signed it |
| Not Before, Not After | Valid from and until, in UTC |
| Extended Key Usage | `TLS Web Server Authentication` for servers |
| Basic Constraints | `CA:FALSE` for servers |

A wildcard `*.example.com` covers `www.example.com`, but not `example.com` and not `a.b.example.com`.

## Which CA?

| CA | For | Note |
|---|---|---|
| Public | Everything that others reach | All issued certificates are listed publicly, so don't put secret names in them |
| Internal | Internal servers, client certificates | Every client has to trust your root |
| Self-signed | A lab | Others can't check it |

## Which key?

| Key | Use |
|---|---|
| ECDSA P-256 | Small and fast. Good for new servers |
| RSA 2048 | Works everywhere, but the smallest size that's accepted |
| RSA 3072 | If a rule demands more |
| RSA 4096 | Noticeably slower for each new connection. Rarely needed |

## Make a request

```bash
umask 077
openssl req -new -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -noenc \
  -keyout www.key -out www.csr \
  -subj "/CN=www.example.com" \
  -addext "subjectAltName=DNS:www.example.com,DNS:example.com"

# Check it before you send it
openssl req -in www.csr -noout -text -verify
```

For RSA, use `-newkey rsa:3072` without `-pkeyopt`. `umask 077` makes sure that only you can read the key. `-noenc` stores it without a password, so that the server can start by itself.

Only send the **CSR** to the CA, never the key.

## Formats

| Format | Files | Contains |
|---|---|---|
| PEM | `.pem`, `.crt`, `.cer`, `.key` | Text, starts with `-----BEGIN` |
| DER | `.der`, `.cer` | The same in binary form |
| PKCS#12 | `.pfx`, `.p12` | Certificate, chain and **key**, with a password |
| PKCS#7 | `.p7b` | Certificates without a key |

```bash
# PEM to PFX, for Windows
openssl pkcs12 -export -inkey www.key -in www.crt -certfile intermediate.crt -out www.pfx

# PFX to PEM
openssl pkcs12 -in www.pfx -nokeys -clcerts -out www.crt
( umask 077; openssl pkcs12 -in www.pfx -nocerts -noenc -out www.key )

# DER to PEM
openssl x509 -inform DER -in www.der -out www.crt
```

If OpenSSL 3 can't read an old PFX (`unsupported`), add `-legacy`.

## Take care of the key

- Only the service may read it: `chmod 600`, or 640 with the group of the service.
- Make a **new key** for every renewal, and don't send keys by e-mail or chat.
- Don't use one wildcard key on many servers. If one is attacked, all are affected.
- If a key has become known, have the certificate **revoked** and make a new key. A renewal with the same key doesn't help.

## Sources

- [openssl-req](https://docs.openssl.org/3.0/man1/openssl-req/)
- [openssl-pkcs12](https://docs.openssl.org/3.0/man1/openssl-pkcs12/)
- [CA/Browser Forum: Baseline Requirements](https://cabforum.org/working-groups/server/baseline-requirements/requirements/)

## See also

- [Chains](../chains/index.md)
- [Expiration](../expiration/index.md)
- [Certificates and PKI](../../../../security/certificates/index.md)
