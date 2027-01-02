---
tags:
  - reference
  - vmware
description: "Common VMware design choices on one page: storage, network, recovery, sizing, vCenter and encryption. What to choose, why, and when to choose something else."
---
# VMware Platform Design Decisions

<div class="kb-summary">
The usual choice for each question, why it is usual, and when something else is better.

*Applies to: vSphere 8.0 U3 · vSphere 9.x / VCF 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "Which storage\nfor this VM?"
t: "Needs array features\nor very steady speed?"
a: "Storage array"
v: "vSAN"
q -> t
t -> a: "yes"
t -> v: "no"
```

These are **starting points**, not rules. Write down your own choice, the reason, and what would make you change it.

## All Choices

| Question | Usual choice | Choose something else when |
|---|---|---|
| [Storage](#storage) | vSAN | a database needs array features |
| [Network](#network) | Distributed Switch | a host runs without vCenter |
| [Firewall between VMs](#network) | NSX | you only need a few VLANs |
| [Recovery site](#recovery) | vSphere Replication with SRM | no data may be lost |
| [New platform](#new-platform-and-updates) | VCF | the site is very small |
| [Updates](#new-platform-and-updates) | one image per cluster | no reason in version 9 |
| [CPU sharing](#cpu-and-memory) | 4 vCPUs per core, then measure | the numbers say so |
| [vCenter size](#vcenter) | from the size table | you will grow soon |
| [Encryption](#encryption) | vSAN encryption, native keys | an auditor wants a key server |

## Storage

**vSAN** for most machines: no storage network, and each machine gets its own rules in a policy.

- You grow by adding hosts or disks. Keep enough free space for a failed host
- It needs its own fast network

**A storage array** for large databases: steady speed, array snapshots, and replication without data loss. It costs more, and needs people who know it.

More: [vSAN design](../../products/vsan/architecture/design-standards.md).

## Network

- **Distributed Switch (VDS)** for all production hosts. You set it once in vCenter, for all hosts. Is vCenter down? Traffic goes on, but you can't change the switch
- **NSX** when you want firewall rules on each machine, or networks that don't depend on VLANs. It's a product of its own: three managers, backups, updates, and people who know it
- **Keep the firewall rules tidy.** Use groups and tags, not single addresses, and give each rule an owner

## Recovery

How much data may you lose?

| You may lose | Use |
|---|---|
| Nothing | **synchronous** replication: SRDF/**S**, or a stretched cluster |
| Seconds | SRDF/**A** |
| 1 or 5 minutes, or more | vSphere Replication |
| A day | backup |

!!! warning "S and A are easy to mix up"
    SRDF/**S** = synchronous. Every write waits for the other site, so nothing is lost. Dell recommends 200 km at most.
    SRDF/**A** = **a**synchronous. Any distance, but the other site is some seconds behind.
    An older version of this page had them the wrong way round.

- **vSphere Replication:** 5 minutes is the normal minimum. **1 minute** needs *enhanced replication* and the right subscription ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-0/how-the-recovery-point-objective-affects-replication-scheduling.html))
- **SRM** (now *Live Site Recovery*) starts the machines in the right order, and lets you test. Follow the [safe test steps](../../products/srm/operations/procedures.md#safe-recovery-test): your own scripts can change production during a test

Replication isn't a backup. A deleted file is deleted on both sides.

## New Platform and Updates

- **VCF** for new, larger sites: it installs vSphere, vSAN and NSX together, in versions that fit. It adds its own machines to run, and the license costs more than vSphere alone. Compare the prices before each renewal
- **One image per cluster** (vSphere Lifecycle Manager). Every host gets exactly the same software and drivers. The way back to baselines is closed, and in **version 9 there are no baselines** any more
- Check first that your server vendor offers an add-on for your version

## CPU and Memory

- **Sharing CPUs:** start with about **4 vCPUs per core**. This is a rule of thumb, not a limit from VMware. What counts is **CPU ready**: up to 5% for each vCPU is fine, and above 10% people notice it
- **Large machines:** keep a machine inside one NUMA node (the cores and memory of one processor) if you can. Larger is allowed. Then use an even number, and divide it equally over the nodes
- **Cores per socket:** leave it at *Assigned at power on* (hardware version 20 and later)
- **No limits.** A limit makes a machine slow, even when the host has nothing to do
- **Reservations** only where the vendor asks for them, such as NSX Edge nodes
- **EVC:** choose the highest level that all hosts support. Lower it only for an older host. Running machines must be switched off for that

Sources: [Rightsizing, KB 438023](https://knowledge.broadcom.com/external/article/438023), [vSphere resource management](../../internals/vsphere-resource-management/index.md).

## vCenter

| Size | Hosts | Machines |
|---|---|---|
| Small | 100 | 1,000 |
| Medium | 400 | 4,000 |
| Large | 1,000 | 10,000 |
| X-Large | 2,000 | 35,000 |

- **Size:** take the one that fits, with room to grow. You can make it larger later: switch vCenter off, and give it more CPU and memory
- **Several vCenters:** in version 9, use **vCenter linking** in VCF Operations. *Enhanced Linked Mode* still works, but Broadcom will [remove it](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-0/release-notes/vmware-cloud-foundation-90-release-notes/platform-product-support-notes.html)
- **Protection:** a **daily backup** always. vSphere HA restarts vCenter on another host in some minutes, and that's enough for most sites. *vCenter HA* is faster, but it means three machines and more care

**Your machines go on running** while vCenter is down.

## Encryption

- **vSAN encryption** protects the whole datastore with one switch. Single machines only when one customer or team needs its own key
- **Native Key Provider** when nobody asks for more. No extra server, and the hosts keep the key, so machines start even without vCenter
- **A key server (KMS)** when an auditor wants certified hardware, or keys that are kept outside of VMware

!!! danger "Back up the key before you use it"
    Without the key, the data is gone. The daily vCenter backup holds the key too. But also [save the key itself](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/configuring-and-managing-vsphere-native-key-provider/back-up-a-vsphere-native-key-provider.html), and keep the file and its password in **two different places** outside this platform.

## Logs

- Send the logs of vCenter, NSX and all hosts to another server, straight away
- **How long?** Ask your auditor. 12 months is common, with the last 3 months quick to search
- vCenter itself only needs its 30 days

??? info "Horizon desktops"

    - **Instant clones** for desktops that are reset after use. They're ready in seconds
    - **Full clones** for desktops that belong to one person
    - **Linked clones** (View Composer) no longer exist in Horizon 8
??? info "How to write down your own decision"

    1. **Decision:** one sentence
    2. **Why:** the two or three reasons that counted
    3. **What else we looked at**
    4. **What it costs us**
    5. **We look again when:** a number or an event, such as "more than 400 hosts"

    Add the date and the names. In three years, nobody remembers.

## See also

- [vSAN — Design Standards](../../products/vsan/architecture/design-standards.md)
- [vCenter — Hardening](../../products/vcenter/security/hardening.md)
- [Storage Design](../../../../storage/storage-design/index.md)
