---
tags:
  - architecture
  - security
description: "A simple standard for certificates: lifetimes, keys, names, templates, owners and renewal."
---
# Certificates — Standards

<div class="kb-summary">
A simple standard that you can copy and change: lifetimes, keys, names, owners and renewal.

*Applies to: Active Directory Certificate Services (AD CS) on Windows Server, OpenSSL 3, and public certificates*
</div>

```d2
direction: right
o: "Every certificate\nhas an owner"
s: "Short lifetime"
a: "Automatic renewal"
m: "A check of the\nreal server"
o -> s -> a -> m
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** none. These are choices, not commands
- **Changes:** agree on this with your security team. Most numbers are **our examples**. The table shows which are real rules
- **Names:** replace anything in `<angle_brackets>` with your own value

## How Long May a Certificate Last?

| Certificate | Longest | Rule or advice? |
|---|---|---|
| Public TLS | **200 days**. 100 from 2027-03-15, 47 from 2029-03-15 | [Rule](https://cabforum.org/working-groups/server/baseline-requirements/requirements/) |
| Let's Encrypt | 90 days. [64 from 2027-02-10, 45 from 2028-02-16](https://letsencrypt.org/2026/10/07/64-day-certs.html) | Rule of that CA |
| Public code signing | **460 days** | [Rule](https://cabforum.org/working-groups/code-signing/requirements) |
| Internal server | 90 days to 1 year | Advice |
| Internal computer or user | 1 year | Advice |
| Issuing CA | 5 to 10 years | Advice. Renew at half |
| Root CA | 10 to 20 years | Advice |

**If you renew by hand, you'll have a problem.** With 47 days, that's about 8 times a year for each public certificate. Automate it before 2029.

## Which Key?

| Use | Key | Notes |
|---|---|---|
| Servers | ECDSA P-256, or RSA 2048 | Both are fine today. P-256 is faster |
| Old devices | RSA 2048 | Some don't know ECDSA |
| CA | RSA 4096 or ECDSA P-384 | Lasts for years, and signs little |
| Signature | SHA-256 or stronger | Never SHA-1 or MD5 |

RSA 4096 on a normal server costs speed, and gives little back for a certificate of some months.

**Quantum computers:** Windows Server 2025 can run a CA with [ML-DSA](https://learn.microsoft.com/windows-server/identity/ad-cs/configure-ml-dsa-certification-authority). Most programs can't use such certificates yet. Test it, but don't switch.

## Names

- Put **every** name that people use in the SAN, also short names if they use them.
- Use names from a domain that you own, for example `app.corp.example.com`.
- **Wildcards:** only when it's really needed. One stolen key works for all servers. Never copy a wildcard key to many servers.
- Don't put secret project names in a **public** certificate. The logs are public.

## Rules for Everyone

1. Every certificate has an owner: a **team**, not a person.
2. Make the key where it's used. Don't send it by email or chat.
3. Make a **new key** at each renewal.
4. Renew at about **two thirds** of the lifetime. Don't use a fixed number of days, because lifetimes get shorter.
5. Watch the **real server**, not only the list. A renewed certificate isn't always installed.
6. No self-signed certificates in production. Use your own CA.

## Rules for Templates

- Start from a copy. Never change a default template.
- One purpose for each template.
- *Enroll* only for the group that needs it. Never for *Domain Users* or *Authenticated Users* without a reason.
- *Supply in the request* only with a small group and approval.
- The private key isn't exportable, unless the program needs it.

## See also

- [How it works](../how-it-works/index.md)
- [Limits and dates](../../release-notes.md)
- [Hardening](../../security/hardening/index.md)
