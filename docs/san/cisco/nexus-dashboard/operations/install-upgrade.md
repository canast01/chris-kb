---
tags:
  - san
  - operations
description: "Upgrade Nexus Dashboard to 4.3.1.175: allowed paths from 3.x and 4.x, checks before you start, the steps, and why there is no way back."
---
# Cisco Nexus Dashboard — Install and Upgrade

<div class="kb-summary">
How to upgrade safely, and what to check first. For a new cluster, see Deploy.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: down
a: "Check the path"
b: "acs health and\nCisco's check script"
c: "Backup, with its key"
q: "All clean?" {shape: diamond}
u: "Add the image, Upgrade"
v: "Verify"
s: "Stop. Fix it first"
a -> b -> c -> q
q -> u: "Yes"
q -> s: "No"
u -> v
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.

## Before you begin

- **Access:** a Super Administrator, and a Cisco account to download the software
- **Changes:** **you can't go back to the old version.** Use an approved change window
- **Names:** replace anything in `<angle_brackets>`, and `nd.example.com`, with your own values
- **Menus:** they are for 4.3.1. Version 3.x has different ones

!!! danger "Upgrade soon if you run anything older than 4.3.1.175"
    Older versions have [critical security holes](../release-notes.md), and Cisco won't fix them in 4.2 or older.

## Which Path?

| You have | What to do |
|---|---|
| 4.3.1 older than .175, 4.2.1 or 4.1.1 | Go straight to 4.3.1.175 or later |
| 3.2.2m | Go straight to 4.3.1.175 or later |
| 3.2.1, 3.1.1 or 3.0.1 | First **3.2.2m**, then 4.3.1.175 or later |
| Older | Check Cisco's guide for each step |

Guides: [from 4.x](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/deployment/43x/cisco-nexus-dashboard-deployment-guide-43x/m-upgrading-411-nd-cluster-to-this-release.html) · [from 3.2.2m](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/deployment/43x/cisco-nexus-dashboard-deployment-guide-43x/m-upgrading-pre-411-nd-cluster-to-this-release.html).

## Before You Start

- [ ] Read the release notes, and check that your switches and storage are supported
- [ ] `acs health` says `All components are healthy` on every node
- [ ] Every node has a working DNS and time server
- [ ] LAN fabrics: the management and data networks are in different subnets, and you have enough [extra addresses](../architecture/ports.md#extra-addresses)
- [ ] ACI: every site is **Up**
- [ ] No mail server entry with an empty name. It stops the upgrade (CSCwv05468)
- [ ] You ran Cisco's [check script](https://github.com/datacenter/Nexus-Dashboard). It finds known problems before they stop you
- [ ] You have a new backup on another system, and its key
- [ ] With connected clusters, the **primary** cluster goes first

!!! warning "The backup can't bring the old version back by itself"
    It only works on the **same version**. To go back, you'd have to install a new cluster with the old version, and restore there. **Keep the old software file.**

## Upgrade

1. Download `nd-dk9.<version>.iso` from [Cisco](https://software.cisco.com/download/home/286327743/type/286328258), and check its checksum
2. **Admin > System Software > Add Image**
3. Choose **Local**, or a server with **HTTP** or **SFTP/SCP**. A server near the cluster is faster
4. Wait until the upload **and** the check are finished
5. Choose **Upgrade**

!!! danger "Don't choose Factory install"
    It's beside **Upgrade**, and it **wipes everything**, also the settings of the cluster.

6. Watch the progress. You can leave the page
7. **Don't restart nodes, and don't add any,** while it works

A local upload needs a fast line. If your session ends, raise the session timeout to 1800 seconds, and set it back later.

If it stops, see [An upgrade is stuck](../troubleshooting/common-issues.md#an-upgrade-is-stuck).

## After 3.2.2m

- **Upload the switch images again.** They aren't copied
- Check the certificates for the switches. They can get lost
- Certificates that worked before can be refused. See [Encryption](../security/encryption.md#certificates)
- Test your scripts. Many old API addresses are gone

## Verify

- `acs version` shows the new version on **every** node
- `acs health` is clean
- All fabrics and switches are there
- People can sign in, and a test alert arrives
- You made a **new backup**. The old one doesn't fit any more

## See also

- [Release Notes](../release-notes.md)
- [Backup and Restore](backup-restore.md)
- [Deploy](../deploy/index.md)
