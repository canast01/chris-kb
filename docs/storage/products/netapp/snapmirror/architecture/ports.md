---
tags:
  - snapmirror
  - netapp
  - networking
  - firewall
  - ports
  - replication
description: "Network ports for SnapMirror between clusters, active sync and the ONTAP Mediator."
---
# NetApp SnapMirror — Ports and Network Requirements

<div class="kb-summary">
Network ports for SnapMirror between clusters, active sync and the ONTAP Mediator.

*Applies to: ONTAP 9.x (SnapMirror and SnapVault)*
</div>
![NetApp SnapMirror — Ports and Network Requirements](../../../../../assets/storage-netapp-snapmirror-architecture-ports.svg)

## Before you begin

- Use **intercluster LIFs** for replication between clusters. Management LIFs can't replace them.
- Every intercluster LIF must be able to reach every one on the other cluster.
- From ONTAP 9.20.1, some async relationships can send their data over Fibre Channel.
  **They still need the intercluster IP network** for cluster communication and management.

## Intercluster Replication Ports

Allow these in **both directions**. Either cluster can start a connection, so allowing only
replies isn't enough.

| Port | Between | Use |
|---|---|---|
| ICMP | Intercluster LIFs | Cluster peering |
| TCP 11104 and 11105 | Intercluster LIFs | Cluster communication and data transfer |
| TCP 443 | Intercluster LIFs | Not needed to set up peering with the CLI. Needed if you use System Manager to set up data protection |

Source: [peering requirements](https://docs.netapp.com/us-en/ontap/peering/prerequisites-cluster-peering-reference.html)

## Active sync ports

Active sync needs the ICMP and TCP ports above, plus these:

| Port | From | To | Use |
|---|---|---|---|
| TCP 3260 | Intercluster LIFs | Intercluster LIFs, both directions | LUN consensus |
| TCP 443 | Intercluster LIFs | Intercluster LIFs, both directions | Cluster management |
| TCP 31784 | **Cluster and node** management LIFs | ONTAP Mediator | REST API and quorum |
| TCP 22 | Your management hosts | ONTAP Mediator | Managing the Mediator |

If you use Active IQ Unified Manager, NetApp also lists TCP 10000. ONTAP Cloud Mediator has
[different requirements](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/cloud-mediator-requirements-concept.html).
Source: [active sync ports](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/network-port-requirements.html)

## Cloud SnapMirror

Check NetApp's
[SnapMirror Cloud guide](https://docs.netapp.com/us-en/ontap/data-protection/cloud-backup-with-snapmirror-task.html)
and your storage provider's network requirements. The old rule used the cluster management
LIF, but the NetApp pages checked for this update **don't confirm that**. Check with NetApp
before you change firewall rules.

## Verify

```bash
# On both clusters
cluster peer show -instance
cluster peer health show
cluster peer show -fields auth-status-operational,encryption-protocol
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/cluster-peer-show.html
```

---

## See also

- [NetApp ONTAP — Ports](../../ontap/architecture/ports.md)
- [NetApp SnapCenter — Ports](../../snapcenter/architecture/ports.md)
- [NetApp ONTAP — Architecture](../../../ontap/architecture/how-it-works/)
