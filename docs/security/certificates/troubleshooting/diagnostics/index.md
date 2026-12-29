---
tags:
  - security
  - troubleshooting
search:
  boost: 1.5
description: "Find the cause of a certificate problem step by step: server, chain, name, revocation, client trust, AD CS enrollment and logs."
---
# Certificates — Diagnostics

<div class="kb-summary">
Find the cause step by step. All commands here only read, unless a line says something else.

*Applies to: Active Directory Certificate Services (AD CS) on Windows Server, OpenSSL 3, and public certificates*
</div>

```d2
direction: right
a: "1. What does\nthe server send?"
b: "2. Is it\ncorrect?"
c: "3. Is the CRL\ngood?"
d: "4. What does the\nclient trust?"
e: "5. The CA"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from the documentation of Microsoft, OpenSSL, Let's Encrypt and the CA/Browser Forum, read in December 2026. The `openssl` commands were run with test certificates on OpenSSL 3.6. **The Windows commands were not run on a real CA.** Test them first.

## Before you begin

- **Access:** a computer that has the problem. For the CA steps, a role on the CA
- **Changes:** most commands here only read. A warning marks the ones that change something
- **Names:** replace anything in `<angle_brackets>` with your own value

## 1. What Does the Server Send?

Save it, and look at it:

```bash
openssl s_client -connect <host>:443 -servername <host> -showcerts </dev/null > server.txt 2>&1
grep -E "Verif|verify error|Protocol|^ *[0-9] s:|^ *i:" server.txt
openssl x509 -in server.txt -noout -subject -issuer -dates -ext subjectAltName
```

- No certificate at all? The port, the firewall, or the TLS version. See [TLS versions](../../security/encryption/index.md#tls-versions).
- Repeat it **without** `-servername`. Another certificate? Then an old client without this function gets the wrong one.
- Repeat it for **each server** behind the load balancer, with its own address after `-connect`.

## 2. Is It Correct?

```bash
openssl verify -CAfile root-ca.crt -untrusted issuing-ca.crt \
  -purpose sslserver -verify_hostname <host> app.crt
```

This is what the output looks like:

```text title="Example output (test data)"
app.crt: OK
error 20 at 0 depth lookup: unable to get local issuer certificate
error 62 at 0 depth lookup: hostname mismatch
error 23 at 0 depth lookup: certificate revoked
```

The first line is good. The others are errors: [what they mean](../known-issues.md#openssl-errors).

Does the key belong to the certificate? See [Match a key](../../operations/cli-reference/index.md#match-a-key-and-a-certificate).

## 3. Is the CRL Good?

1. Read the link from the certificate:

```bash
openssl x509 -in app.crt -noout -ext crlDistributionPoints,authorityInfoAccess
```

2. Download it **from the computer with the problem**, and look at the dates and the signature. See [Check a CRL](../../operations/cli-reference/index.md#check-a-crl).

On Windows, one command does all of it:

```powershell
certutil -verify -urlfetch app.cer > verify.txt
```

Look for `Verified`, `Expired` and `Failed` at each link.

## 4. What Does the Client Trust?

**Windows.** Find your root, and compare the thumbprint:

```powershell
Get-ChildItem Cert:\LocalMachine\Root | Where-Object Subject -like "*<root-ca-name>*" | Format-List Subject, Thumbprint, NotAfter
```

**Linux.** This uses only the store of the system:

```bash
curl -sS -o /dev/null -w "%{http_code}\n" https://<host>/
```

**Does `curl` work, but the program doesn't?** Then the program has [its own list](../../operations/certificate-trust/index.md#programs-with-their-own-list).

**Windows shows TLS errors** in the *System* log, from the source *Schannel*.

For more detail on a Windows computer, turn on the *CAPI2* log. It gets large, so turn it off when you're done. **This changes a log setting:**

```powershell
wevtutil sl Microsoft-Windows-CAPI2/Operational /e:true
# Now make the error happen again, then read the log
Get-WinEvent -LogName Microsoft-Windows-CAPI2/Operational -MaxEvents 50 | Where-Object LevelDisplayName -eq 'Error' | Format-List TimeCreated, Id, Message
wevtutil sl Microsoft-Windows-CAPI2/Operational /e:false
```

## 5. Look at the CA

```powershell
Get-Service certsvc
certutil -ping
certutil -cainfo crlstate
certutil -getreg CA\ValidityPeriodUnits
Get-CATemplate
Get-WinEvent -FilterHashtable @{ LogName='Application'; ProviderName='Microsoft-Windows-CertificationAuthority' } -MaxEvents 20 | Format-List TimeCreated, Id, Message
```

Then open `pkiview.msc`. A red line shows a link that doesn't work, or a file that's too old.

**Which requests failed, and why?** See [the list from the CA](../../operations/cli-reference/index.md#list-certificates-from-the-ca).

**Does a certificate end sooner than you expect?** The CA takes the **shortest** of three: the template, the setting on the CA, and what's left of the CA's own certificate.

## 6. From the Client to the CA

```powershell
Test-NetConnection <issuing-ca-host> -Port 135
certutil -config "<issuing-ca-host>\<ca-name>" -ping
```

Port 135 is open, but the ping fails? Then the ports 49152–65535 are mostly blocked.

## Verify

- [ ] You can say in one sentence what's wrong, and where
- [ ] You saw it on the computer with the problem, not only on your own
- [ ] After the fix, step 1 and 2 are good

## See also

- [Common issues](../common-issues/index.md)
- [Error codes](../known-issues.md)
- [Escalation](../escalation/index.md)
