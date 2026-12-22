---
tags:
  - networking
description: "TLS certificate chains: what the server must send, how to build and check the file, settings for nginx, Apache and HAProxy, and internal CAs."
---
# TLS Certificate Chains

<div class="kb-summary">
The server has to send its own certificate and all intermediate certificates. The root must already be on the client. A missing intermediate is the most common mistake.

*Applies to: OpenSSL 3 · nginx · Apache 2.4.8 and later · HAProxy · RHEL and Ubuntu clients*
</div>

```d2
direction: right

s: "Server sends" {
  a: "www.example.com"
  b: "Intermediate CA"
}
c: "Client has" {
  r: "Root CA"
}

s.a -> s.b: "signed by"
s.b -> c.r: "signed by"
```

## Why it works in the browser, but not elsewhere

Browsers remember intermediate certificates from other websites, or download them. `curl`, Java, Python and most devices don't. So "it works in my browser" doesn't prove that the chain is complete.

## Build the file

Your own certificate comes first, then each one that signed the one before. Leave out the root.

```bash
cat www.crt intermediate.crt > fullchain.pem

# Show the order
openssl storeutl -noout -text -certs fullchain.pem | grep -E 'Subject:|Issuer:'
```

## Check the files

```bash
openssl verify -CAfile root.crt -untrusted intermediate.crt www.crt
```

The answer must be `www.crt: OK`. Give the intermediate with `-untrusted`. `openssl verify` only checks the **first** certificate in a file, so checking `fullchain.pem` alone doesn't check the others.

## Check a server

```bash
openssl s_client -connect www.example.com:443 -servername www.example.com -showcerts </dev/null
```

```text
Certificate chain
 0 s:CN = www.example.com
   i:CN = Example Intermediate CA
 1 s:CN = Example Intermediate CA
   i:CN = Example Root CA
```

`s` is the owner, and `i` is who signed it. Each `i` must be the `s` of the next one. If only number 0 is there, the intermediate is missing.

## Server settings

| Server | Setting |
|---|---|
| nginx | `ssl_certificate fullchain.pem;` and `ssl_certificate_key www.key;` |
| Apache | `SSLCertificateFile fullchain.pem` and `SSLCertificateKeyFile www.key` |
| HAProxy | `crt www.pem`: one file with certificate, intermediate and key |
| Windows (IIS) | Import the intermediate into **Intermediate Certification Authorities** of the computer |

!!! warning "Apache: not SSLCACertificateFile"
    `SSLCACertificateFile` is for checking **client** certificates. It's the wrong place for the intermediate. `SSLCertificateChainFile` has been outdated since version 2.4.8.

The HAProxy file contains the private key. Create it with the right permissions from the start, and under a new name, so that a mistake doesn't overwrite the active one:

```bash
( umask 077; cat www.crt intermediate.crt www.key > www.pem.new )
```

HAProxy can also load the key from a file of its own (`www.pem.key` next to `www.pem`).

## Trust an internal CA

First compare the fingerprint with the owner of the CA, over another channel. Whoever controls this CA can pretend to be any server for this client.

```bash
openssl x509 -in internal-root.crt -noout -fingerprint -sha256

# RHEL
sudo cp internal-root.crt /etc/pki/ca-trust/source/anchors/ && sudo update-ca-trust

# Debian, Ubuntu: the name must end in .crt
sudo cp internal-root.crt /usr/local/share/ca-certificates/ && sudo update-ca-certificates
```

On Windows, distribute it with a Group Policy into **Trusted Root Certification Authorities**.

### Programs with their own list

| Program | Setting |
|---|---|
| Java | `keytool -importcert -cacerts -alias internal-root -file internal-root.crt` |
| Python (requests) | `REQUESTS_CA_BUNDLE=/path/to/ca-bundle.crt` |
| Node.js | `NODE_EXTRA_CA_CERTS=/path/to/internal-root.crt` |
| Firefox | Policy `ImportEnterpriseRoots` |

The Java list belongs to one Java version. After an update to a new directory, the entry can be missing.

## Sources

- [Apache mod_ssl](https://httpd.apache.org/docs/current/mod/mod_ssl.html)
- [openssl-verify](https://docs.openssl.org/3.0/man1/openssl-verify/)
- [nginx: SSL certificate chains](https://nginx.org/en/docs/http/configuring_https_servers.html#chains)

## See also

- [Certificates](../certificates/index.md)
- [Validation](../validation/index.md)
