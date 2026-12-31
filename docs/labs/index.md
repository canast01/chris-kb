---
tags:
  - vmware
  - labs
description: "Build a VMware test lab with nested ESXi, then vSAN, NSX and VCF: what you need, and which lab to do first."
---
# Lab Guides

<div class="kb-summary">
Build VMware inside VMware, to learn without risk.

*Applies to: Test labs only, never production*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="nested-esxi/">
  <strong>Lab 1: Nested ESXi</strong>
  <span>Two ESXi hosts as VMs, and a vCenter. Start here.</span>
</a>

<a class="kb-card" href="vsan-2node/">
  <strong>Lab 2: vSAN with two hosts</strong>
  <span>Shared storage, with a witness.</span>
</a>

<a class="kb-card" href="nsx-nested/">
  <strong>Lab 3: NSX</strong>
  <span>Overlay network and a firewall rule.</span>
</a>

<a class="kb-card" href="vcf-nested/">
  <strong>Lab 4: VCF 5</strong>
  <span>The whole platform. Needs a very big server.</span>
</a>

</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
p: "One real server"
a: "Lab 1: two ESXi VMs\nand vCenter"
b: "Lab 2: vSAN"
c: "Lab 3: NSX"
d: "Lab 4: VCF"
p -> a
a -> b
a -> c
p -> d: "its own four\nESXi VMs"
```

!!! warning "The guides are for version 8 and VCF 5"
    VCF 9 is installed in another way, with the *VCF Installer* and not with *Cloud Builder*. The ideas are the same, but the steps aren't.

## How big must the server be?

| Lab | Memory | CPU cores | Fast disk |
|---|---|---|---|
| 1 | 64 GB. With 32 GB it's very tight | 8 | 500 GB |
| 2 | 64 GB | 8 | 700 GB |
| 3 | 96 GB | 12 | 700 GB |
| 4 | 256 GB | 32 | 2 TB |

These are our estimates, and not limits from Broadcom. vCenter alone needs 14 GB in its smallest size (version 8).

## Where to get the software

VMware Customer Connect is **closed**. Downloads are now in the [Broadcom Support Portal](https://support.broadcom.com/), and most of them need a paid contract. Look at what your account can download **before** you plan the lab.

## Rules for every lab

- **Keep it apart from real networks.** Use its own VLAN or switch
- Use passwords that you use nowhere else
- The network of the nested hosts needs special settings: *Forged transmits* on **Accept**, and either *MAC learning* on a distributed switch or *Promiscuous mode* on a standard switch. **Never set this on a production port group**
- Names must work in both directions in DNS, and all clocks must agree
- Running ESXi inside ESXi is for tests. Don't expect support, or real speed

Sources: [MAC learning for nested ESXi](https://williamlam.com/2018/04/native-mac-learning-in-vsphere-6-7-removes-the-need-for-promiscuous-mode-for-nested-esxi.html), [memory for vCenter 8](https://knowledge.broadcom.com/external/article/435110/).
