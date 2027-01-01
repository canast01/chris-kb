---
description: "Dell PowerScale deployment: node minimums, network planning, first-time setup, adding nodes, SmartConnect, NFS, SMB and SyncIQ, based on Dell's OneFS 9.13 guides."
tags:
  - dell
  - deployment
search:
  boost: 1.5
---
# Dell PowerScale — Initial Deployment

<div class="kb-summary">
Deploying a Dell PowerScale cluster, based on Dell's OneFS 9.13 CLI Administration Guide: minimum node counts, planning the networks, first-time setup, adding nodes with isi devices node add, SmartConnect pools, and first NFS, SMB and SyncIQ configuration.

*Applies to: Dell PowerScale OneFS 9.10 and 9.13*
</div>

## Before you begin

<!-- b1-ps -->
Facts and commands come from Dell's **PowerScale OneFS 9.13 CLI Administration Guide** and **Command Reference**.
Nothing was run on a real cluster. First-time cluster setup uses Dell's installation guide for your node model: follow
it for racking, cabling and the setup wizard. Earlier versions of this page showed setup steps and output we couldn't
check, so they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Plan nodes\nand networks"
n_b: "Rack, cable and\nrun setup (Dell guide)"
n_c: "Add nodes"
n_d: "SmartConnect\npools"
n_e: "NFS, SMB\nand SyncIQ"
n_f: "Validate"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
n_e -> n_f
```

## Plan

| Item | From Dell's guide |
|---|---|
| Minimum nodes | Three for F200, F210, F600, F710 and F900; four for Generation 6 and PowerScale Archive and Hybrid |
| Maximum size | 252 nodes, added one node at a time |
| Node pools | A node pool needs at least three compatible nodes |
| Version compatibility | Check the PowerScale Supportability and Compatibility Guide |

Also plan the internal (back-end) network, the client (front-end) subnets and IP pools, DNS for SmartConnect, NTP,
authentication providers and licenses.

## First-Time Setup

Rack, cable and power the nodes, and run the setup wizard on the first node, as Dell's installation guide for your model
describes. The web interface then uses HTTPS on port 8080.

## Add Nodes

Dell's guide: make sure an internal IP address is free for the new node, then:

```text
isi devices node list
isi devices node add <serial-number>
```

A node running a different OneFS version is changed to match the cluster.

## SmartConnect Pools

Client access uses subnets and IP pools, with a SmartConnect DNS zone on each pool:

```text
isi network subnets list
isi network pools list
isi network pools modify <groupnet.subnet.pool> --sc-dns-zone <name>
```

Delegate the zone from your DNS servers to the subnet's SmartConnect service address.

## NFS, SMB and Authentication

Join Active Directory and create the first exports and shares as described in
[Authentication](../security/authentication.md) and [Procedures](../operations/procedures.md).

## SyncIQ

```text
isi sync policies create <name> sync <source-path> <target-host> <target-path>
isi sync jobs start <name>
isi sync reports list
```

Turn on [SyncIQ encryption](../security/encryption.md#synciq-traffic-encryption) before replicating production data.

## Validate

Run the [health-check routine](../operations/health-checks.md).

## Verify

- `isi status` shows every node, and the health-check routine passes
- Clients can mount exports and open shares through the SmartConnect name
- The first SyncIQ run succeeds

---

## See also

- [Powerscale — Procedures](../operations/procedures/)
- [Powerscale — Common Issues](../troubleshooting/common-issues/)
- [Powerscale — How It Works](../architecture/how-it-works/)
