---
tags:
  - security
  - troubleshooting
search:
  boost: 1.5
description: "What to do in a certificate emergency, what to collect, and how to get support from Microsoft, DigiCert, Sectigo and Let's Encrypt."
---
# Certificates — Escalation

<div class="kb-summary">
What to do in an emergency, what to collect, and where to get help.

*Applies to: AD CS and public certificate authorities*
</div>

```d2
direction: right
p: "Problem"
s: "Security team\nif a key is stolen"
c: "Collect facts"
v: "Vendor support"
p -> s
p -> c -> v
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** an account at the vendor, and someone who may open cases
- **Changes:** collecting only reads. Get approval before you revoke anything
- **Names:** replace anything in `<angle_brackets>` with your own value

## A Key May Be Stolen

1. **Call the security team now.** Don't delete anything. They need the evidence.
2. Replace the certificate with a **new key**, then [revoke the old one](../../operations/procedures/index.md#revoke-a-certificate).
3. For a public certificate, the CA must revoke it **within 24 hours** after it knows that the key is stolen. So have the new one ready.
4. **Is it the key of a CA?** Stop the CA service, take it off the network, and open a case with Microsoft with the highest priority.

## A Certificate Has Expired

1. Find **all** servers that use it. Look at the load balancer too.
2. [Renew it](../../operations/procedures/index.md#renew-a-certificate). For your own CA, that takes minutes.
3. Install it, reload, and [check the real server](../../operations/procedures/index.md#check-the-real-server).
4. **Don't** tell users to click away the warning.
5. Afterwards: who was the owner, and why was there no alert?

## Check for Secrets Before You Send Anything

!!! danger "Never send a private key"
    Not to support, and not to a colleague. No `.key`, `.pfx` or `.p12` files, no passwords, and no CA backup. A certificate (`.cer`, `.crt`) and a request (`.csr`) are fine.

1. Collect only what support asks for, and read **all** of it first. Logs can contain names, addresses and passwords.
2. Did you find a secret? **Don't send it. Call the security team.** The same if someone already sent one: deleting it doesn't make it safe again.
3. Use only the official upload of the vendor. No email, and no chat.

## What to Collect

For every case:

- [ ] The exact error, with date, time and time zone
- [ ] What changed, and since when
- [ ] One computer where it works, and one where it doesn't
- [ ] The certificate file, **without** the key

For AD CS, on the CA. These commands only read. `certutil -CRL` isn't in the list, because it publishes a new CRL:

```powershell
$out = "C:\Temp\ca-case"; New-Item -ItemType Directory $out -Force | Out-Null
Get-ComputerInfo -Property OsName, OsVersion, OsBuildNumber > $out\os.txt
certutil -cainfo           > $out\cainfo.txt
certutil -cainfo crlstate  > $out\crlstate.txt
certutil -getreg CA        > $out\ca-settings.txt
certutil -getreg policy    > $out\policy-settings.txt
wevtutil epl Application $out\Application.evtx
wevtutil epl System $out\System.evtx
```

## Where to Get Help

| CA | Where | Have ready |
|---|---|---|
| Microsoft AD CS | [Microsoft support for business](https://support.microsoft.com/supportforbusiness) | Your contract, and the files above |
| DigiCert | [Chat, phone or email](https://docs.digicert.com/en/certcentral/contact-digicert-support.html), from CertCentral | Order number and serial number |
| Entrust, public certificates | [**Sectigo**, since September 2025](https://www.sectigo.com/entrust-migration) | Order number |
| Let's Encrypt | [The community](https://community.letsencrypt.org). There's no paid support. First look at the [status page](https://letsencrypt.status.io) | The domain, and the log. **It's public**, so remove private things |
| Venafi | [Its own page](../../../products/venafi/troubleshooting/escalation/index.md) | |

## Good to Know for DigiCert

- **Remove or change a name** in a reissue, and DigiCert [revokes the old certificate within 72 hours](https://docs.digicert.com/en/certcentral/order-and-manage-certificates/manage-certificate-orders/reissue-certificates.html). Install the new one before that.
- [Revoke one certificate](https://docs.digicert.com/en/certcentral/order-and-manage-certificates/manage-certificate-orders/revoke-certificates/revoke-a-single-certificate-on-an-order.html), and the order stays open. Revoke **all** certificates of an order, and it's closed.

## How Fast Must a Public CA Revoke?

| Reason | At most |
|---|---|
| The key is stolen, or you ask for it | 24 hours |
| Most other reasons, for example a mistake in the certificate | 5 days |

These are the [rules for all public CAs](https://cabforum.org/working-groups/server/baseline-requirements/requirements/). So if the **CA** made a mistake, you can have only a few days to replace everything. Another reason to automate.

## Verify

- [ ] The problem is gone, also for the users who reported it
- [ ] The case number and the cause are written down
- [ ] The collected files are deleted

## See also

- [Diagnostics](../diagnostics/index.md)
- [Common issues](../common-issues/index.md)
- [Encryption: if a key is stolen](../../security/encryption/index.md#if-a-key-is-stolen)
