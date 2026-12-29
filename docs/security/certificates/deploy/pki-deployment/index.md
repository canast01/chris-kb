---
tags:
  - deployment
  - security
search:
  boost: 1.5
description: "Build an offline root CA and an online issuing CA on Windows Server, step by step: settings, signing, publishing, templates and checks."
---
# PKI — CA Hierarchy Initial Deployment

<div class="kb-summary">
How to build your own certificate authority on Windows Server: an offline root CA, and an online issuing CA that does the daily work.

*Applies to: Active Directory Certificate Services on Windows Server 2025. Windows Server 2019 and 2022 are very similar*
</div>

```d2
direction: right
root: "Root CA\noffline, powered off"
sub: "Issuing CA\nonline, in the domain"
web: "Web server\nCA files and CRLs"
c: "Computers and users"
root -> sub: "signs once"
sub -> c: "issues certificates"
sub -> web: "CRL files"
root -> web: "carried by hand"
c -> web: "check if revoked"
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** local administrator on both CA servers. *Enterprise Admins*, or rights given to you, for the issuing CA and for publishing in Active Directory
- **Changes:** the names, links and lifetimes that you choose now are written into certificates. You can't correct them later without new certificates. Build it in a **test environment** first
- **Names:** replace anything in `<angle_brackets>` with your own value

- **Follow Microsoft's course too:** this page is a short version of [Microsoft's module](https://learn.microsoft.com/training/modules/certificate-services-root-issuing-authority/) for Windows Server 2025

## Decide First

| Choice | Example | Why it matters |
|---|---|---|
| CA names | `Example Root CA`, `Example Issuing CA 1` | You can't rename a CA. Don't use the server name |
| Web address for CA files | `http://pki.example.com/pki/` | It's in every certificate. Use a DNS name that you can move to another server. **Use `http`**, not `https` |
| Root lifetime | 20 years | An example. Shorter is fine |
| Issuing CA lifetime | 5 to 10 years | Renew it at **half** its life |
| Key | RSA 4096 or ECDSA P-384 | Check that your oldest devices support it |
| Where the CA key is | HSM, or software | An HSM is much safer. Follow its vendor's steps |
| Root CRL lifetime | 26 weeks | You must power on the root before it ends |

A CA can't issue a certificate that lasts longer than the CA itself.

**Don't put a CA on a domain controller.** Give it its own server.

## 1. Build the Root CA

1. Install Windows Server. **Don't join the domain. Don't connect it to the network.**
2. Set the final computer name. You can't change it later.
3. Check the clock against a trusted source. A wrong clock gives wrong certificates.
4. Before you install the CA, save this as `C:\Windows\CAPolicy.inf`, with *ANSI* encoding:

```ini
[Version]
Signature="$Windows NT$"
[Certsrv_Server]
RenewalKeyLength=4096
RenewalValidityPeriod=Years
RenewalValidityPeriodUnits=20
CRLPeriod=Weeks
CRLPeriodUnits=26
CRLDeltaPeriod=Days
CRLDeltaPeriodUnits=0
[AuthorityInformationAccess]
Empty=True
[CRLDistributionPoint]
Empty=True
```

`CRLDeltaPeriodUnits=0` turns off delta CRLs. An offline CA must not use them. Check that the file isn't really called `CAPolicy.inf.txt`.

5. Install the CA:

```powershell
Install-WindowsFeature ADCS-Cert-Authority -IncludeManagementTools

Install-AdcsCertificationAuthority `
    -CAType StandaloneRootCA `
    -CACommonName '<root-ca-name>' `
    -CryptoProviderName 'RSA#Microsoft Software Key Storage Provider' `
    -KeyLength 4096 `
    -HashAlgorithmName SHA256 `
    -ValidityPeriod Years `
    -ValidityPeriodUnits 20
```

## 2. Set Up the Root CA

Do this **before** the root signs anything.

**How long the issuing CA may last.** The normal value on a standalone CA is only **1 year**. If you forget this step, your issuing CA stops after a year.

```powershell
certutil -setreg CA\ValidityPeriod Years
certutil -setreg CA\ValidityPeriodUnits <years>
Restart-Service certsvc
certutil -getreg CA\ValidityPeriodUnits
```

**The web links.** Use the window. It's easy to make a mistake with the special characters in a command:

1. Open **Certification Authority**, right-click the CA, and choose **Properties > Extensions**.
2. Choose **CRL Distribution Point (CDP)**, and add the line below. Select **Include in the CDP extension of issued certificates**.

    ```text
    http://pki.example.com/pki/<CaName><CRLNameSuffix><DeltaCRLAllowed>.crl
    ```

3. Choose **Authority Information Access (AIA)**, and add the line below. Select **Include in the AIA extension of issued certificates**.

    ```text
    http://pki.example.com/pki/<CaName><CertificateName>.crt
    ```

4. Remove the other links from *issued certificates*. Keep the local folder, because the CA writes its CRL there.
5. Let it restart the service, then make a new CRL:

```powershell
certutil -crl
```

In these two lines, `<CaName>` and the other names in brackets are **not** for you to replace. Windows fills them in.

## 3. Build the Issuing CA

1. Install Windows Server on its own server, and join it to the domain.
2. Save `C:\Windows\CAPolicy.inf` **before** you install the CA:

```ini
[Version]
Signature="$Windows NT$"
[Certsrv_Server]
LoadDefaultTemplates=0
```

This stops the CA from offering all default templates on the first day.

3. Install it. This makes a **request file**, because the root must sign it:

```powershell
Install-WindowsFeature ADCS-Cert-Authority -IncludeManagementTools

Install-AdcsCertificationAuthority `
    -CAType EnterpriseSubordinateCA `
    -CACommonName '<issuing-ca-name>' `
    -CryptoProviderName 'RSA#Microsoft Software Key Storage Provider' `
    -KeyLength 4096 `
    -HashAlgorithmName SHA256 `
    -OutputCertRequestFile 'C:\CAConfig\IssuingCA.req'

Get-FileHash C:\CAConfig\IssuingCA.req
```

Write the hash down on paper. You'll compare it on the root CA.

## 4. Sign It on the Root CA

Do this with two people, and write down what you do.

1. Carry `IssuingCA.req` to the root CA on a clean USB drive that you use only for this.
2. Compare the hash, look inside the file, and send it to the CA:

```powershell
Get-FileHash IssuingCA.req
certutil -dump IssuingCA.req
certreq -submit IssuingCA.req IssuingCA.cer
```

3. The answer is **pending**, with a request number. **That's normal.** The root waits for your approval.
4. In **Certification Authority > Pending Requests**, right-click the request, and choose **All Tasks > Issue**.
5. Get the certificate, and make a new CRL:

```powershell
certreq -retrieve <request-id> IssuingCA.cer
certutil -crl
certutil -getcrl RootCA.crl
certutil -ca.cert RootCA.cer
```

6. Check the end date, the name and the two web links **before** you leave the root CA:

```powershell
certutil -dump IssuingCA.cer
certutil -verify IssuingCA.cer RootCA.cer
certutil -verify RootCA.crl RootCA.cer IssuingCA.cer
Get-FileHash RootCA.cer, RootCA.crl, IssuingCA.cer
```

7. [Back up the root CA](../../operations/backup-restore/index.md) now, on separate media.
8. Shut the root CA down, and lock it away.

## 5. Publish the Files

From a computer in the domain, as a member of *Enterprise Admins*:

```powershell
certutil -dspublish -f RootCA.cer RootCA
certutil -dspublish -f IssuingCA.cer SubCA
certutil -dspublish -f RootCA.crl
```

Now all domain computers will trust the root. That takes a while: Active Directory must replicate, and the computers must refresh their policy.

Then copy the files to the web server:

- **The file names must be exactly the names in the certificate.** Read them with `certutil -dump IssuingCA.cer`, and rename the files.
- Computers must be able to download them **without signing in**.
- For delta CRLs, the file name has a `+`. IIS blocks that until you turn on *Allow double escaping*, only for this folder.

## 6. Start the Issuing CA

```powershell
certutil -addstore -f Root RootCA.cer
certutil -installcert IssuingCA.cer
Start-Service certsvc
Get-Service certsvc
```

Then, **before it issues anything**:

1. Set the CDP and AIA links, the same way as in [step 2](#2-set-up-the-root-ca). Here, you may also keep the `ldap` links for domain computers.
2. Set how long CRLs last. This is Microsoft's example: a full CRL every 7 days, a delta every day, and 12 hours of spare time.

```powershell
certutil -setreg CA\CRLPeriod Days
certutil -setreg CA\CRLPeriodUnits 7
certutil -setreg CA\CRLOverlapPeriod Hours
certutil -setreg CA\CRLOverlapUnits 12
certutil -setreg CA\CRLDeltaPeriod Hours
certutil -setreg CA\CRLDeltaPeriodUnits 24
certutil -setreg CA\CRLDeltaOverlapPeriod Hours
certutil -setreg CA\CRLDeltaOverlapUnits 12
Restart-Service certsvc
certutil -crl
```

3. **Make a job that copies new CRLs to the web server.** The CA writes them to a folder. It doesn't copy them to `http` links.
4. Turn on [auditing](../../security/access-control/index.md#turn-on-auditing), and go through the [hardening list](../../security/hardening/index.md).

## 7. Offer the First Template

1. Open **Certificate Templates** (`certtmpl.msc`), right-click *Web Server*, and choose **Duplicate Template**.
2. **Compatibility:** choose the oldest Windows version that you still use. *Windows Server 2016* and *Windows 10* are the highest.
3. **General:** give it a name. Write down the **template name**, not only the display name.
4. **Subject Name:** choose *Build from this Active Directory information* when you can. See the warning below.
5. **Security:** give *Read* and *Enroll* only to a small test group.
6. Offer it on the CA. Use the **template name**, without spaces:

```powershell
Add-CATemplate -Name "<template-name>" -WhatIf
Add-CATemplate -Name "<template-name>"
Get-CATemplate
```

!!! danger "Supply in the request is a risk"
    With this setting, the person who asks chooses the name in the certificate. If the template also allows **sign-in**, they can become any user, even a domain administrator. For web servers that need it: allow only *Server Authentication*, a small group, and approval by a manager. See [Hardening](../../security/hardening/index.md#check-the-templates).

## 8. Let Computers Enroll by Themselves

1. On the template, also give **Autoenroll** to the computers.
2. In a Group Policy, go to **Computer Configuration > Policies > Windows Settings > Security Settings > Public Key Policies**.
3. Open **Certificate Services Client - Auto-Enrollment**, and choose **Enabled**.
4. Select **Renew expired certificates, update pending certificates, and remove revoked certificates**, and **Update certificates that use certificate templates**.
5. Test it on one computer:

```powershell
gpupdate /force
certutil -pulse
```

Windows looks for work every **8 hours**, and renews in the **last 20%** of the lifetime. So set the *renewal period* on the template to more than 8 hours, and less than 20% of the validity. See [Microsoft](https://learn.microsoft.com/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/approval-required-certificate-renewals-autoenrollment).

## Verify

Test with a **new test certificate**, on one computer in the domain and one outside it:

```powershell
certutil -verify -urlfetch <test-certificate>.cer
```

- [ ] The chain ends at your root, and there are no errors
- [ ] The CRL and the CA certificate come from your `http` link
- [ ] `pkiview.msc` shows **OK** for each CA
- [ ] The root CA is off, and backed up. You [tested a restore](../../operations/backup-restore/index.md)
- [ ] There's a date in the calendar for the next root CRL, and for the renewal of the issuing CA

## See also

- [How it works](../../architecture/how-it-works/index.md)
- [Hardening](../../security/hardening/index.md)
- [Health checks](../../operations/health-checks/index.md)
- [Microsoft: design of a PKI](https://learn.microsoft.com/windows-server/identity/ad-cs/pki-design-considerations)
