---
tags:
  - operations
  - security
description: "Tested openssl commands, and certutil, certreq, PowerShell and keytool commands to read, check, convert and manage certificates."
---
# Certificates CLI Reference

<div class="kb-summary">
The commands that you need most, for Linux, Windows and Java. Most of them only read.

*Applies to: Active Directory Certificate Services (AD CS) on Windows Server, OpenSSL 3, and public certificates*
</div>

```d2
direction: right
f: "A file"
s: "A server"
c: "The CA"
a: "openssl x509\ncertutil -dump"
b: "openssl s_client"
d: "certutil -view"
f -> a
s -> b
c -> d
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** for the CA commands, a role on the CA. For the machine store, local administrator
- **Changes:** most commands here only read. A warning marks the ones that change something
- **Names:** replace anything in `<angle_brackets>` with your own value

## Read a Certificate

```bash
openssl x509 -in app.crt -noout -subject -issuer -dates -serial
openssl x509 -in app.crt -noout -ext subjectAltName,extendedKeyUsage
openssl x509 -in app.crt -noout -fingerprint -sha256
openssl req -in app.csr -noout -subject -verify
```

On Windows:

```powershell
certutil -dump app.cer
Get-ChildItem Cert:\LocalMachine\My | Sort-Object NotAfter | Format-List Subject, DnsNameList, NotAfter, Thumbprint
```

## Look at a Server

```bash
openssl s_client -connect <host>:443 -servername <host> -showcerts </dev/null
openssl s_client -connect <host>:443 -servername <host> </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -enddate
```

- `-servername` is needed, because one server can have many certificates.
- `</dev/null` ends the connection. Without it, the command waits.
- For mail, add `-starttls smtp` with port 587.

## Check the Chain and the Name

```bash
openssl verify -CAfile root-ca.crt -untrusted issuing-ca.crt \
  -purpose sslserver -verify_hostname <host> app.crt
```

Good: `app.crt: OK`. What the errors mean: [Known issues](../../troubleshooting/known-issues.md#openssl-errors).

```powershell
certutil -verify -urlfetch app.cer
Get-ChildItem Cert:\LocalMachine\My\<thumbprint> | Test-Certificate -Policy SSL -DNSName <host>
```

## Check the End Date

```bash
openssl x509 -in app.crt -noout -checkend $((14 * 86400)) && echo "more than 14 days left"
```

The exit code is 0 if it's still good then, and 1 if not.

## Match a Key and a Certificate

```bash
KEY=$(openssl pkey -in app.key -pubout) && CERT=$(openssl x509 -in app.crt -noout -pubkey) \
  && [ -n "$KEY" ] && [ "$KEY" = "$CERT" ] && echo "MATCH" || echo "NO MATCH, or a file can't be read"
```

This works for RSA and for ECDSA.

## Check a CRL

```bash
curl -fsS -m 10 -o ca.crl "http://<crl-link>"
openssl crl -in ca.crl -noout -issuer -lastupdate -nextupdate -crlnumber
openssl crl -in ca.crl -noout -CAfile issuing-ca.crt
```

The last line must say `verify OK`. Is this one certificate revoked? For `-CRLfile`, the CRL must be a PEM file, so convert it first:

```bash
openssl crl -in ca.crl -out ca-crl.pem
openssl verify -crl_check -CRLfile ca-crl.pem -CAfile root-ca.crt \
  -untrusted issuing-ca.crt app.crt
```

## Convert

```bash
openssl x509 -in app.cer -out app.pem                     # DER or PEM to PEM
openssl x509 -in app.pem -outform DER -out app.cer        # PEM to DER
openssl pkcs12 -export -in app.crt -inkey app.key -certfile issuing-ca.crt -out app.pfx
openssl pkcs12 -in app.pfx -noout -info                   # look inside. It asks for the password
```

To take the key out of a PFX file, see [Backup and restore](../backup-restore/index.md#openssl-import-a-pkcs12-bundle).

`Export-Certificate` in PowerShell writes a **DER** file. For PEM, use `certutil -encode app.cer app.pem`.

## Java

```bash
keytool -list -cacerts
keytool -list -v -keystore <file>.p12
keytool -printcert -sslserver <host>:443
```

It asks for the password. Don't type it in the command.

## Windows Store

```powershell
certutil -store My
certutil -enterprise -viewstore Root
certutil -pulse
gpresult /r /scope computer
```

`certutil -pulse` starts autoenrollment. The others only read.

## The CA

```powershell
Get-Service certsvc
certutil -ping
certutil -cainfo
certutil -cainfo crlstate
Get-CATemplate
Get-CACrlDistributionPoint
Get-CAAuthorityInformationAccess
certutil -getreg CA\AuditFilter
certutil -getreg policy\EditFlags
```

## List Certificates from the CA

```powershell
# End in the next 30 days
certutil -view -restrict "Disposition=20,NotAfter>=now,NotAfter<=now+30:00" -out "RequestID,RequesterName,CommonName,NotAfter" csv

# Waiting for approval
certutil -view -restrict "Disposition=9" -out "RequestID,RequesterName,CommonName,SubmittedWhen" csv

# Failed or refused since yesterday
certutil -view -restrict "Disposition>=30,SubmittedWhen>=now-1:00" -out "RequestID,RequesterName,StatusCode,DispositionMessage" csv
```

The numbers: 9 waiting, 20 issued, 21 revoked, 30 failed, 31 refused.

`certutil -store CA` is something else: it shows the intermediate CAs that this computer knows.

## Commands That Change Something

!!! warning "Get approval first"
    | Command | What it does |
    |---|---|
    | `certutil -revoke` | Revokes a certificate. See [Procedures](../procedures/index.md#revoke-a-certificate) |
    | `certutil -CRL` | **Makes and publishes** a new CRL. It isn't a check |
    | `certutil -setreg` | Changes the CA. Needs a restart of `certsvc` |
    | `certutil -delstore` | Deletes a certificate from a store. With it, you can lose the link to the key |
    | `certutil -deleterow` | Deletes rows from the CA database. You can't undo it |
    | `certutil -dspublish` | Changes Active Directory for the whole forest |

## See also

- [Procedures](../procedures/index.md)
- [Scripts](../scripts/index.md)
- [Microsoft: certutil](https://learn.microsoft.com/windows-server/administration/windows-commands/certutil), [certreq](https://learn.microsoft.com/windows-server/administration/windows-commands/certreq_1)
