---
tags:
  - netapp
  - ontap
  - networking
  - firewall
  - ports
search:
  boost: 1.5
description: "Firewall ports for NetApp ONTAP: management, NFS, SMB, iSCSI, NVMe, SnapMirror, backup, AutoSupport and Active Directory."
---
# NetApp ONTAP — Ports and Network Requirements

<div class="kb-summary">
The ports that an ONTAP cluster needs, sorted by what they are for.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Admins"
c: "Servers and PCs"
n: "ONTAP"
p: "Other cluster"
s: "AD, DNS, time"
a -> n: "443, 22"
c -> n: "NFS, SMB,\niSCSI, NVMe"
n <-> p: "11104, 11105\nand ping"
n -> s: "88, 389, 445, 464"
```
## Before you begin

- ONTAP has a separate address (**LIF**) for each job: management, data, and replication. Write rules for these addresses
- The network between the nodes of one cluster is private. It must **never** be connected to your normal network
- What an address may do is set with a [service policy](https://docs.netapp.com/us-en/ontap/networking/configure_firewall_policies_for_lifs.html). The old firewall policies ended with 9.10.1

## Management

| Port | Direction | What for |
|---|---|---|
| TCP 443 | admin → cluster | System Manager, REST API |
| TCP 22 | jump server → cluster, nodes | SSH |
| UDP 161 | monitoring → ONTAP | SNMP questions |
| UDP 162 | ONTAP → monitoring | SNMP alarms |
| 514, or the port that you set | ONTAP → log server | logs |
| UDP 123 | ONTAP → time server | time |
| TCP and UDP 53 | ONTAP → DNS | names |

## NFS

| Port | What for |
|---|---|
| TCP 2049 | the data. **NFS 4 needs only this one** |
| TCP and UDP 111 | NFS 3: finds the other ports |
| TCP and UDP 635 | NFS 3: mount |
| TCP and UDP 4045 | NFS 3: locks |
| TCP and UDP 4046 | NFS 3: status of the locks |
| UDP 4049 | NFS 3: quotas |

Locks that hang with NFS 3? 4045 or 4046 is often closed.

## SMB

| Port | What for |
|---|---|
| TCP 445 | everything today |
| TCP 139, UDP 137, 138 | very old Windows. Leave them closed |

## iSCSI and NVMe

| Port | What for |
|---|---|
| TCP 3260 | iSCSI |
| TCP 4420 | NVMe over TCP |
| TCP 8009 | NVMe over TCP, discovery |

An address for iSCSI or NVMe can't serve NFS or SMB too.

## SnapMirror Between Clusters

**Every** replication address must reach **every** one on the other side, in **both directions**:

| What | What for |
|---|---|
| Ping (ICMP) | both clusters check each other |
| TCP 11104 | control |
| TCP 11105 | the data |
| TCP 443 | if you set it up with System Manager |

Is ping blocked? Then the connection can fail, although the ports are open.

## Backup with NDMP

| Port | What for |
|---|---|
| TCP 10000 | control |
| TCP 30000 | control with encryption |

The data uses more ports. Ask the maker of your backup program.

## AutoSupport

| Port | Direction |
|---|---|
| TCP 443 | nodes → `support.netapp.com`. Use this one |
| TCP 25 | nodes → mail server, if 443 isn't allowed |
| TCP 587 | the same with encryption, from 9.15.1 |

It goes out from the **nodes**, normally not from the cluster address. So allow the address of each node.

## Active Directory

From the nodes and the data addresses, to **all** domain controllers of the site:

| Port | What for |
|---|---|
| TCP and UDP 88 | Kerberos |
| TCP and UDP 389 | LDAP |
| TCP 636 | LDAP with TLS, if you use it |
| TCP 445 | join the domain, sign-in |
| **TCP and UDP 464** | change the password of the computer account. **Often forgotten** |
| TCP 3268 | global catalog |

## Verify

```bash
# From another computer. 401 or 200 means that it answers
curl -s -o /dev/null -w "%{http_code}\n" --cacert <ca-file> https://<cluster>/api/cluster
nc -zv <data-address> 2049
nc -zv <data-address> 445
```

On ONTAP. These commands only look:

```text
network interface show -fields address,service-policy
cluster peer show
cluster peer health show
system node autosupport check show -node *
```

## Sources

- NetApp: [ports](https://docs.netapp.com/us-en/ontap/networking/ontap_port_usage_on_a_storage_system_overview.html), [cluster peering](https://docs.netapp.com/us-en/ontap/peering/prerequisites-cluster-peering-reference.html), [AutoSupport](https://docs.netapp.com/us-en/ontap/system-admin/requirements-autosupport-reference.html), [NFS 3 ports](https://docs.netapp.com/us-en/ontap/nfs-admin/modify-ports-used-nfsv3-services-task.html)

## See also

- [How ONTAP works](how-it-works.md)
- [ONTAP operations](../operations/index.md)
- [ONTAP troubleshooting](../troubleshooting/index.md)
