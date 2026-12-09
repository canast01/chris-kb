---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Dell PowerScale OneFS diagnostics: read-only isi commands for health, events, SyncIQ, quotas, capacity and network, log locations, and support bundles, from Dell's OneFS 9.13 guides."
---
# PowerScale — Diagnostics

<div class="kb-summary">
How to gather diagnostic information on a PowerScale cluster (OneFS 9.13) with read-only isi commands from Dell's OneFS guides: cluster and node health, events, SyncIQ, quotas, capacity, network, logs and support bundles.

*Applies to: PowerScale OneFS 9.x (formerly Dell EMC Isilon)*
</div>

![PowerScale — Diagnostics](../../../../../assets/storage-dell-powerscale-troubleshooting-diagnostics.svg)

## Before you begin

<!-- b1-ps -->
Commands come from Dell's **PowerScale OneFS 9.13 CLI Command Reference** and **Administration Guide**, and only read
information. Nothing was run on a real cluster. Note the time the problem started.

## Step 1: Cluster and Node Health

```text
isi status --verbose
isi devices node list
isi devices drive list --node-lnn all
isi batterystatus list
```

## Step 2: Events

```text
isi event groups list
isi event events list
```

## Step 3: SyncIQ

```text
isi sync policies list
isi sync jobs list
isi sync reports list
isi sync target list
```

Dell's guide says details of TLS authentication failures between clusters are in `/var/log/messages` on the source and
target.

## Step 4: Quotas and Capacity

```text
isi quota quotas list --exceeded
isi storagepool list
isi storagepool health
isi statistics system
isi statistics drive
```

## Step 5: Network and Authentication

```text
isi network pools list
isi network interfaces list
isi auth status
isi auth mapping token <user> --zone <zone>
```

## Step 6: Background Jobs

```text
isi job status
isi job events list
```

## Step 7: Support Bundle

```text
isi diagnostics gather start
isi diagnostics gather status
```

`isi_gather_info` also collects logs. Use the one Dell Support asks for.

## Log Locations

| Log | Path (from Dell's guide) |
|---|---|
| System messages, per node | `/var/log/messages` |
| Cluster events | `/var/log/isi_celog_events.log` |
| NDMP | `/var/log/isi_ndmp_d` |

## Verify resolution

- The original symptom has stopped
- `isi event groups list` shows no new related events

---

## See also

- [PowerScale — Common Issues](../common-issues/)
- [PowerScale — Escalation](../escalation/)
