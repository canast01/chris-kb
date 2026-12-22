---
tags:
  - troubleshooting
  - tls
  - networking
  - certificates
  - known-issues
description: "Common TLS problems with cause and solution: missing intermediate, renewal without reload, old devices, Java, OpenSSL 3 and client certificates."
---
# TLS / SSL — Known Issues

<div class="kb-summary">
Common TLS problems, each with its cause and solution. For an unknown cause, start with [TLS Troubleshooting](index.md).

*Applies to: TLS 1.2 and 1.3 · OpenSSL 3*
</div>

```d2
direction: right

w: "What changed?"
r: "Certificate renewed"
u: "System updated"
s: "Server hardened"
n: "Nothing"
r1: "Reload, chain,\nclient use"
u1: "Weak keys, old PFX,\nCA list"
s1: "Old devices"
n1: "Expired"

w -> r -> r1
w -> u -> u1
w -> s -> s1
w -> n -> n1
```

## Before you begin

- Run the [quick check](../validation/index.md#the-quick-check) on the client that has the problem.
- Note the complete error text.

---

## After a renewal

| Problem | Cause | Solution |
|---|---|---|
| Clients still see the old date | The service wasn't reloaded, or one server behind the load balancer was forgotten | Reload it, then [check each one](../validation/index.md#checklist-after-a-change) |
| Works in the browser, not with `curl` or Java | The intermediate is missing | [Send the full chain](../chains/index.md#build-the-file) |
| nginx: `key values mismatch` | The key belongs to another certificate | [Compare both](../validation/index.md#do-the-key-and-certificate-belong-together) |
| mTLS fails | The new certificate isn't allowed for clients any more | [Internal CA](index.md#client-certificates-mtls) |
| nginx: `"ssl_stapling" ignored` | The certificate has no OCSP address | Remove the line. It isn't an error |

---

## After an update

| Problem | Cause | Solution |
|---|---|---|
| `unsafe legacy renegotiation disabled` | OpenSSL 3 refuses very old servers | Update the server |
| `ee key too small`, `ca md too weak` | Keys below 2048 bits, or SHA-1 | A new certificate |
| PFX can't be opened: `unsupported` | It uses an old encryption | `openssl pkcs12 -legacy`, then create it again |
| Java: `PKIX path building failed` | The internal CA is missing in the new Java | [Import it again](../chains/index.md#programs-with-their-own-list) |

---

## Old devices

| Problem | Cause | Solution |
|---|---|---|
| Scanner or machine can't connect since TLS 1.0 was turned off | It can't do TLS 1.2 | Update or replace it. Until then, a separate proxy in its own network, only for this device |
| Management page of old hardware doesn't open | Weak cipher or certificate | Update the firmware. If that's impossible, use a separate, isolated admin computer |

---

## Other

| Problem | Cause | Solution |
|---|---|---|
| Large pages hang, small ones work | Packets are too large for a VPN | Check the MTU |
| Fails only now and then | One of several servers is different | Check each one with `--resolve` |
| Only fails in containers | The image has no CA list | Install the package `ca-certificates` |

## See also

- [TLS Troubleshooting](index.md)
- [Expiration](../expiration/index.md)
