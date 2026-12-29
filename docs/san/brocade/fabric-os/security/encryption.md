---
tags:
  - san
  - security
description: "Protect Brocade switch management and links: HTTPS certificates, strong SSH and TLS settings, SNMPv3, and encryption between switches."
---
# FabricOS — Encryption

<div class="kb-summary">
Protect management traffic and links: HTTPS certificates, strong SSH and TLS, SNMPv3, and encryption between switches.

*Applies to: Brocade Fabric OS 9.x*
</div>

```d2
direction: right
adm: "Admin computer"
mon: "Monitoring server"
s1: "Switch A"
s2: "Switch B"
h: "Host or array"
adm -> s1: "SSH and HTTPS"
s1 -> mon: "SNMPv3, secure Syslog"
s1 -> s2: "Can be encrypted"
h -> s1: "Not encrypted by the switch"
```

!!! note "What was checked"
    The facts come from Broadcom's Fabric OS 9.2.x administration guide and command reference. Nothing here was run on a real switch. Other versions can differ, so check yours with `help <command>`.

## Before you begin

- **Approval:** use a change window, and work on **one fabric at a time**
- **Way back in:** test the serial console login first. Keep a second session open while you work
- **Backup:** save the settings with `configupload -all`

## What's Protected

| Traffic | How to protect it |
|---|---|
| Command line | SSH. Block Telnet |
| Web Tools and REST | HTTPS with your own certificate. Block HTTP |
| Monitoring | SNMPv3 with a password **and** encryption |
| Logs | Secure Syslog |
| File transfers | SCP or SFTP, not FTP |
| Between two switches | In-flight encryption, if the ports support it |
| Host to switch | Not covered by in-flight encryption |

## SSH and TLS Settings

```bash
seccryptocfg --show
seccryptocfg --lstemplates
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Fabric OS has ready-made sets of settings. **`default_strong`** is the secure one. You can compare your switch with it, without changing anything:

```bash
seccryptocfg --verify default_strong
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

!!! warning "Stronger settings can break old tools"
    Applying a set restarts SSH or HTTPS. Older SANnav versions, scripts and monitoring may not be able to connect afterward. List what connects to the switch, check that each one supports the new settings, and try one switch first.

## HTTPS Certificate

```bash
seccertmgmt show -cert https -verbose
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

To use your own certificate:

1. Make the request: `seccertmgmt generate -csr https`. It asks for the names
2. Send the request file out: `seccertmgmt export -csr https`
3. Get it signed by your certificate authority
4. Load the authority's certificate: `seccertmgmt import -ca -server https`
5. Load the switch's certificate: `seccertmgmt import -cert https`

HTTPS starts by itself once the certificate is loaded. The commands ask for what they need, so **don't put a password on the command line**.

!!! warning "A new request deletes the old ones"
    Making a request deletes **all** existing requests on the switch, and uses a lot of processor time. Check that nobody is waiting for one to be signed.

Then check it from another computer. This only reads:

```bash
openssl s_client -connect <switch-name>:443 -servername <switch-name> </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -enddate
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Write down the end date, and set a reminder at least 30 days before.

## SNMPv3

```bash
snmpconfig --show snmpv3
snmpconfig --show snmpv1
snmpconfig --show seclevel
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

- Use **SHA512** for the password and **AES256** for encryption, if your monitoring supports them. From 9.2.0, Broadcom has marked MD5 and SHA as outdated, and says **you must move to SHA512 before the next major version**
- Look for `noAuth` or `noPriv`. They mean that there's no password check or no encryption
- Move all your monitoring to SNMPv3 **before** you turn off SNMPv1. Otherwise you'll lose alerts

## Encryption Between Switches

Fabric OS can encrypt links between two Brocade switches. It's off by default, and needs no extra license. **Only some ports support it**, and there are limits for each model.

`portcfgencrypt` changes a live link. Check Broadcom's limits for both switches, set up the login between them first, and do it in a change window with another link working.

This protects data **on the cable**. It doesn't encrypt data stored on the array.

## Verify

- `seccertmgmt show -cert https` lists your certificate
- Telnet and HTTP are refused from another computer
- SNMPv3 alerts arrive, and nothing uses SNMPv1

## See also

- [Hardening](hardening.md)
- [Access Control](access-control.md)
- [TLS Certificates](../../../../security/index.md)
