---
tags:
  - san
  - security
description: "Encryption on Cisco MDS: SSH keys and ciphers, SNMPv3, TLS for logs and NX-API, and encrypted links between switches and sites."
---
# Cisco MDS — Encryption

<div class="kb-summary">
What a Cisco MDS switch can encrypt, and what it doesn't.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

```d2
direction: down
q: "What do you want\nto protect?" {shape: diamond}
a: "Management:\nSSH, SNMPv3, TLS"
b: "Links between switches:\nTrustSec FC link encryption"
c: "Links over IP (FCIP):\nIPsec"
d: "Data on disk:\non the array or host"
q -> a
q -> b
q -> c
q -> d
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for NX-OS 9.x, read in December 2026. **Nothing was run on a real switch.** Try everything on a test switch first. In the examples, VSAN `10` is fabric A.

## Before you begin

- **Access:** `network-admin`, and a console session
- **Changes:** **new SSH keys end the SSH service for a moment.** Encryption on a link needs an outage of that link
- **Names:** replace anything in `<angle_brackets>`, and the example VSANs, ports and names, with your own

## What's Encrypted?

| Traffic | By default |
|---|---|
| SSH, SCP, SFTP | Yes |
| SNMPv3 | Yes, if you use `priv` |
| Logs | **No**, unless you use `secure` |
| Data from a host to its storage | **No** |
| Data between switches | **No**. You can turn it on for some ports |

**Zones don't encrypt anything.** They only decide who may talk to whom.

## SSH Keys

The default key can be only **1024** bits long. Look at yours:

```text
show ssh key
```

To make a new one, use the **console**, because SSH stops:

```text
configure terminal
no feature ssh
ssh key rsa 2048 force
feature ssh
end
show ssh key
copy running-config startup-config
```

From 8.4(1) you can go up to 4096. Afterwards, every computer warns that the key changed. **Compare it with the one on the console**, and then update the backup server and Nexus Dashboard.

## SSH Ciphers

New versions use strong ones by default. **`ssh ciphers all` and similar commands turn the weak ones on again.** To see if someone did that:

```text
show running-config all | include ssh
```

If you find them, remove them with `no`, such as `no ssh ciphers all`. Test your tools afterwards. More: [SSH](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/security/cisco-mds-9000-nx-os-security-configuration-guide-9x/ssh_services.html).

**9.5(1)** adds a key exchange for SSH that quantum computers shouldn't be able to break.

## SNMPv3

```text
configure terminal
snmp-server user <name> network-operator auth sha <password> priv aes-128 <password>
end
```

`aes-128` matters. Before 8.5(1), the default was DES, which is weak. Check old accounts with `show snmp user`.

## TLS

- **Logs:** `logging server <name> 5 secure`, from 9.2(1). The switch must trust the certificate of the server
- **NX-API:** use only HTTPS, on port 8443. Replace the built-in certificate with one from your company

Write down when each certificate ends.

## Links Between Switches

**TrustSec FC link encryption** encrypts everything on a link between two MDS switches. It uses AES-GCM keys that you set on both sides.

- Not every port and speed can do it. Look in the [guide](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/security/cisco-mds-9000-nx-os-security-configuration-guide-9x/configuring_cts_fc_link_encryption.html) and in the release notes for your model
- Both ends need the same keys and the same mode
- Do one link of a port channel at a time, and check it before the next one
- Keep the keys in your password safe. Without them you can't set up the link again

Use it when a link leaves your building.

## Links Between Sites over IP

FCIP doesn't encrypt anything by itself. Use IPsec on switches that support it, or a VPN on your routers.

```text
configure terminal
feature crypto ike
feature crypto ipsec
end
```

Then follow Cisco's [IPsec guide](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/configuration/security/cisco-mds-9000-nx-os-security-configuration-guide-9x/configuring_ipsec_network_security.html). **Its examples use 3DES and MD5. Don't copy those.** Choose AES and SHA.

## Data on Disk

The switch doesn't do this. Use the encryption of the array, or of the host.

## Verify

- `show ssh key` shows 2048 bits or more
- `show snmp user` shows AES for every account
- On the log server, messages arrive on TCP 6514
- For an encrypted link, `show interface` shows it, and no errors grow

## See also

- [Hardening](hardening.md)
- [Authentication](authentication.md)
- [Integrations](../architecture/integrations.md)
