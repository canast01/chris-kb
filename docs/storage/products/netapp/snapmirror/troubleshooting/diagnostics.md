---
tags:
  - netapp
  - troubleshooting
search:
  boost: 1.5
description: "Read-only checks for SnapMirror relationships, cluster peers, network interfaces, events and the Mediator."
---
# SnapMirror — Diagnostics

<div class="kb-summary">
Read-only checks for SnapMirror relationships, cluster peers, network interfaces, events and the Mediator.

*Applies to: ONTAP 9.x SnapMirror (Async, Sync, SM-BC, SnapVault)*
</div>
![SnapMirror — Diagnostics](../../../../../assets/storage-netapp-snapmirror-troubleshooting-diagnostics.svg)

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** replace the example names, and check **both paths and the cluster** before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real cluster**

These checks don't change replication. **Don't abort, remove or resync anything** until
you know the cause.

---

## Step 1 — Check relationship health and lag

```bash
# Destination cluster
snapmirror show -fields state,status,healthy,unhealthy-reason,lag-time,last-transfer-error
snapmirror show-history
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/snapmirror-show.html
```

If nothing is listed, that doesn't prove that everything is healthy. Compare the full list
with your records, and check that you're on the **destination** cluster.

## Step 2 — Check the cluster peer connection

```bash
# On both clusters
cluster peer show -instance
cluster peer health show
cluster peer show -fields auth-status-operational,encryption-protocol
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/cluster-peer-show.html
```

## Step 3 — Check intercluster LIFs

```bash
# On both clusters
network interface show -service-policy default-intercluster
network ping -lif <intercluster-lif> -vserver <cluster> -destination <remote-intercluster-address>
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/network-ping.html
```

If you use a custom service policy, list its LIFs too. Ping doesn't test TCP ports 11104
and 11105, so check your firewall as well. See [Ports](../../architecture/ports/).

## Step 4 — Check events

```bash
# On both clusters
event log show -message-name snapmirror*
event log show -severity EMERGENCY -time >24h
event log show -severity ALERT -time >24h
event log show -severity ERROR -time >24h
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/event-log-show.html
```

These show events from the last 24 hours. Run all three, because `ERROR` alone doesn't
include the more serious levels. NetApp's reference doesn't list a `critical` severity.

## Step 5 — Check active sync

```bash
# On both clusters. Expected: connection status "connected" and quorum status "true"
snapmirror mediator show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/snapmirror-mediator-show.html
```

The ONTAP Mediator uses **TCP 31784** by default, not 443. If it isn't connected, automatic
failover may not work. Don't remove and add it again just to clear an error. ONTAP Cloud
Mediator has [different requirements](https://docs.netapp.com/us-en/ontap/snapmirror-active-sync/cloud-mediator-requirements-concept.html).

## Step 6 — Collect details for NetApp

Save the output from both clusters, then follow [Escalation](../escalation/). ONTAP's
command line isn't a Linux shell. Use your SSH program to save output, because Linux
options such as `$(date)`, `tee` and `> /tmp/file` won't work there.

---

## Verify resolution

- Every expected relationship is listed and healthy, and its lag is within your RPO
- Peer connections are healthy on both clusters
- For active sync, the Mediator is connected and its quorum status is `true`

---

## See also

- [SnapMirror — Common Issues](../common-issues/)
- [SnapMirror — Escalation](../escalation/)
- [SnapMirror — Health Checks](../../operations/health-checks/)
