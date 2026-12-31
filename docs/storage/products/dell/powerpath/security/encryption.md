---
tags:
  - dell
  - powerpath
  - security
description: "PowerPath and encryption: what it passes on unchanged, and where to encrypt data on the host, network and array."
---
# PowerPath — Encryption

<div class="kb-summary">
PowerPath chooses the path for your data. It isn't the place where you encrypt it.

*Applies to: PowerPath 7.x, and the PowerPath Management Appliance (PPMA)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "App"
o: "Encryption on the host\n(LUKS, BitLocker)"
p: "PowerPath\nchanges nothing"
n: "Network"
s: "Encryption\non the array" {shape: cylinder}
a -> o -> p -> n -> s
```

## Before you begin

Decide what you want to protect against. That tells you where to encrypt.

## Who encrypts what

| Where | With | Protects against | Doesn't protect against |
|---|---|---|---|
| Array | The array's own encryption | A stolen or returned drive | Someone who listens on the network |
| Host | LUKS, BitLocker | Someone who listens, and a stolen drive | Someone who is root on the host |
| Fibre Channel network | Encryption between switches, if yours can do it | Someone who listens **between those switches** | Someone on the host or array |

**Array encryption alone doesn't protect data on its way there.**

## Encryption on the host

- Put it **on top of** the PowerPath device (`/dev/emcpower…`), and never on one single path
- Encrypted data can't be compressed by the array. **You may need much more space,** so plan for it
- Keep the keys in another place. Without them, the data is lost
- Test a restart and a failed path before production

## The management appliance

Its web page uses HTTPS. Replace the certificate with one from your own authority, and don't get used to clicking warnings away.

## See also

- [Hardening](hardening.md)
- [Ports](../architecture/ports.md)
