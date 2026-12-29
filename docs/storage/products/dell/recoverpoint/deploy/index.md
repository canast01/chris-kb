---
tags:
  - dell
  - deployment
search:
  boost: 1.5
description: "Plan and deploy RecoverPoint: prepare, install each cluster, connect the clusters, protect one test group and test recovery."
---
# RecoverPoint — Initial Deployment

<div class="kb-summary">
Plan and deploy RecoverPoint: install each cluster, connect them, then protect and test one small group.

*Applies to: RecoverPoint 5.x. Some facts come from older guides*
</div>

!!! warning "Check your exact product and version"
    There are two products: **RecoverPoint** (classic, with appliances called RPAs) and **RecoverPoint for VMs** (RP4VMs, with virtual appliances). Their steps differ. This page uses copies of the vendor's guides, **some of them old**. Nothing here was run on a real system.

!!! danger "Don't use the steps from old versions of this page"
    They used the **wrong firewall ports**, menus that aren't in the vendor's guides, and **a disk repair command on a recovery copy**. A repair can change the data you're trying to check.

```d2
direction: down
plan: "Plan, and check the support matrix"
net: "Network, zoning and masking"
c1: "Install cluster A"
c2: "Install cluster B"
con: "Connect the clusters"
one: "Protect one test group"
tst: "Test a recovery"
plan -> net -> c1 -> c2 -> con -> one -> tst
```

## Before you begin

- **Access:** use your own account, with only the rights you need
- **Guide:** have Dell's guide for your **exact** product and version
- **Approval:** get change approval before you change anything
- **Records:** have an approved list of clusters, groups, copies, journals and owners

- **Experts:** Dell or a trained partner often does the first install. Ask what's included in your contract
- **Way back:** know how to remove the splitter and zoning **without stopping the servers**

## Plan

| Decide | Notes |
|---|---|
| **Product** | RecoverPoint for arrays, or RecoverPoint for VMs. **They install differently** |
| **Versions** | Check the array, its software, RecoverPoint and SRM on Dell's support matrix |
| **RPAs** | 2 to 8 in each cluster. Every cluster in a system should follow the guide's rules on matching hardware |
| **Groups and journals** | See [Standards](../architecture/design-standards.md) |
| **Link between sites** | It must carry the busiest hour of writes. Measure it |
| **Encryption** | RecoverPoint 4.1 **doesn't encrypt** this link itself. See [Encryption](../security/encryption.md) |

## Prepare

1. Record an address for each RPA on the management (LAN) and replication (WAN) networks, plus one management address for each cluster
2. Open the firewall ports. **Use only the [Ports](../architecture/ports.md) page and Dell's guide**
3. Check DNS and time (NTP) at both sites
4. Zone the RPAs with the arrays. **Never zone RPA ports with servers**
5. Create a **repository volume** for each cluster. Only the RPAs should see it. Older guides give a minimum of 2.86 GB, or 5.72 GB if the installer creates it
6. Create the journal and copy disks. **Only the RPAs should see the journals**
7. Get the license files

!!! warning "Check every disk twice"
    The repository, journal and copy disks **will be overwritten**. Match each one by its unique ID (WWN), not only its name or number. Ask a second person to check.

## Install each cluster

The classic product is installed with **RecoverPoint Deployment Manager**, on an admin computer that can reach every RPA. The screens change between versions.

1. Get the latest Deployment Manager from Dell's support site, and check the file's checksum
2. Start it, sign in, and choose the **RecoverPoint Installer Wizard**
3. Read the prerequisites. **Only tick the box if they're all true**
4. Save the configuration file somewhere safe. You need it if the install stops
5. Enter the cluster's name, network settings and RPAs
6. Check the zoning test. **Fix every error**, and read every warning
7. Choose the repository volume, and check its ID again
8. Apply the settings, and read the summary
9. Change **every** built-in password
10. Do the same at the other site

For RecoverPoint for VMs, follow its own installation guide. You deploy virtual RPAs in vCenter first.

## Connect the clusters

1. In Deployment Manager, choose the **Connect Cluster Wizard**
2. **Prepare** the new cluster for connection
3. **Connect** it to the existing system
4. Check that the links are up:

```bash
ssh <cluster-mgmt-ip> -l admin   # or your own CLI user; the prompt is "RPA cluster>"
get_system_status
get_rpa_states
get_splitter_states
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

## Protect one test group

Start with **one small app that doesn't matter**.

1. In Unisphere for RecoverPoint, create a consistency group with the wizard. Choose the production disks, the copy disks and the journals
2. **Check the direction.** The copy disks will be overwritten. Compare every ID with your list
3. Start the group. The first copy reads everything, so it can take **hours or days**
4. Watch the app's speed, the array and the link. Know how to pause the transfer
5. When it has finished, make a bookmark and check it exists

## Test a recovery

1. Use an **isolated network**, so the test app can't talk to production
2. Select **Recovery > Test a Copy**, and choose the bookmark
3. Give a **test server** access to the copy, and start the app
4. Ask the app owner to check the data. If a file system needs a repair, **write that down as a finding**. Don't repair it and call it a pass
5. Record how long it took, and how old the data was
6. Stop the app and unmount the disks, then finish the test. **This can discard changes on the copy**
7. Check that the group is replicating again

Only add production apps **after this test passes**.

## Verify

- Every group is replicating, and the delay is within the agreed limit
- The app owner signed off a recovery test
- One RPA was stopped in a planned test, and replication carried on
- Alerts reach the right people
- The [hardening checklist](../security/hardening.md) is done on every RPA

## See also

- [Ports](../architecture/ports.md)
- [Procedures](../operations/procedures.md)
- [Common Issues](../troubleshooting/common-issues.md)
- [How It Works](../architecture/how-it-works.md)
