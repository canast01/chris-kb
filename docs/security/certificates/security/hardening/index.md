---
tags:
  - security
description: "Find and fix unsafe certificate templates and CA settings in AD CS, protect the CA server, and set up web servers safely."
---
# Certificates — Hardening

<div class="kb-summary">
A checklist to protect your certificate authority. Start with the templates, because attackers do too.

*Applies to: Active Directory Certificate Services (AD CS) on Windows Server, OpenSSL 3, and public certificates*
</div>

```d2
direction: right
t: "Templates\nwho may ask for what"
c: "CA settings"
w: "Old web pages"
s: "The server"
t -> c -> w -> s
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** CA administrator, and *Domain Admins* or rights on the templates
- **Changes:** a change to a template or to the CA can stop renewals. First look who uses it, then test
- **Names:** replace anything in `<angle_brackets>` with your own value

## The Most Important Checks

Attackers look for these mistakes, because each one can give them the whole domain. The names (ESC1 and so on) are used by Microsoft and by security tools.

| Mistake | What to do |
|---|---|
| **ESC1:** a template with *Supply in the request*, sign-in, and enrollment for many people | Turn one of them off. [Steps](#check-the-templates) |
| **ESC2:** a template for *Any purpose*, or without a purpose | Give it one purpose |
| **ESC3:** many people can get an *Enrollment Agent* certificate | A small group, and approval |
| **ESC4:** normal users can change a template | Remove *Write* and *Full Control*, and check the owner |
| **ESC6:** the CA takes names from the request for **all** templates | [Turn the flag off](#check-the-ca-settings) |
| **ESC7:** normal users can manage the CA | [Remove these rights](../access-control/index.md#see-who-has-rights) |
| **ESC8:** the enrollment web pages accept forwarded sign-ins | [Remove them](#remove-the-old-web-pages) |
| **ESC11:** requests without encryption | [Turn the flag on](#check-the-ca-settings) |
| **ESC15:** a missing Windows update | Install the updates: [CVE-2024-49019](https://msrc.microsoft.com/update-guide/advisory/CVE-2024-49019) |

*Microsoft Defender for Identity* can [find these by itself](https://learn.microsoft.com/defender-for-identity/security-posture-assessments/certificates), if there's a sensor on the CA.

## Check the Templates

First, list what the CA offers. **Remove everything that nobody uses:**

```powershell
Get-CATemplate
Remove-CATemplate -Name "<template-name>" -WhatIf
```

Then open each one in `certtmpl.msc`. It's dangerous if **all** of these are true:

- [ ] **Subject Name:** *Supply in the request*
- [ ] **Extensions:** the purposes include *Client Authentication*, *Smart Card Logon* or *Any Purpose*
- [ ] **Security:** *Enroll* for *Domain Users*, *Domain Computers* or *Authenticated Users*
- [ ] **Issuance Requirements:** no approval by a manager

Fix at least one. Best is to turn off *Supply in the request*. Then look which certificates [were already issued](../../operations/cli-reference/index.md#list-certificates-from-the-ca) with it. They keep working after your change.

## Check the CA Settings

These two only read:

```powershell
certutil -getreg policy\EditFlags
certutil -getreg CA\InterfaceFlags
```

| Flag | It should be |
|---|---|
| `EDITF_ATTRIBUTESUBJECTALTNAME2` | **Off** (not in the list) |
| `IF_ENFORCEENCRYPTICERTREQUEST` | **On** (in the list) |

Write down the old values. Find out why it was changed, then fix it in an agreed time:

```powershell
certutil -setreg policy\EditFlags -EDITF_ATTRIBUTESUBJECTALTNAME2
certutil -setreg CA\InterfaceFlags +IF_ENFORCEENCRYPTICERTREQUEST
Restart-Service certsvc
```

After the first change, the names must be **in the request file**, not in an extra attribute.

## Remove the Old Web Pages

Does anyone still use `https://<ca>/certsrv`? If not, remove it:

```powershell
Get-WindowsFeature ADCS* | Where-Object Installed
Uninstall-AdcsWebEnrollment -WhatIf
```

If you must keep it, or the *Enrollment Web Service*: only HTTPS, turn on **Extended Protection**, and turn off NTLM in IIS. NDES needs the same care.

## Protect the Server

- [ ] The CA has its own server, and nothing else runs on it
- [ ] Only PKI administrators can sign in, from an admin computer
- [ ] Windows updates every month
- [ ] The [audit log](../access-control/index.md#turn-on-auditing) goes to another system
- [ ] The backup is encrypted, and only a few people can read it
- [ ] The root CA is off, and was never on the network
- [ ] For a virtual CA: the administrators of the virtual platform can copy it. Protect them the same way

## CRLs

- [ ] The new CRL comes well before the old one ends
- [ ] At least two web servers give out the files
- [ ] [A script checks them](../../operations/scripts/index.md#check-a-crl)

## Web Servers

- [ ] TLS 1.2 and 1.3 only. See [Encryption](../encryption/index.md#tls-versions)
- [ ] The server sends the intermediate
- [ ] A *CAA* record in your public DNS says which CAs may issue for you
- [ ] Someone gets a message when a new public certificate for your domain appears in the public logs
- [ ] **OCSP stapling:** only if the certificate has an OCSP link. Check it:

```bash
openssl x509 -in app.crt -noout -ocsp_uri
```

No output means no link. Then turn stapling off. For nginx, it does nothing except write a warning.

!!! warning "Don't pin certificates"
    If a program accepts only one exact certificate, it breaks at each renewal. If you must, pin the public key of your **own** CA, and plan the change.

## Verify

Test with a normal user account, in the test environment:

- [ ] They can't get a certificate with another person's name
- [ ] They can't change a template
- [ ] `/certsrv` doesn't answer any more
- [ ] Autoenrollment still works

## See also

- [Access control](../access-control/index.md)
- [Microsoft: certificate checks](https://learn.microsoft.com/defender-for-identity/security-posture-assessments/certificates)
- [Build a CA](../../deploy/pki-deployment/index.md)
