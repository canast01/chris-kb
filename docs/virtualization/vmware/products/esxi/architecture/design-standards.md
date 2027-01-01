---
tags:
  - architecture
  - esxi
  - vmware
description: "Rules for ESXi hosts: start disk, time, packages, storage paths, access, settings and cluster size."
---
# ESXi — Standards

<div class="kb-summary">
What every ESXi host in a cluster should have in common, and why.

*Applies to: ESX 9.x (VCF/VVF 9) and ESXi 8.0 U3 (support ends 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

h: "Same hardware"
i: "Same image"
c: "Same settings"
k: "Regular check:\nis it still the same?"
h -> i -> c -> k
```

!!! note "These are suggestions"
    Your company's rules come first. Write down each exception, with an owner and an end date.

## The Standard

| Area | Standard |
|---|---|
| Hardware | In the [Broadcom Compatibility Guide](https://compatibilityguide.broadcom.com/), for **this** ESXi version. All hosts in a cluster are the same |
| Start disk | Two mirrored SSD or M.2 disks, 128 GB or more. No USB sticks or SD cards |
| Security chip | TPM 2.0, with Secure Boot on |
| Name | Forward and reverse DNS work |
| Time | At least two time servers, the same as for vCenter |
| Network | Two cards or more, on two switches |
| Logs | Sent to a central server |
| Access | Lockdown mode on, SSH off. See [Access Control](../security/access-control.md) |

## Time

If the clock is wrong, logins, certificates and logs go wrong too.

```bash
esxcli system ntp set --server=<ntp1> --server=<ntp2> --enabled=true
esxcli system ntp get
esxcli system time get
```

## Packages

ESXi packages are called VIBs. The acceptance level says who checked them:

| Level | Checked by | In production |
|---|---|---|
| VMwareCertified | Broadcom, with full tests | Yes |
| VMwareAccepted | A partner, and Broadcom looked at the tests | Yes |
| PartnerSupported | A partner | Yes. Most drivers of the server makers have this |
| CommunitySupported | Nobody | **No** |

```bash
esxcli software acceptance get
esxcli software acceptance set --level=PartnerSupported
```

A stricter level can block the drivers of your server maker.

## Storage Paths

Newer ESXi versions already know the right settings for most arrays. **Look first, and only change something if the maker of the array says so:**

```bash
esxcli storage nmp device list
```

| Array | Should show |
|---|---|
| Pure FlashArray | Round robin with `policy=latency`. It's the default from 7.0 |
| Dell PowerStore | Round robin with `iops=1`. The rule is built in from 7.0 |
| NetApp ONTAP | Round robin. NetApp now prefers `latency`, which is the default in 9.x |
| Others | What the maker's guide says |

To change it for all disks of one array, use a claim rule. A setting on a single disk is forgotten for the next new one. See [Cluster and Storage Commands](../operations/cli-reference.md).

## One Configuration for the Cluster

Manage the settings for the whole cluster, not host by host.

- **vSphere Configuration Profiles** are the way to go: *cluster → Configure → Desired State → Configuration*. The cluster must use an image in Lifecycle Manager. On 8.0 U3, it also works with baselines
- **Host Profiles** still work in 9.x, but they're deprecated. Don't start with them now

Check once a month which hosts are different.

## SSH and Shell

Both stay off. Turn them on for a task, and off again. This turns them off by itself after 10 minutes, and logs out idle users after 5:

```bash
esxcli system settings advanced set -o /UserVars/ESXiShellTimeOut -i 600
esxcli system settings advanced set -o /UserVars/ESXiShellInteractiveTimeOut -i 300
```

## Cluster Size

| Cluster | At least | Better |
|---|---|---|
| With shared storage | 2 hosts | 3, so that one can fail during maintenance |
| vSAN, RAID-1 | 3 hosts | 4 |
| vSAN, RAID-6 | 6 hosts | 7 |

For more about vSAN, see [Questions](../../vsan/operations/faq.md).

**Processor:** 4 virtual CPUs for each core is a fair start for normal servers. The real test is *CPU Ready*. If it stays above 5% per virtual CPU, there's too much on the host.

**Memory:** plan so that the active memory still fits when one host is missing. If the hosts swap, everything gets slow.

## See also

- [ESXi — How It Works](how-it-works.md)
- [ESXi — Deploy](../deploy/index.md)
- [ESXi — Hardening](../security/hardening.md)
