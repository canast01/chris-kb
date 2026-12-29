---
tags:
  - security
  - troubleshooting
search:
  boost: 1.5
description: "Fix common certificate problems: expired, not trusted, missing intermediate, wrong name, revocation errors, enrollment and renewal failures."
---
# Certificates — Common Issues

<div class="kb-summary">
Find your problem in the table, and fix it with a few steps.

*Applies to: Active Directory Certificate Services (AD CS) on Windows Server, OpenSSL 3, and public certificates*
</div>

```d2
direction: down
e: "Certificate error"
d: "Date?"
n: "Name?"
c: "Chain?"
r: "Revocation?"
e -> d
e -> n
e -> c
e -> r
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** a computer with `openssl`. For the fix, administrator of the server or the CA
- **Changes:** read the error first. **Never turn off the certificate check** to make it go away
- **Names:** replace anything in `<angle_brackets>` with your own value

## Find Your Problem

| What you see | Go to |
|---|---|
| "Expired" | [The certificate has ended](#the-certificate-has-ended) |
| "Not trusted", or "unknown issuer" | [It isn't trusted](#it-isnt-trusted) |
| It works in a browser, but not in a program | [The intermediate is missing](#the-intermediate-is-missing) |
| "Name doesn't match" | [The name is wrong](#the-name-is-wrong) |
| "Revocation" in the error | [The revocation check fails](#the-revocation-check-fails) |
| Many things fail at the same time | [Everything fails at once](#everything-fails-at-once) |
| A computer gets no certificate | [Enrollment fails](#enrollment-fails) |
| Let's Encrypt doesn't renew | [ACME fails](#acme-fails) |

Start with this. The error is in the line with `verify error`:

```bash
openssl s_client -connect <host>:443 -servername <host> -verify_hostname <host> \
  -verify_return_error </dev/null 2>&1 | grep -E "Verif|verify error"
```

For a certificate from your own CA, add `-CAfile root-ca.crt`.

## The Certificate Has Ended

1. Is it really the certificate, or the **clock** of the client?
2. Was it renewed, but not installed? Compare the file with the real server. Mostly, a **reload** is missing.
3. [Renew it](../../operations/procedures/index.md#renew-a-certificate), and check all servers behind the load balancer.
4. Then find out why nobody saw it. Add it to the [daily check](../../operations/health-checks/index.md).

## It Isn't Trusted

1. Look who issued it:

```bash
openssl s_client -connect <host>:443 -servername <host> </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer
```

2. **Issuer and subject are the same?** It's self-signed. Get a real certificate.
3. **Your own CA?** The computer doesn't have the root. See [Trust stores](../../operations/certificate-trust/index.md).
4. **An issuer that you don't know?** A security device can open the traffic, or someone is listening in. **Ask the security team** before you trust it.

## The Intermediate Is Missing

Count the certificates that the server sends:

```bash
openssl s_client -connect <host>:443 -servername <host> -showcerts </dev/null 2>/dev/null \
  | grep -c "BEGIN CERTIFICATE"
```

If it's **1**, the intermediate is missing. Put it after your certificate in the file, and reload. See [Install](../../operations/procedures/index.md#install-it-on-a-linux-web-server).

## The Name Is Wrong

1. See which names it has:

```bash
openssl s_client -connect <host>:443 -servername <host> </dev/null 2>/dev/null \
  | openssl x509 -noout -ext subjectAltName
```

2. Is it a completely different certificate? Then the server chose the wrong site. Check the settings for this name.
3. Is a name missing? Get a new certificate with **all** names. You can't add one later.
4. `*.example.com` is good for `app.example.com`. It isn't good for `example.com` or `a.b.example.com`.

## The Revocation Check Fails

On Windows, this shows each link and what's wrong with it:

```powershell
certutil -verify -urlfetch <certificate>.cer
```

- **Can't download:** a firewall, DNS, or the web server. The client needs port 80 to it.
- **The CRL is too old:** see below.
- **It's really revoked:** ask why, before you make a new one.

## Everything Fails at Once

Then it's mostly the **CRL**, or the certificate of a **CA**.

1. Look at the dates of the CRL on the web server. See [Check a CRL](../../operations/cli-reference/index.md#check-a-crl).
2. **CRL of the issuing CA too old?** Is the CA running? Make a new CRL, and **copy it to the web server**:

```powershell
Get-Service certsvc
certutil -CRL
```

3. **CRL of the root too old?** Power on the root CA, make a CRL there, and carry it over. The issuing CA may not start until then.
4. Windows keeps old CRLs for a while. A restart of the program can help.
5. Later: copy CRLs automatically, and [check them](../../operations/scripts/index.md#check-a-crl).

## Enrollment Fails

1. On the client, start it again, and look at the log:

```powershell
certutil -pulse
Get-WinEvent -FilterHashtable @{ LogName='Application'; ProviderName='Microsoft-Windows-CertificateServicesClient-AutoEnrollment','Microsoft-Windows-CertificateServicesClient-CertEnroll' } -MaxEvents 20 |
    Format-List TimeCreated, Id, Message
```

2. On the CA, look at **Failed Requests**. The reason is there.

| Reason | What to do |
|---|---|
| The template isn't supported by this CA (`0x80094800`) | [Offer it on the CA](../../deploy/pki-deployment/index.md#7-offer-the-first-template). Use the short name |
| Access denied, or no permission | *Read* and *Enroll* for the **computer**, not only for you |
| RPC server unavailable | [Ports](../../architecture/ports.md) 135 and 49152–65535, or the CA is off |
| The request waits | A manager must approve it |
| No request arrives at all | The Group Policy doesn't reach the computer. Check with `gpresult /r /scope computer` |
| It asks for a **new** certificate each time | The renewal period is 20% or more of the lifetime. [Fix the template](../../deploy/pki-deployment/index.md#8-let-computers-enroll-by-themselves) |

## The CA Doesn't Start

1. Look in the *Application* log, at the source *CertificationAuthority*.
2. **Can't check revocation:** the root CRL is too old or can't be reached. Publish a new one. Don't turn the check off.
3. **"Keyset does not exist" (`0x80090016`):** the CA can't find its key. Check the HSM first. Otherwise, follow [Microsoft's steps](https://learn.microsoft.com/troubleshoot/windows-server/certificates-and-public-key-infrastructure-pki/cs-cant-start-computer).
4. **The disk is full:** make space. Never delete the `.log` files of the database by hand. A good backup cleans them up.

## ACME Fails

1. Read `/var/log/letsencrypt/letsencrypt.log`.
2. Test without using up your limits: `sudo certbot renew --dry-run`.

| Reason | What to do |
|---|---|
| Can't connect on port 80 | Open it for **the whole internet**, or use the DNS check |
| 404 for the test file | The folder is wrong, or a rule in the web server catches it |
| It works for one server, not for another | All servers behind the name must have the file |
| DNS record not found | Wait longer after the change. Remove old records |
| Too many certificates | Wait. See [the limits](../known-issues.md#lets-encrypt) |
| It renewed, but the site shows the old one | The [reload](../../architecture/integrations/index.md#certbot-lets-encrypt) is missing |

## Verify

- [ ] The check at the top says `Verification: OK`
- [ ] It works from a computer that had the problem
- [ ] It can't happen again without an alert

## See also

- [Diagnostics](../diagnostics/index.md)
- [Error codes](../known-issues.md)
- [Escalation](../escalation/index.md)
