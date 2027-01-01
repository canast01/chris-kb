---
tags:
  - architecture
  - vmware
  - vsan
description: "Which firewall ports vSAN needs between hosts, to the witness, to vCenter and for file shares."
---
# vSAN — Ports

<div class="kb-summary">
The ports vSAN uses, and how to test them. You only need this if a firewall stands between the hosts.

*Applies to: vSAN 9.x (VCF/VVF 9) and vSAN 8.0 U3 (support ends 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

a: "Site A hosts"
b: "Site B hosts"
w: "Witness host"
v: "vCenter"
a <-> b: "12321 UDP\n2233 TCP"
a <-> w: "12321 UDP\n2233 TCP"
b <-> w
v -> a: "443, 8080 TCP"
```

## The Ports

| Port | Between | What it's for |
|---|---|---|
| **12321 UDP** | All hosts, and the witness | Cluster membership. If it's blocked, the host is alone |
| **2233 TCP** | All hosts, and the witness | The data itself |
| 443 TCP | vCenter and the hosts | Management and health checks |
| 8080 TCP | vCenter to the hosts | Storage provider: tells vCenter about policies |

Open the first two **in both directions**. ESXi sets its own firewall when you turn on vSAN. You only need to care about firewalls in between.

!!! warning "Open 12345 and 23451 UDP too"
    Broadcom's own pages disagree here. The [vSAN manual](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-network-design/troubleshooting-the-vsan-network.html) says these two ports belong to multicast, which vSAN no longer uses. But in [KB 430705](https://knowledge.broadcom.com/external/article/430705), a witness only came back after they were opened. [KB 2039095](https://knowledge.broadcom.com/external/article?legacyId=2039095) lists them as well.

    So open them between all hosts and the witness. It costs nothing, and saves you a long search.

Extra services:

| Port | From | Service |
|---|---|---|
| 3260 TCP | iSCSI clients | vSAN iSCSI target |
| 2049 and 111 | NFS clients | File Service, NFS shares |
| 445 TCP | SMB clients | File Service, SMB shares |
| Your key server's port, often 5696 TCP | vCenter **and every host** | Encryption with an external key server |

For the full and current list, see [Broadcom Ports and Protocols](https://ports.broadcom.com/home/vSAN).

## Limits for the Network

| Connection | Delay there and back | Speed |
|---|---|---|
| Site to site | Less than 5 ms | 10 Gbit/s or more |
| Site to witness, up to 10 hosts per site | Less than 200 ms | 2 Mbit/s for every 1,000 components |
| Site to witness, 11 to 15 hosts per site | Less than 100 ms | The same |
| Two-node cluster to witness | Less than 500 ms | The same |

## Which Network Card Does the Witness Use?

- On the **witness host**, tag one VMkernel adapter for *vSAN* traffic. Never tag it as *witness*
- On the **data hosts**, you can send witness traffic over another adapter, often the management one. It's tagged as *witness*

## Verify

On a host. Look for `Traffic Type` to see which adapter does what:

```bash
esxcli vsan network list
esxcli vsan cluster get
```

`Sub-Cluster Member Count` must be the number of all hosts, plus the witness.

Test the way to another host, with large packets. Use `-s 1472` if you don't use jumbo frames:

```bash
vmkping -I <vmk> -d -s 8972 <address_of_other_host>
nc -z <address_of_other_host> 2233
nc -u -z <address_of_other_host> 12321
```

`vmkping` can work while the ports are blocked. So also look at the health check:

```bash
esxcli vsan health cluster list
```

## See also

- [ESXi — Ports](../../esxi/architecture/ports.md)
- [vCenter — Ports](../../vcenter/architecture/ports.md)
- [vSAN — How It Works](how-it-works.md)
