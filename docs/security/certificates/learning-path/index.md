---
tags:
  - learning-path
  - security
description: "A reading order for certificates, from the basics to building a CA, with a small exercise for each step."
---
# PKI & Certificates — Learning Path

<div class="kb-summary">
Learn certificates in five steps. Each step has pages to read, and one thing to try.

*Applies to: Active Directory Certificate Services (AD CS) on Windows Server, OpenSSL 3, and public certificates*
</div>

```d2
direction: right
a: "1. Understand"
b: "2. Use"
c: "3. Build"
d: "4. Protect"
e: "5. Fix"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** a computer with `openssl`. For step 3, two or three test virtual machines
- **Changes:** do the exercises in a **test environment** only
- **Names:** replace anything in `<angle_brackets>` with your own value

## Step 1: Understand

- [How it works](../architecture/how-it-works/index.md): the chain, the name, the dates, and revoking
- [Standards](../architecture/design-standards/index.md): lifetimes, keys and names

**Try it:** look at a real certificate, and find the issuer, the names and the end date.

```bash
openssl s_client -connect example.com:443 -servername example.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -enddate -ext subjectAltName
```

## Step 2: Use

- [Procedures](../operations/procedures/index.md): request, install, renew and revoke
- [Commands](../operations/cli-reference/index.md): `openssl`, `certutil`, `certreq` and `keytool`
- [Trust stores](../operations/certificate-trust/index.md): make computers trust your own CA

**Try it:** make a key and a request with two names. Check both names in the request.

## Step 3: Build

- [Build a CA](../deploy/pki-deployment/index.md): an offline root and an issuing CA
- [Ports](../architecture/ports.md) and [integrations](../architecture/integrations/index.md)
- [Backup and restore](../operations/backup-restore/index.md)

**Try it:** build the two CAs on test machines. Then delete the issuing CA, and restore it from the backup.

## Step 4: Protect

- [Hardening](../security/hardening/index.md): unsafe templates and old web pages
- [Access control](../security/access-control/index.md): who may do what, and auditing
- [Encryption](../security/encryption/index.md): keys, HSMs and TLS versions
- [Authentication](../security/authentication/index.md): sign in with a certificate

**Try it:** find all templates with *Supply in the request* in your test domain.

## Step 5: Fix

- [Common issues](../troubleshooting/common-issues/index.md)
- [Diagnostics](../troubleshooting/diagnostics/index.md)
- [Error codes](../troubleshooting/known-issues.md)
- [Escalation](../troubleshooting/escalation/index.md)

**Try it:** leave the intermediate out on a test web server. See which programs still work, and what `openssl` says.

## See also

- [Health checks](../operations/health-checks/index.md)
- [Dates and limits](../release-notes.md)
- [Microsoft: free course about building a CA](https://learn.microsoft.com/training/modules/certificate-services-root-issuing-authority/)
