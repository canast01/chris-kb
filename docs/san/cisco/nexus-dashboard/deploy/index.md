---
tags:
  - san
  - deploy
description: "Install a three-node Nexus Dashboard 4.3.1 cluster on VMware for MDS storage networks, from planning to the first tested backup."
---
# Cisco Nexus Dashboard — Deploy

<div class="kb-summary">
From an empty ESXi host to a cluster that manages your first SAN fabric.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: down
a: "Plan: size, addresses, ports"
b: "Deploy the nodes"
c: "Build the cluster"
q: "acs health clean?" {shape: diamond}
d: "Secure it"
e: "Add the first fabric"
f: "Back up, and test it"
s: "Stop. Fix it first"
a -> b -> c -> q
q -> d: "Yes"
q -> s: "No"
d -> e -> f
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.

## Before you begin

- **Access:** an administrator in vCenter, and a Cisco account to download the software
- **Changes:** **some choices can't be changed later.** They're marked below
- **Names:** replace anything in `<angle_brackets>`, and `nd.example.com`, with your own values
- **Menus:** they are for 4.3.1. Version 3.x has different ones

## 1. Plan

| Decide | Why |
|---|---|
| Number and type of nodes | See [Design Standards](../architecture/design-standards.md#how-big). **You can't add secondary nodes later** |
| Management and data address for each node | Fixed addresses. For LAN fabrics, the two networks must be in different subnets |
| Internal networks | `172.17.0.0/16` and `100.80.0.0/16` by default. Choose others if your company uses these |
| DNS and time servers | The cluster needs both |
| Extra addresses | For [SAN Insights](../architecture/ports.md#extra-addresses) |
| Firewall | See [Ports](../architecture/ports.md) |

**Download 4.3.1.175 or later.** Older versions have [critical security holes](../release-notes.md). Check the checksum of the file against Cisco's page.

Cisco has a [checklist](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/deployment/43x/cisco-nexus-dashboard-deployment-guide-43x/m-pre-installation-checklist.html) that you can fill in.

## 2. Deploy the Nodes

For VMware ESX, in vCenter:

1. Deploy the Nexus Dashboard file as a new virtual machine
2. Choose the size: **App** or **Data**
3. Choose the storage. Data nodes need fast SSDs
4. Connect the **management** network and the **data** network. **Don't mix them up**
5. Enter the password and the management address for the node
6. Repeat it for the other nodes. **Put each one on a different ESXi host**
7. Start all of them

Exact screens: [VMware ESX](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/deployment/43x/cisco-nexus-dashboard-deployment-guide-43x/m-deploying-in-vmware-esx.html). Other types: [Linux KVM](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/deployment/43x/cisco-nexus-dashboard-deployment-guide-43x/m-deploying-in-linux-kvm.html) · [Physical](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/deployment/43x/cisco-nexus-dashboard-deployment-guide-43x/m-deploying-as-a-physical-appliance.html) · [AWS](https://www.cisco.com/c/en/us/td/docs/dcn/nd/4x/deployment/43x/cisco-nexus-dashboard-deployment-guide-43x/m-deploying-vnds-in-amazon-web-services.html).

## 3. Build the Cluster

1. In a browser, open `https://<management address of the first node>`
2. Enter the cluster name, DNS and time servers, and the internal networks
3. Add the details of the first node, then of the other nodes
4. Check everything again. **The internal networks are hard to change later**
5. Start it, and wait. Don't restart nodes while it works

## 4. Check It

Log in to each node with SSH as `rescue-user`:

```bash
acs health
acs version
acs show nodes
acs ntp show
```

Continue only when every node says `All components are healthy`, and the versions are the same.

## 5. Secure It

Do this **before** you connect switches:

- [ ] The certificate comes from your own CA. See [Encryption](../security/encryption.md#certificates)
- [ ] People sign in with their own accounts. See [Authentication](../security/authentication.md)
- [ ] Accounts are locked after wrong passwords. **It's off by default.** See [Hardening](../security/hardening.md#lock-accounts-after-wrong-passwords)
- [ ] The `admin` password is in a vault

## 6. Add the First SAN Fabric

See [Add a SAN fabric](../operations/procedures.md#add-a-san-fabric). Start with a **test fabric**, or with one that isn't critical.

## 7. Back Up, and Test It

1. [Make a backup](../operations/backup-restore.md#make-a-backup) to another system
2. Put its encryption key in your vault. **Without the key, the backup is useless**
3. Set a schedule

## Verify

- `acs health` is clean on every node
- All switches of the fabric appear, with the right names
- A person **without** administrator rights can sign in, and can't change anything
- The backup file is on the other system
- An alert that you cause on purpose arrives

## Rollback

Before you add a fabric, you can delete the virtual machines and start again. Nexus Dashboard changes nothing on your switches until you add them.

## See also

- [Design Standards](../architecture/design-standards.md)
- [Health Checks](../operations/health-checks.md)
- [Hardening](../security/hardening.md)
