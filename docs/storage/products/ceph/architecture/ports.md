---
tags:
  - ceph
  - networking
  - firewall
  - ports
  - storage
description: "Which firewall ports Ceph needs: for clients, between the servers, for S3, NFS, the dashboard and monitoring."
---
# Ceph — Ports and Network Requirements

<div class="kb-summary">
Which ports must be open, and from where.

*Applies to: Ceph Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
c: "Clients"
m: "Monitors\n3300, 6789"
o: "OSD servers\n6800-7568"
g: "S3 gateway\n80 or 443"
c -> m: "RBD, CephFS"
c -> o: "data"
c -> g: "S3"
```
## For Clients

| Uses | To | Port (TCP) |
|---|---|---|
| RBD, CephFS, RADOS | Monitors | **3300**. Old clients also 6789 |
| RBD, CephFS, RADOS | **all** servers with OSD, MGR or MDS | **6800–7568** |
| S3, Swift | Gateway | **80**, or **443** with TLS |
| NFS | NFS server | 2049 |
| iSCSI | Gateway | 3260 |
| NVMe over TCP | Gateway | 4420, 8009 |
| SMB | SMB server | 445 |

- **Open the whole range 6800–7568.** After a restart, a service can take another port
- **S3 on port 7480?** Only without cephadm. The old page said that it's always 7480
- **NFS version 3** also needs 111 and one more port. cephadm doesn't open them

## For Admins

| To | Port (TCP) | For |
|---|---|---|
| MGR servers | 8443 | Dashboard |
| Grafana | 3000 | Charts, also those in the dashboard |
| Prometheus | 9095 | Measured values |
| Alertmanager | 9093 | Alerts |

## Between the Ceph Servers

Simplest: **no firewall between them**, in a network of their own. Otherwise:

| From | To | Port (TCP) |
|---|---|---|
| all | Monitors | 3300, 6789 |
| all | OSD, MGR, MDS | 6800–7568 |
| **every** MGR server | all servers | 22 (SSH) |
| Prometheus | all servers | 9100, 9926 |
| Prometheus | MGR servers | 9283, 8765 |
| Prometheus | NFS server | 9587 |
| Alertmanager | Alertmanager | 9094, also UDP |

- A second network only for copies between OSDs isn't needed. Use it only if one isn't fast enough
- If `firewalld` runs, cephadm opens most ports by itself

Source, with all services: [Ceph's port list](https://docs.ceph.com/en/latest/cephadm/ports/).

## Verify

```bash
# From a client
nc -zv <monitor> 3300
nc -zv <osd-server> 6800
# On a server with the admin key: which ports are really used?
ceph orch ps
ceph mgr services
```

## See also

- [Ceph — How It Works](how-it-works/index.md)
- [Ceph — Deploy](../deploy/index.md)
- [Ceph — Hardening](../security/hardening/index.md)
