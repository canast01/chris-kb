---
tags:
  - operations
  - vmware
  - vsan
  - vsphere-8
description: "Turn vSAN deduplication, compression, encryption and the performance service on or off, and find out why a machine is slow."
---
# vSAN — Cluster Services

<div class="kb-summary">
Deduplication, compression, encryption and the performance service, and what to do when a machine is slow.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3 (EoGS 2027-10-11)*
</div>

All these switches are in one place: Cluster → Configure → vSAN → **Services**.

!!! warning "Two of them write every disk again"
    Deduplication (OSA) and encryption format all disks, **one disk group after the other**. This can take many hours or days, and there is no quick way back. Plan it like an upgrade.

## Before you begin

- **Access:** rights to change the cluster. Encryption needs the *Cryptographer* privileges too
- **Health first:** Skyline Health is green, and nothing is resyncing
- **Space:** enough to empty one disk group at a time
- **Backup:** a tested backup on other storage

## Deduplication and Compression

| | OSA | ESA (vSAN 8) |
|---|---|---|
| **Compression** | For the whole cluster | On by default, set in the **storage policy** |
| **Deduplication** | For the whole cluster, all-flash only | Not available |

Newer versions change what ESA can do. Look at Broadcom's page for **your** version.

**Together with encryption?** Yes, that works. vSAN saves space first, and encrypts afterwards. An older version of this page said that you must choose one. That was wrong.

### Should I use it? (OSA)

- **Compression only** is the safer choice. A broken disk then stays **one** broken disk
- With **deduplication**, one broken disk takes the **whole disk group** down, and you can't replace a single disk any more
- Databases with many small writes gain little from deduplication

### Turn it on or off (OSA)

1. Services → *Space Efficiency* → **Edit**.
2. Select **Compression only**, **Deduplication and compression**, or **None**.
3. Leave **Allow Reduced Redundancy** off. It gives the machines less protection while the work runs.
4. Select **Apply**, and follow it in *Tasks*.

**Before you turn it off:** the data grows back to its full size. Look at *Used before* in the capacity page. Does that fit?

Sources: [turn it on](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/increasing-space-efficiency-in-a-vsan-cluster/using-deduplication-and-compression-in-vsan-cluster/enable-deduplication-and-compression-on-an-existing-vsan-cluster.html), [turn it off](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/increasing-space-efficiency-in-a-vsan-cluster/using-deduplication-and-compression-in-vsan-cluster/disable-deduplication-and-compression-on-vsan-cluster.html).

### How much does it save?

Cluster → Monitor → vSAN → **Capacity**: *Used before*, *Used after*, and the ratio.

## Encryption of the Disks

It protects a disk that leaves the building. It doesn't protect against somebody who can sign in.

**What you need:**

- A **key provider** in vCenter. This can be an external key server (KMIP), or vCenter's own **Native Key Provider**
- The key server must **not** run on the vSAN datastore that it protects. After a power cut, neither could start
- **AES-NI** turned on in the server's BIOS
- A backup of the keys, and somebody who knows where it is

A TPM chip is recommended for hosts, but it isn't a condition.

### Turn it on

1. vCenter → Configure → **Key Providers**: the provider is healthy, and has a **backup**.
2. Cluster → Configure → vSAN → Services → *Data Services* → **Edit**.
3. Turn on **Data-At-Rest Encryption**, and select the key provider.
4. Leave **Allow Reduced Redundancy** off. Select *Wipe residual data* only if the disks held secret data before. It takes much longer.
5. Apply. vSAN formats all disks, one after the other. Don't add or remove hosts until it's done.

Source: [encryption on an existing cluster](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/using-encryption-in-a-vsan-cluster-1/vsan-data-at-rest-encryption/enable-data-at-rest-encryption-on-existing-vsan-cluster.html), [planning](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/using-encryption-in-a-vsan-cluster-1/vsan-data-at-rest-encryption/design-considerations-for-vsan-data-at-rest-encryption.html).

### New keys (rekey)

| Kind | What it does | How long |
|---|---|---|
| **Shallow** | A new outer key. The data stays as it is | Short |
| **Deep** (*re-encrypt all data*) | New keys for everything. **Formats every disk again** | Hours to days |

!!! danger "One rekey, one tool, one time"
    The security team decides which one. Never start a second one while the first is running, and **never delete the old keys** yourself. Before you start, go through the checklist on the [encryption page](../security/encryption.md#key-rotation). If a rekey stops or fails, call Broadcom support. Don't try again.

### Is it on?

```powershell
# Look only
Get-VsanClusterConfiguration -Cluster (Get-Cluster -Name 'VSAN-LON-01') |
    Select-Object Name, EncryptionEnabled, SpaceEfficiencyEnabled, PerformanceServiceEnabled
```

## Performance Service

It records how fast the cluster is. With **ESA** it's on. With **OSA**, check it: Services → *Performance Service* → **Enable**.

Look at the numbers on a **good** day: Cluster → Monitor → vSAN → **Performance**. Only then do you know what is normal for you.

## A Machine Is Slow

Go from top to bottom. Stop when you find something.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Skyline Health\ngreen?" {shape: diamond}
a1: "Fix that first"
b: "Resync running?" {shape: diamond}
b1: "Wait for it"
c: "All machines slow,\nor only one?" {shape: diamond}
c1: "Network, disks,\na loud neighbour"
c2: "I/O Trip Analyzer"
a -> a1: "no"
a -> b: "yes"
b -> b1: "yes"
b -> c: "no"
c -> c1: "all"
c -> c2: "one"
```

**1. One machine.** Select the machine → Monitor → vSAN → **I/O Trip Analyzer → Run New Test**. It shows at which step the time is lost: host, network or disk. It needs the performance service.

**2. Who is loud?** This lists the machines that wrote most in the last hour:

```powershell
# disk.write.average is in KB per second, not in IOPS
Get-VM -Location (Get-Cluster -Name 'VSAN-LON-01') | Where-Object PowerState -eq 'PoweredOn' | ForEach-Object {
    $s = Get-Stat -Entity $_ -Stat 'disk.write.average' -Start (Get-Date).AddHours(-1) -ErrorAction SilentlyContinue
    if ($s) { [PSCustomObject]@{ VM = $_.Name; WriteKBps = [math]::Round(($s | Measure-Object Value -Average).Average) } }
} | Sort-Object WriteKBps -Descending | Select-Object -First 10
```

Talk to its owner, or [slow it down with a policy](../architecture/how-it-works.md#slow-down-one-loud-machine).

**3. The network.** Errors here make every write slow:

```bash
# Adapter names and the address are examples
esxcli network nic stats get -n vmnic2
# Large packets, for jumbo frames (MTU 9000). With MTU 1500 use -s 1472
vmkping -I vmk2 -d -s 8972 192.0.2.11
```

**4. The disks.**

```bash
# Congestion should be 0
esxcli vsan debug disk list
```

Still slow? [Diagnostics](../troubleshooting/diagnostics.md) has the deeper checks, and how to collect logs for support.

## Verify

- [ ] The task in vCenter has finished **without errors**
- [ ] Services shows the new setting
- [ ] Nothing is resyncing, and Skyline Health is green

## See also

- [Encryption](../security/encryption.md)
- [Procedures](procedures.md)
- [Diagnostics](../troubleshooting/diagnostics.md)
- [Health Checks](health-checks.md)
