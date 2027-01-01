---
tags:
  - architecture
  - vmware
  - vsan
description: "How vSAN works with vCenter, NSX, the witness host, File Service and VCF Operations."
---
# vSAN — Integrations

<div class="kb-summary">
How vSAN works together with vCenter, NSX, the witness, file shares and monitoring.

*Applies to: vSAN 9.x (VCF/VVF 9) and vSAN 8.0 U3 (support ends 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

v: "vCenter:\nsettings and health"
h: "vSAN hosts:\nthe data"
w: "Witness:\nhas a vote, no data"
f: "File Service:\nNFS and SMB"
m: "VCF Operations:\ntrends and alerts"
v -> h
h -> w
h -> f
v -> m
```

## vCenter

You set up vSAN in vCenter, but the hosts store the data by themselves. **If vCenter is down, the virtual machines keep running.** You just can't change settings or see the health page. On a host, `esxcli vsan health cluster list` still works.

## NSX and Other Traffic

vSAN and NSX often share the same two network cards.

- Give each its own VLAN
- Use 25 Gbit/s or more if they share
- Give vSAN high **shares** in Network I/O Control. Shares only count when the cable is full. Reservations hold back bandwidth all the time
- Never put a limit on vSAN traffic

## The Witness

A stretched cluster or a two-node cluster needs a third vote. The witness gives it. It holds small pieces of information, but no data of your virtual machines.

| Question | Answer |
|---|---|
| Where does it run? | At a **third** place, on a licensed host. Not in one of the two data sites |
| Which vCenter? | **The same** one that manages the cluster |
| Extra licence? | No. The appliance brings its own. A physical witness host is another matter: ask Broadcom |
| Other virtual machines on it? | No |

Don't replace the licence that came with the appliance. You can't choose it again later ([KB 443841](https://knowledge.broadcom.com/external/article/443841)).

Set it up under *cluster → Configure → vSAN → Fault Domains*.

## File Service

vSAN can offer file shares, without a separate file server.

| Topic | Rule |
|---|---|
| Protocols | NFS 3, NFS 4.1, SMB 2.1 and SMB 3. A share uses NFS **or** SMB, not both |
| Hosts | At least 3, or a two-node cluster with a witness |
| Addresses | Fixed ones in one subnet. The best is one for each host |
| DNS | Forward and reverse entry for each address |
| Port group | Its own one. vSAN changes its security settings |

Don't use these NFS shares as datastores for ESXi. That isn't supported.

Turn it on under *cluster → Configure → vSAN → Services*. Before an upgrade, look at the [known issues](../troubleshooting/known-issues.md): there was a serious one in 2025.

## VCF Operations

VCF Operations used to be called Aria Operations. It gets the vSAN numbers through vCenter.

Useful alerts:

| Alert | Why |
|---|---|
| An object has reduced availability | One more failure could cost data |
| Used space above 70% | Plan more space. Repairs need free space |
| Resync runs longer than usual | A disk or host may have failed |
| A health check is red | Look at it the same day |

## See also

- [vSAN — How It Works](how-it-works.md)
- [vSAN — Ports](ports.md)
- [vSAN — Deploy](../deploy/index.md)
