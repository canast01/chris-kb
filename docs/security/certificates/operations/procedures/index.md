---
tags:
  - operations
  - security
description: "Daily certificate tasks step by step: request, install, renew, revoke, export and find certificates on Windows and Linux."
---
# Certificates — Procedures

<div class="kb-summary">
The most common certificate tasks, step by step: request, install, renew and revoke.

*Applies to: Active Directory Certificate Services (AD CS) on Windows Server, OpenSSL 3, and public certificates*
</div>

```d2
direction: right
k: "Key and request\non the server"
c: "CA issues"
i: "Install"
v: "Check the\nreal server"
k -> c -> i -> v
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** administrator of the server that gets the certificate. To revoke: *Issue and Manage Certificates* on the CA
- **Changes:** a wrong certificate on a live server causes an outage. Keep the old files until the new ones work
- **Names:** replace anything in `<angle_brackets>` with your own value

## Request a Certificate on Linux

1. Make a key and a request. Put **all** names in `subjectAltName`:

```bash
umask 077
openssl req -new -newkey ec -pkeyopt ec_paramgen_curve:P-256 -noenc \
  -keyout app.key -out app.csr -subj "/CN=app.example.com" \
  -addext "subjectAltName=DNS:app.example.com,DNS:app"
```

For an old device that needs RSA, use `-newkey rsa:2048` instead, and leave out `-pkeyopt`.

2. Check the names before you send it:

```bash
openssl req -in app.csr -noout -verify -text | grep -A1 "Alternative Name"
```

3. Send **only `app.csr`** to the CA. The key stays on the server.

## Request a Certificate on Windows

**With the window:** open `certlm.msc`, right-click **Personal**, and choose **All Tasks > Request New Certificate**. Your computer needs *Enroll* on the template.

**With a file**, if you need other names:

1. Save this as `request.inf`:

```ini
[Version]
Signature="$Windows NT$"
[NewRequest]
Subject="CN=app.example.com"
KeyLength=2048
HashAlgorithm=sha256
ProviderName="Microsoft Software Key Storage Provider"
MachineKeySet=TRUE
Exportable=FALSE
RequestType=PKCS10
[Extensions]
2.5.29.17="{text}"
_continue_="DNS=app.example.com&"
_continue_="DNS=app&"
[RequestAttributes]
CertificateTemplate=<template-name>
```

2. Make the request, send it, and install the answer:

```powershell
certreq -new -machine request.inf app.req
certreq -submit -config "<ca-host>\<ca-name>" app.req app.cer
certreq -accept -machine app.cer
```

If the answer is **pending**, a manager must approve it. Then get it with `certreq -retrieve <request-id> app.cer`.

## Approve or Refuse a Request

1. On the CA, open **Certification Authority > Pending Requests**.
2. Check **who** asks, **which names**, and which template. Ask the owner if you aren't sure.
3. Right-click the request, and choose **All Tasks > Issue** or **Deny**.

## Install It on a Linux Web Server

1. Put your certificate **first**, then the intermediate. Leave out the root:

```bash
cat app.crt issuing-ca.crt > fullchain.pem
openssl verify -CAfile root-ca.crt -untrusted issuing-ca.crt \
  -purpose sslserver -verify_hostname app.example.com app.crt
```

2. Check that the key belongs to it. See [Match a key](../cli-reference/index.md#match-a-key-and-a-certificate).
3. Keep a copy of the old files. Copy the new ones, and let only `root` read the key.
4. Test the settings, then reload. A reload doesn't drop connections:

```bash
sudo nginx -t && sudo systemctl reload nginx
```

5. [Check the real server](#check-the-real-server).

## Install It on IIS

1. In **IIS Manager**, open the site, then **Bindings**.
2. Choose the `https` line, then **Edit**, and pick the new certificate.
3. Compare the thumbprint, because the old and new names look the same:

```powershell
netsh http show sslcert
```

A renewed certificate has a **new thumbprint**. Some programs keep using the old one until you change them.

## Check the Real Server

```bash
openssl s_client -connect app.example.com:443 -servername app.example.com \
  -verify_hostname app.example.com -verify_return_error \
  -CAfile root-ca.crt </dev/null 2>&1 | grep -E "Verif|verify error"
```

Good: `Verification: OK` and `Verified peername: app.example.com`. Do it for **every** server behind a load balancer. For a public certificate, leave out `-CAfile`.

## Renew a Certificate

1. Start at two thirds of the lifetime. Then there's time if something fails.
2. Make a **new key** and a new request, the same way as the first time.
3. Install it, and check the real server.
4. Remove the old certificate after some days.

On Windows with autoenrollment, that's automatic. Look for it now with `certutil -pulse`.

## Revoke a Certificate

!!! danger "Only a hold can be undone"
    Servers that still use it can have an **outage**. If the key is stolen, call the security team first. Then **replace, and revoke right after that**. Your security team decides if you must revoke before the new one is ready.

1. Find the certificate. Write the user name **after the backslash in capitals**, or [the search can miss it](https://learn.microsoft.com/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/certutil-view-not-return-issued-certificate):

```powershell
certutil -view -restrict "Disposition=20,RequesterName=<domain>\<USER>" -out "RequestID,SerialNumber,CommonName,NotAfter"
```

2. Revoke it with the right reason:

| Number | Reason |
|---|---|
| 1 | The private key is, or may be, stolen |
| 3 | The person or server isn't part of the company any more |
| 4 | Replaced by a new certificate |
| 5 | Not needed any more |
| 6 | On hold. The only one that you can undo |

```powershell
certutil -revoke <serial-number> <reason-number>
certutil -CRL
```

3. **Copy the new CRL to the web server**, if that isn't automatic.
4. Check from a client. It can use its old copy until that ends:

```powershell
certutil -verify -urlfetch <certificate>.cer
```

For Let's Encrypt: `sudo certbot revoke --cert-name <name> --reason keycompromise`. For other public CAs, use their website.

## Export a Certificate with Its Key

Only do this when you must. Everyone with this file and its password can pretend to be your server.

```powershell
$pw = Read-Host "Password for the file" -AsSecureString
Export-PfxCertificate -Cert Cert:\LocalMachine\My\<thumbprint> -FilePath C:\<safe-folder>\app.pfx -Password $pw
```

Send the password another way than the file. Delete the file when you're done. Is the key *not exportable*? Then make a new certificate on the other server.

## Find All Certificates

| Where | How |
|---|---|
| Issued by your CA | [List from the CA](../cli-reference/index.md#list-certificates-from-the-ca) |
| On a Windows server | [Report script](../scripts/index.md#report-for-windows-servers) |
| On a server in the network | [Expiry check](../health-checks/index.md#check-the-real-servers) |
| Public, for your domain | Search on [crt.sh](https://crt.sh/). It shows public logs |
| All networks | [Venafi](../../../products/venafi/operations/procedures/index.md), or a network scan |

**Ask the network and security teams before you scan.** A scan can set off alarms, and old devices can stop working.

## Renew the Certificate of a CA

Do this at **half** of its lifetime. A CA can't issue certificates that last longer than itself.

1. Back up the CA.
2. Right-click the CA, and choose **All Tasks > Renew CA Certificate**. The service stops for a while.
3. **New key or the same key?** The same key is easier. Take a new key if the old one is weak or old, or if the CRL is very large.
4. For an issuing CA: carry the request to the root CA, and [sign it there](../../deploy/pki-deployment/index.md#4-sign-it-on-the-root-ca).
5. Publish the new files. They have a number in the name, like `(1)`. **Keep the old files too**, because old certificates still need them.
6. For a root: [distribute it](../certificate-trust/index.md) to all computers **before** you use it.

See [Microsoft's steps](https://learn.microsoft.com/windows-server/identity/ad-cs/renew-root-ca-certificate).

## Verify

- [ ] The real server shows the new date and the right names
- [ ] It works from a computer that never used it before
- [ ] The owner and the end date are in your list
- [ ] No copies of the private key are left in download folders

## See also

- [Commands](../cli-reference/index.md)
- [Common issues](../../troubleshooting/common-issues/index.md)
- [Microsoft: request and renew](https://learn.microsoft.com/windows-server/identity/ad-cs/request-renew-certificates-certificates-mmc)
