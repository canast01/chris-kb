---
tags:
  - san
  - security
description: "Lower the risk of running Cisco DCNM after support ended: isolate it, install the last Cisco updates, and limit who can log in."
---
# Cisco DCNM — Security Hardening

<div class="kb-summary">
Lower the risk of running DCNM after support ended: isolate it, install the last updates, and limit who can log in.

*Applies to: Cisco DCNM 11.5 (SAN)*
</div>

```d2
direction: down
a: "Limit the network"
b: "Install Cisco's last updates"
c: "Limit the accounts"
d: "Encrypt every login"
e: "Send logs to another system"
f: "Set a date to move"
a -> b
b -> c
c -> d
d -> e
e -> f
```

!!! danger "Cisco no longer supports DCNM"
    Support for 11.5 [ended on **April 30, 2026**](https://www.cisco.com/c/en/us/products/collateral/cloud-systems-management/prime-data-center-network-manager/data-center-network-11-5-x-eol.html). **There are no more fixes or security updates.** Plan your move to [Nexus Dashboard](../../nexus-dashboard/index.md), and use this page only until then.

!!! note "What was checked"
    These facts come from published excerpts of Cisco's DCNM 11.x guides. Nothing here was run on a real DCNM server.

## Before you begin

- **Access:** a DCNM administrator, and your firewall team
- **Storage traffic:** DCNM isn't in the storage path. If it stops, hosts keep their storage
- **Changes:** get approval, and agree on a time, before you change anything

!!! danger "The real fix is to replace it"
    DCNM holds logins for every switch, and **new security holes won't be fixed**. These steps lower the risk. They don't remove it. Tell your security team that it's still running, and get the risk accepted in writing, with an end date.

## Limit the Network

- Only let administrators' computers reach it, on **443** for the web page and **22** for SSH
- Never let it be reached from the internet
- Between DCNM and the switches, only allow the ports in [Cisco's list](https://www.cisco.com/c/en/us/td/docs/dcn/dcnm/1154/installation/san/cisco-dcnm-san-install-upgrade-guide-1154/running_dcnm_behind_firewall.html)
- Do this on **your firewall**. Cisco says not to change the appliance's built-in firewall rules
- With two appliances, don't put a firewall between them

## Install Cisco's Last Updates

!!! warning "Don't use yum on the appliance"
    Cisco fixed the appliance with its own update files. Older versions of this page told you to run `yum update`, and to turn off services. That could break DCNM, and no one can support it now.

| Your version | Update to look for | What it fixes |
|---|---|---|
| **11.5(1)** or **11.5(2)** | Maintenance update for **log4j2** | CVE-2021-44228 and CVE-2021-45046 |
| **11.5(4)** | Maintenance update for **Spring4Shell** | CVE-2022-22965 |

Back up first, and plan a time. See [Cisco's steps for 11.5(4)](https://www.cisco.com/c/en/us/td/docs/dcn/dcnm/1154/installation/san/cisco-dcnm-san-install-upgrade-guide-1154/installing-smu.html), and check whether the file can still be downloaded. If a virtual machine, take a snapshot too.

If DCNM runs on **your own** Windows or Linux server, that system still gets updates from its maker. Test them first.

## Limit the Accounts

- Give each person their own account, with the lowest role that works. See [Access Control](access-control.md)
- Change every default or shared password, and keep them in a password vault. See [Authentication](authentication.md#change-the-appliances-passwords)
- Don't install other software on the appliance. Cisco says not to add a desktop or VNC

## Encrypt Every Login

- Use **SNMPv3** with **SHA_AES** to the switches. Remove old community strings when nothing else uses them
- Use LDAP on port **636**, with SSL
- Install a CA-signed certificate. See [Encryption](encryption.md)
- Send switch backups with SFTP or SCP, not TFTP

## Watch It From Outside

Don't rely on DCNM to report its own problems. Send the **switches'** logs and alerts to your normal monitoring too, so that you still see faults if DCNM is down.

## Verify

- A computer outside the allowed list can't open the web page
- Nobody uses a shared or default password
- Your security team knows about it, and there's a date to turn it off

## See also

- [Cisco DCNM — Access Control](access-control.md)
- [Nexus Dashboard — Security](../../nexus-dashboard/security/index.md)
