---
tags:
  - operations
  - security
description: "Move an AD CS certificate authority to a new Windows version, and upgrade Certbot, cert-manager and OpenSSL safely."
---
# Certificates — Install & Upgrade

<div class="kb-summary">
How to move your certificate authority to a newer Windows version, and keep the certificate tools up to date.

*Applies to: Active Directory Certificate Services, Certbot, cert-manager and OpenSSL*
</div>

```d2
direction: right
b: "Back up"
r: "Remove the\nold CA role"
i: "Install with\nthe same key"
d: "Restore the\ndatabase"
c: "Check"
b -> r -> i -> d -> c
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** local administrator on both servers, and *Enterprise Admins* for an enterprise CA
- **Changes:** during the move, nobody can get or revoke certificates. Existing certificates keep working **as long as the CRL is good**
- **Names:** replace anything in `<angle_brackets>` with your own value

## Which Windows Version?

| Version | Normal updates until | What to do |
|---|---|---|
| Windows Server 2016 | **[2027-01-12](https://learn.microsoft.com/lifecycle/products/windows-server-2016)** | Move now. After that, there are only [paid updates](https://learn.microsoft.com/lifecycle/faq/extended-security-updates), until January 2030 |
| Windows Server 2019 | [2029-01-09](https://learn.microsoft.com/lifecycle/products/windows-server-2019) | Plan it |
| Windows Server 2022 | [2031-10-14](https://learn.microsoft.com/lifecycle/products/windows-server-2022) | Fine |
| Windows Server 2025 | [2034-11-14](https://learn.microsoft.com/lifecycle/products/windows-server-2025) | Best for a new CA |

A new CA? See [Build a CA](../../deploy/pki-deployment/index.md).

## Move a CA to a New Windows Version

!!! danger "Never run the same CA twice"
    If the old and the new server both run, they give out the same serial numbers, and revocations get lost. Test the restore **without a network connection** to production.

**Some days before:**

1. Read [all of Microsoft's steps](https://learn.microsoft.com/windows-server/identity/ad-cs/migrate-certification-authority). This page is only a summary.
2. Write down the templates that the CA offers, and its settings:

```powershell
Get-CATemplate
certutil -getreg CA > ca-settings.txt
certutil -getreg CA\CRLPublicationURLs
certutil -getreg CA\CACertPublicationURLs
```

3. Look at real certificates: is the **old server name** in the CDP or AIA links? Then this address must keep working until the last certificate ends. A DNS name of your own is better.
4. Is the key in an HSM? Ask its vendor for the steps.

**On the day:**

1. Publish a CRL that lasts **longer than the work**, and check that clients can download it.
2. Stop issuing. Then [back up the CA](../backup-restore/index.md): key, database, settings and `CAPolicy.inf`.
3. Copy the backup to a safe place, and check that you can open it.
4. **Remove the CA role from the old server before you install the new one.** The other order can break the new CA.
5. On the new server, install the CA with the **existing key**. Use the same CA name and type.
6. Restore the database. Check the saved settings for old names and paths before you import them.
7. Start the CA, and offer the same templates.

## Verify

```powershell
Get-Service certsvc
certutil -cainfo
Get-CATemplate
certutil -CRL
```

- [ ] A test computer gets a new certificate
- [ ] You can revoke the test certificate, and clients see it
- [ ] An **old** certificate still passes `certutil -verify -urlfetch`
- [ ] `pkiview.msc` shows no errors
- [ ] The backup and the monitoring use the new server

## If It Goes Wrong

1. Stop the CA on the **new** server, and take it off the network.
2. Restore the old server from the backup.
3. Did the new CA already issue certificates? Then the old database doesn't know them. **Ask Microsoft before you go back.**

## Upgrade the Other Tools

| Tool | What to know |
|---|---|
| Certbot | Use **4.1 or newer**. It renews by the lifetime, and can ask Let's Encrypt for the best moment. Test with `certbot renew --dry-run` |
| cert-manager | Go one version at a time, and read the [upgrade notes](https://cert-manager.io/docs/releases/upgrading/). Only the two newest versions get fixes |
| OpenSSL | Take it from your Linux version, so it gets security fixes. Restart the programs that use it |
| Venafi | See [its own page](../../../products/venafi/operations/install-upgrade/index.md) |

## See also

- [Backup and restore](../backup-restore/index.md)
- [Dates and limits](../../release-notes.md)
- [Health checks](../health-checks/index.md)
