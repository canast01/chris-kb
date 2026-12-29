---
tags:
  - architecture
  - security
description: "What a certificate is, how computers decide to trust it, how it is issued and renewed, and how it can be revoked."
---
# Certificates — How It Works

<div class="kb-summary">
What a certificate is, how computers decide to trust it, and what happens in its life.

*Applies to: Active Directory Certificate Services (AD CS) on Windows Server, OpenSSL 3, and public certificates*
</div>

```d2
direction: down
root: "Root CA\ntrusted by computers"
sub: "Issuing CA"
srv: "Server certificate"
b: "Browser or program"
root -> sub: "signs"
sub -> srv: "signs"
srv -> b: "sent by the server"
root -> b: "already in the trust store"
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** none. This page only explains
- **Changes:** none
- **Names:** replace anything in `<angle_brackets>` with your own value

## What Is in a Certificate?

A certificate is a small file that says: *this public key belongs to this name*. A certificate authority (CA) signs it.

| Part | What it means |
|---|---|
| Subject Alternative Name (SAN) | The names it's for. **Browsers look only here**, not at the *Common Name* |
| Issuer | The CA that signed it |
| Valid from, valid to | The dates. Outside them, it isn't trusted |
| Public key | Anyone may see it |
| Key usage, extended key usage | What it's for: a server, a person, or signing code |
| CDP | Where the list of revoked certificates is |
| AIA | Where the certificate of the CA is |

The **private key** isn't in the certificate. It stays on the server. Whoever has it can pretend to be that server.

## How Does a Computer Decide to Trust It?

It checks all of these. If one fails, there's an error:

1. **Chain:** can I follow the signatures up to a root that I trust?
2. **Date:** is it valid now?
3. **Name:** is the name that I typed in the SAN?
4. **Purpose:** may it be used for a server?
5. **Revoked:** is it on a list of revoked certificates? Many programs don't check this, or ignore it when they can't reach the list.

!!! tip "The most common mistake"
    The server must send its own certificate **and the intermediate**. The root isn't needed. Without the intermediate, some programs work and others don't, because some find it by themselves.

## CA Levels

| Level | What it does | Online? |
|---|---|---|
| Root CA | Signs only other CAs | No. Powered off |
| Issuing CA | Issues certificates every day | Yes |

Two levels are enough for most companies. With three, there's a *policy CA* between them. That's only useful if separate groups need their own rules.

If an issuing CA is hacked, you revoke it with the root, and build a new one. If the **root** is hacked, you must replace everything.

## AD CS Parts

| Part | What it does | Do you need it? |
|---|---|---|
| Certification Authority | Issues and revokes | Yes |
| Certificate templates | Rules for each kind of certificate. In Active Directory, for the whole forest | Yes, with an *enterprise* CA |
| Autoenrollment | Computers and users get and renew certificates by themselves | Mostly yes |
| Online Responder (OCSP) | Answers for one certificate, instead of a whole list | Only for a good reason |
| Web Enrollment | An old website to ask for certificates | **Mostly no.** It's a known target. See [Hardening](../../security/hardening/index.md) |
| NDES | For network devices (SCEP) | Only if devices need it |

A **standalone** CA has no templates, and waits for approval. That's good for a root. An **enterprise** CA uses templates and Active Directory.

## The Life of a Certificate

```d2
direction: right
k: "Make a key"
c: "Make a request\n(CSR)"
s: "CA checks\nand signs"
i: "Install,\nreload"
r: "Renew\nin time"
k -> c -> s -> i -> r
r -> k: "new key"
```

The key is made **on the server**, and only the request goes to the CA. That way, the private key never travels.

## What Does Revoke Mean?

The CA puts the serial number on a signed list, the **CRL**. Programs download the list and check it.

- A CRL has an end date. **If it's too old, programs that check it refuse all certificates of that CA**, also the good ones.
- Programs keep a CRL until it ends. So a revoked certificate can work for hours or days longer.
- **OCSP** asks about one certificate. For public CAs, it's [optional since March 2024](https://cabforum.org/2023/07/14/ballot-sc063v4-make-ocsp-optional-require-crls-and-incentivize-automation). Let's Encrypt [turned it off in August 2025](https://letsencrypt.org/2025/08/06/ocsp-service-has-reached-end-of-life).

## Public or Internal CA?

| | Public CA | Your own CA |
|---|---|---|
| Trusted by | Everyone | Only computers that have your root |
| Longest TLS certificate | [200 days now, 47 days in 2029](../../release-notes.md) | You decide |
| Names | Only domains that you own | Any |
| Everyone can see the names | **Yes**, in public logs | No |
| Use it for | Websites for customers and partners | Internal servers, computers and users |

## See also

- [Design standards](../design-standards/index.md)
- [Build a CA](../../deploy/pki-deployment/index.md)
- [Microsoft: what is a CA?](https://learn.microsoft.com/windows-server/identity/ad-cs/certification-authority-role)
