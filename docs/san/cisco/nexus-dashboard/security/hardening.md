---
tags:
  - san
  - security
description: "Protect Nexus Dashboard 4.3.1: fix the September 2026 flaws, limit the network, lock accounts, and send logs to another system."
---
# Cisco Nexus Dashboard — Hardening

<div class="kb-summary">
The most important steps against an attack, in order.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: down
a: "1. Update to 4.3.1.175 or later"
b: "2. Limit who can reach it"
c: "3. Second step, and lock accounts"
d: "4. Few rights"
e: "5. Logs and backups on other systems"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.

## Before you begin

- **Access:** a Super Administrator
- **Changes:** test each step, so that you don't lock yourself out
- **Names:** replace anything in `<angle_brackets>`, and `nd.example.com`, with your own values
- **Menus:** they are for 4.3.1. Version 3.x has different ones

**Why it matters:** someone who controls Nexus Dashboard can change zones, and cut every host off from its storage.

## 1. Update

```bash
acs version
```

!!! danger "Older than 4.3.1.175? Update now"
    Cisco published critical flaws on 16 September 2026, up to **9.9 out of 10**. One group needs no login. 4.2 and older get no fix. See [the advisory](https://sec.cloudapps.cisco.com/security/center/content/CiscoSecurityAdvisory/cisco-sa-hardening-ndw1-psFvnrg) and [how to upgrade](../operations/install-upgrade.md).

    Until then, **let only a few admin computers reach the cluster**. This lowers the risk, but it doesn't remove it.

## 2. Limit the Network

- [ ] No access from the internet
- [ ] Only admin computers can reach ports 443 and 22 on the management network
- [ ] The switches accept SSH and SNMP only from the cluster and admin computers
- [ ] The data network has no users in it
- [ ] The CIMC of physical nodes, and vCenter for virtual ones, are protected too. **Who controls those controls the cluster**

Ports: [Ports](../architecture/ports.md).

## 3. Protect the Sign-in

- [ ] People use their own accounts, with a second step. See [Authentication](authentication.md)
- [ ] The passwords of `admin` and `rescue-user` are in a vault, and differ
- [ ] The certificate is from your CA. See [Encryption](encryption.md#certificates)

### Lock Accounts After Wrong Passwords

**By default, people can try as often as they like.** Change it in **Admin > Users and Security > Security**:

1. Set **Maximum login attempts** to 5. The default is 0, which means *no limit*
2. Choose how long the lock lasts
3. `admin` and `rescue-user` always unlock by themselves, after 300 seconds by default

### End Old Sessions

The session timeout is 1200 seconds by default. That's good. If you raised it for an upload, **set it back**.

## 4. Few Rights

- [ ] Most people are **Observer**. See [Access Control](access-control.md)
- [ ] Each script has its own account and key
- [ ] The account on the switches is used only by Nexus Dashboard

## 5. Logs and Backups

- [ ] Audit logs go to another system
- [ ] You get an alert for: many wrong passwords, a sign-in as `admin`, a new Super Administrator, a zoneset change at night
- [ ] Backups are on another system, and an attacker with your admin account can't delete them

## Don't Change the Inside

Cisco manages the Kubernetes part. Don't install agents on a node, and don't change anything with `kubectl`. You could break the cluster and lose support.

## If You Think Someone Got In

1. Call your security team. **Don't restart or reset nodes.** That destroys evidence
2. Block the network access to the cluster. Hosts keep their storage
3. On the switches, change the password of the account that Nexus Dashboard uses
4. Compare the active zones with your last good record
5. Then open a case with Cisco

## Verify

- `acs version` shows 4.3.1.175 or later
- From a normal office computer, the web page doesn't open
- Five wrong passwords lock a test account

## See also

- [Access Control](access-control.md)
- [Release Notes](../release-notes.md)
- [Cisco MDS — Security](../../mds/security/index.md)
