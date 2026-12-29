---
tags:
  - dell
  - security
description: "A RecoverPoint security checklist based on the vendor's secure deployment steps."
---
# RecoverPoint — Hardening

<div class="kb-summary">
A security checklist for RecoverPoint, based on the vendor's own secure setup steps.

*Applies to: RecoverPoint 4.1 guide. Check your own version*
</div>

!!! danger "Don't edit files on the appliance"
    An RPA is a closed appliance. **Don't change its Linux files**, such as the SSH or profile settings. That isn't in the vendor's guide, and it could break an upgrade or your support. Use the RecoverPoint menus.

```d2
direction: down
net: "Separate network"
pw: "New passwords and roles"
rem: "Remote support sign-in off"
san: "Zoning and masking"
log: "Logs sent elsewhere"
rev: "Check every three months"
net -> pw -> rem -> san -> log -> rev
```

## Before you begin

- **Access:** use your own account, with only the rights you need
- **Guide:** have Dell's guide for your **exact** product and version
- **Approval:** get change approval before you change anything
- **Records:** have an approved list of clusters, groups, copies, journals and owners

- **Way back:** write down each setting before you change it, and keep a working session open

## Checklist

| Area | Do this |
|---|---|
| **Web access** | Allow HTTPS only. In 4.1, plain HTTP is off by default on new installs |
| **Remote support sign-in** | Keep `SE` and `root` remote sign-in **off** on every RPA |
| **Passwords** | Change every built-in password. Turn on the high security level |
| **Roles** | Give each person only what they need. See [Access Control](access-control.md) |
| **Network** | Put RPAs in their own subnet or VLAN. Only admin computers and the other RPAs should reach them |
| **Firewall** | Allow only the ports you use. See [Ports](../architecture/ports.md) |
| **Traffic between sites** | Use a VPN or an encrypted link. See [Encryption](encryption.md) |
| **Zoning** | Zone RPAs only with the arrays they use, **never with servers** |
| **Masking** | Only RPAs should see the repository and the journals |
| **iSCSI** (virtual RPAs) | Use CHAP, with **different** names and secrets in each direction |
| **SNMP** | Leave it off if you don't use it. Otherwise use SNMPv3 |
| **Hardware management** (iDRAC or BMC) | Turn it off, or put it on a separate network. **Change its password** |
| **Logs** | Send events to a separate log server |
| **Sign-in banner** | Show your company's warning text |
| **The room** | Lock it. Anyone who can touch an RPA can restart it |

Many of these are set in the **Installation Manager**, separately on **each RPA**. Do them all, or one RPA stays weak.

## Order of work

1. Record the settings, and check that every group is replicating
2. Change **one** setting on **one** RPA
3. Check sign-in, replication, alerts and SRM
4. Do the same on the other RPAs, then the other cluster
5. Do firewall changes **last**, with the network team watching. **A wrong rule can stop replication**

## After an upgrade or a replaced RPA

**Check the whole list again.** A new RPA may have the first passwords and settings.

## Verify

- Plain `http://` access is off, or only sends people to HTTPS
- `SE` and `root` can't sign in remotely, on **any** RPA
- A server that isn't an RPA can't see the journals or the repository
- A test event reached the log server

## See also

- [Access Control](access-control.md)
- [Authentication](authentication.md)
- [Encryption](encryption.md)
- [RecoverPoint 4.1 Security Configuration Guide (copy)](https://usermanual.wiki/m/c72102d149525812d7013bc492ec06d3498f23caa5f8a9096c4c014c65a2635d.pdf)
