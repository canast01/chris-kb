---
tags:
  - security
  - saml-configuration
description: "Serious SAML sign-in bypass vulnerabilities in ruby-saml, GitLab, Fortinet and authentik, with dates and fixed versions."
---
# SAML Configuration — Changes to Know About

<div class="kb-summary">
SAML 2.0 itself rarely changes. The products that read it do need security updates, because a mistake there can let anyone sign in.

*Applies to: Products that use SAML 2.0 for sign-in*
</div>

## Before you begin

These are examples, not a full list. Follow the security notices of every product that uses SAML in your environment.

## Sign-in Bypass Problems

Each of these could let an attacker sign in as someone else, because the product didn't check the signature correctly.

| Date | Product | Fixed in |
|---|---|---|
| September 10, 2024 | ruby-saml library, CVE-2024-45409 | 1.17.0, 1.12.3 |
| September 17, 2024 | GitLab, the same problem | 17.3.3, 17.2.7, 17.1.8, 17.0.8, 16.11.10 |
| March 12, 2025 | ruby-saml library, CVE-2025-25291 and CVE-2025-25292 | 1.18.0, 1.12.4 |
| March 12, 2025 | GitLab, the same problems | 17.9.2, 17.8.5, 17.7.7 |
| December 9, 2025 | Fortinet FortiOS, FortiProxy, FortiWeb and FortiSwitchManager with FortiCloud sign-in, CVE-2025-59718 and CVE-2025-59719. **Used in real attacks** | See Fortinet's notice |
| May 28, 2026 | authentik, CVE-2026-47201 | 2026.5.1, 2026.2.4, 2025.12.6 |

These versions fixed the problem named here. Newer ones fix more, so install the latest supported version.

## If You Had an Affected Version

```d2
direction: down
a: "Install the update"
b: "Compare administrator sign-ins:\napplication log and IdP log"
c: "Is each one in both logs?" {shape: diamond}
d: "Record that you checked"
e: "Treat it as a security incident"
a -> b
b -> c
c -> d: yes
c -> e: no
```

1. Install the update.
2. Look in the application's log for administrator sign-ins that have **no match** in the IdP's sign-in log. A forged sign-in never reaches the IdP.
3. If you find one, treat it as a security incident.

## See also

- [SAML Configuration](index.md)
- [SAML Configuration Procedures](operations/index.md)
- [ruby-saml security notices](https://github.com/SAML-Toolkits/ruby-saml/security/advisories)
- [Fortinet FG-IR-25-647](https://fortiguard.fortinet.com/psirt/FG-IR-25-647)
- [authentik security notices](https://github.com/goauthentik/authentik/security/advisories)
