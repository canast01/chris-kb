---
tags:
  - security
description: "Dates and limits for public certificates: shorter lifetimes, OCSP, client authentication, Let's Encrypt, code signing and Windows Server."
---
# Certificates — Release Notes

<div class="kb-summary">
Dates that you should know: when public certificates get shorter, and what stops working.

*Applies to: Public certificates and Windows Server*
</div>

```d2
direction: right
a: "Now\n200 days"
b: "2027-03-15\n100 days"
c: "2029-03-15\n47 days"
a -> b -> c
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** none
- **Changes:** use these dates to plan. Your own internal CA doesn't have to follow them
- **Names:** replace anything in `<angle_brackets>` with your own value

## Version History

Certificates don't have versions. These are the limits for **public** TLS certificates.

| Version | Starts | Summary | Notes |
|---------|--------|---------|-------|
| 200 days | 2026-03-15 | Longest validity for new certificates | [Baseline Requirements](https://cabforum.org/working-groups/server/baseline-requirements/requirements/) |
| 100 days | 2027-03-15 | Longest validity for new certificates | [Baseline Requirements](https://cabforum.org/working-groups/server/baseline-requirements/requirements/) |
| 47 days | 2029-03-15 | Longest validity for new certificates | [Baseline Requirements](https://cabforum.org/working-groups/server/baseline-requirements/requirements/) |

A certificate that you already have stays valid until its own end date.

## What to Do, and When

| Date | What happens | What to do |
|---|---|---|
| 2024-03-15 | OCSP is [optional](https://cabforum.org/2023/07/14/ballot-sc063v4-make-ocsp-optional-require-crls-and-incentivize-automation) for public CAs. CRLs are required | Don't depend on OCSP |
| 2025-02-11 | Domain controllers [need a strong link](https://support.microsoft.com/topic/kb5014754-certificate-based-authentication-changes-on-windows-domain-controllers-ad2c23b0-15d8-4340-a468-4d4f3b188f16) between a certificate and an account | See [Authentication](security/authentication/index.md#sign-in-to-windows-with-a-certificate) |
| 2025-08-06 | Let's Encrypt [turned OCSP off](https://letsencrypt.org/2025/08/06/ocsp-service-has-reached-end-of-life) | Remove *stapling* for these certificates |
| 2025-09-08 | Entrust's public certificates [moved to Sectigo](https://www.sectigo.com/entrust-migration) | Use Sectigo for renewals and support |
| 2026-03-01 | Public code signing: [460 days](https://cabforum.org/working-groups/code-signing/requirements) at most | Plan more renewals |
| 2026-07-08 | Let's Encrypt has [no client authentication](https://letsencrypt.org/upcoming-features) any more | Use your own CA to sign in with certificates |
| 2026-09-21 | FIPS 140-2 certificates are [historical](https://csrc.nist.gov/projects/cryptographic-module-validation-program) | For new systems, ask for FIPS 140-3 |
| **2027-01-12** | [Windows Server 2016](https://learn.microsoft.com/lifecycle/products/windows-server-2016) gets no more normal updates | [Move your CA](operations/install-upgrade/index.md#move-a-ca-to-a-new-windows-version) |
| **2027-02-10** | Let's Encrypt: [64 days](https://letsencrypt.org/2026/10/07/64-day-certs.html) instead of 90 | Look for fixed days in scripts: 60, 80 or 83 |
| **2027-03-15** | Public TLS: 100 days | Automate |
| 2028-02-16 | Let's Encrypt: 45 days | Same |
| 2029-03-15 | Public TLS: 47 days | No manual renewals any more |

## See also

- [Standards](architecture/design-standards/index.md)
- [Integrations](architecture/integrations/index.md)
- [FAQ](operations/faq.md)
