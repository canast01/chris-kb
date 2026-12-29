---
tags:
  - certificates
  - faq
  - operations
description: "Short answers about certificate lifetimes, renewal, wildcards, trust errors, OCSP and lost keys."
---
# Certificate Management — Frequently Asked Questions

<div class="kb-summary">
Short answers to common questions about certificates.

*Applies to: Active Directory Certificate Services (AD CS) on Windows Server, OpenSSL 3, and public certificates*
</div>

```d2
direction: right
q: "Question"
a: "Short answer"
p: "Page with\nthe steps"
q -> a -> p
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.


## General

**Q: How long may a certificate last?**
A: A public TLS certificate: 200 days now, 100 days from March 2027, and 47 days from March 2029. Your own CA can choose. See [all dates](../release-notes.md).

**Q: Where do I see when a certificate ends?**
A: Ask the **real server**, not only the file. Use the [expiry check](health-checks/index.md#check-the-real-servers).

**Q: What's the difference between a key, a request and a certificate?**
A: The key is secret, and stays on the server. The request (CSR) asks the CA for a certificate. The certificate is public.

## Configuration

**Q: How do I renew certificates automatically?**
A: Use autoenrollment for Windows, Certbot for web servers, and cert-manager for Kubernetes. See [Integrations](../architecture/integrations/index.md).

**Q: When should it renew?**
A: At about two thirds of the lifetime. A fixed number of days stops working when lifetimes get shorter.

**Q: Does my request need a Subject Alternative Name?**
A: Yes. Browsers look only there. See [how to make a request](procedures/index.md#request-a-certificate-on-linux).

**Q: Should I turn on OCSP stapling?**
A: Only if your certificate has an OCSP link. Many don't have one any more, and then the setting does nothing. See [Hardening](../security/hardening/index.md#web-servers).

## Operations

**Q: Should I use one wildcard for all servers?**
A: Better not. If one server is hacked, the key of all servers is stolen. With automatic renewal, one certificate for each server is no extra work.

**Q: Does a renewal cause an outage?**
A: Mostly not. Web servers can reload without dropping connections. Some programs need a restart, so check that first.

**Q: Do I have to revoke the old certificate after a renewal?**
A: Not if the key is safe. It ends by itself. If the key may be stolen: [revoke it](procedures/index.md#revoke-a-certificate).

## Troubleshooting

**Q: The browser says "not trusted" for an internal site. Why?**
A: The computer doesn't have your root, or the server doesn't send the intermediate. See [Common issues](../troubleshooting/common-issues/index.md).

**Q: It works in my browser, but not in a program. Why?**
A: Mostly the intermediate is missing. Browsers can often find it by themselves, but programs can't. Or the program has [its own list of CAs](certificate-trust/index.md#programs-with-their-own-list).

**Q: May I turn off the certificate check for a moment?**
A: No. Then anyone can pretend to be that server. Fix the trust instead.

## Backup and Recovery

**Q: I lost a private key. Can I get it back?**
A: No. Make a new key and a new certificate. That's quick, so normal servers don't need a separate backup of the key. For keys that **encrypt files or email**, that's different: without the key, the data is lost. Plan *key archival* for those.

**Q: What must I back up?**
A: Your **CA**: key, database, settings and `CAPolicy.inf`. See [Backup and restore](backup-restore/index.md).

## See Also

- [Procedures](procedures/index.md)
- [Commands](cli-reference/index.md)
- [Standards](../architecture/design-standards/index.md)
