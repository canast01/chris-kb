---
tags:
  - architecture
  - security
description: "A simple standard for Venafi: folders, names, key types, how long certificates last, when to renew, wildcards, private keys and approvals."
---
# Venafi — Standards

<div class="kb-summary">
A simple standard for certificates. Change it to fit your company.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: down
p: "Policy"
i: "Internal"
e: "Public"
u: "Unassigned"
a: "Team A"
b: "Team B"
p -> i
p -> e
p -> u: "from scans"
i -> a
i -> b
```

!!! note "What was checked"
    The facts come from the [vendor's documentation for version 26.2](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php), read in December 2026. **Nothing was run on a real Venafi server.** Menus can differ in your version.

    Venafi Trust Protection Platform is now called **Trust Protection Foundation**, from Palo Alto Networks. The part for certificates is called **Certificate Manager, Self-Hosted**.

**What is a rule, and what is only our suggestion?** The limits for public certificates are rules of the CA/Browser Forum. The rest is our suggestion.

## Before you begin

- Agree on the standard with the security team and the teams that use certificates
- Try new rules on a test folder. A new **locked** rule can stop renewals that worked before

## Folders

- First by **who may trust it** (internal or public), then by **team**
- Test and production in different folders
- One extra folder for certificates that scans find. Empty it each week
- Give rights and rules on folders, and not on single certificates

## Names

- Name the entry like the main DNS name, for example `app01.example.com`
- For a wildcard, use `wildcard.example.com`
- The name can't contain `\` or `<`
- Each certificate has a **group** as owner, and not one person

## Keys

| Use | Suggestion |
|---|---|
| Servers | ECDSA P-256, or RSA with 2048 bits or more |
| Old devices that don't know ECDSA | RSA 2048 |
| Code signing | RSA 3072 or more, in an HSM |
| Your own CA | RSA 4096 or ECDSA P-384, in an HSM |

Use SHA-256 or better. Don't allow SHA-1 or RSA 1024.

## How Long Certificates Last

Public TLS certificates have a **limit**, and it gets shorter:

| Issued from | Longest time |
|---|---|
| 15 March 2026 | 200 days |
| **15 March 2027** | **100 days** |
| 15 March 2029 | 47 days |

For internal servers, you decide. One year or less is a good goal. If you renew automatically, choose a shorter time.

**By hand doesn't work any more.** With 47 days, 100 certificates mean about 800 or more renewals each year.

## When to Renew

The default is 30 days before the end. A simple rule: **renew when one third of the time is left.**

| Certificate lasts | Renew before the end |
|---|---|
| 200 days | 60 days |
| 100 days | 30 days |
| 47 days | 15 days |

So before March 2029, change the setting on folders with public certificates.

## DNS Names

- Put every name in the *Subject Alternative Name*. Browsers don't read the common name
- Public certificates can't have internal names, such as `.local`, or private IP addresses
- All public certificates are in **public logs**. Don't use names that tell a secret

## Wildcards

If someone steals the key of a wildcard, all names below are at risk. So:

- Use one only if single certificates really don't work
- Someone must approve it
- Don't copy one key to many servers. Each server can have its own certificate for the same wildcard

## Private Keys

1. Best: the key is made **on the server**, and never leaves it.
2. If Venafi installs the certificate, Venafi may make the key.
3. Never send a key by email or chat.
4. Make a new key at each renewal.

## Approvals

| Request | Approval? |
|---|---|
| Internal, follows all rules | No. This keeps it fast |
| Public | The first time, by the certificate team |
| Wildcard | Yes, each time |
| Revoking | Yes, by a second person |

## See also

- [Access control](../../security/access-control/index.md)
- [Procedures](../../operations/procedures/index.md)
- [CA/Browser Forum: the limits](https://cabforum.org/working-groups/server/baseline-requirements/requirements/)
- [Vendor: settings on a folder](https://docs.venafi.com/Docs/current/TopNav/Content/Policies/r-certificate-policy-configuring-Aperture-tpp.php)
