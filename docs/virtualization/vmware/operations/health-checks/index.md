---
tags:
  - operations
  - vmware
description: "Which VMware health check to use and when: daily, before a change, after a change, weekly and monthly, plus a ten-minute routine."
---
# Virtualization Health Checks

<div class="kb-summary">
Is VMware healthy? Pick the check that fits, or take the ten-minute tour below.

*Applies to: vSphere 8.0, vSAN and NSX*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="daily-health-check/"><strong>Daily Health Check</strong><span>Every day, with commands.</span></a>
<a class="kb-card" href="../morning-health-check/"><strong>Morning Health Check</strong><span>Every day, with the mouse.</span></a>
<a class="kb-card" href="pre-change-check/"><strong>Pre-Change Check</strong><span>Before you change anything.</span></a>
<a class="kb-card" href="post-change-validation/"><strong>Post-Change Validation</strong><span>Did the change break something?</span></a>
<a class="kb-card" href="management-access-check/"><strong>Management Access Check</strong><span>Each week: can you still sign in everywhere?</span></a>
<a class="kb-card" href="alert-review/"><strong>Alert Review</strong><span>Which alarms are real, and who owns them?</span></a>
<a class="kb-card" href="capacity-review/"><strong>Capacity Review</strong><span>Each month: how long will the space last?</span></a>
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. vCenter and hosts"
b: "2. Alarms"
c: "3. Storage and vSAN"
e: "4. NSX"
f: "5. Backups"
a -> b -> c -> e -> f
```
## Run This Routine

Ten minutes in the vSphere Client. You only look, and change nothing.

| | Look here | Good |
|---|---|---|
| 1 | *Hosts and Clusters* | every host is connected, except for planned maintenance |
| 2 | Cluster → *Summary* | vSphere HA is on, with no warning |
| 3 | vCenter (top of the tree) → *Monitor → Triggered Alarms* | nothing red without an owner |
| 4 | *Datastores* | at least 20% free. vSAN has its [own limits](capacity-review.md) |
| 5 | Cluster → *Monitor → vSAN → Skyline Health* | no red test |
| 6 | NSX Manager → *System → Appliances* | the cluster is *Stable* |
| 7 | *Recent Tasks* | nothing failed, nothing hangs |
| 8 | your backup product | every job ran last night, and worked |

**No NSX or vSAN?** Skip those lines.

### Does vCenter Answer?

If you can't open the vSphere Client, run this on your computer:

```bash
# Never skip the certificate check with -k
curl --cacert /path/to/ca.pem -s -o /dev/null -m 10 -w '%{http_code}\n' https://<vcenter>/ui/
# How long is the certificate good for?
openssl s_client -connect <vcenter>:443 </dev/null 2>/dev/null | openssl x509 -noout -enddate
```

- `200` or `302`: it answers. Now check the sign-in
- `503`: vCenter is still starting, or a service is down
- `000`: no connection, or a certificate problem

Less than 60 days on the certificate? [Plan the renewal](../runbooks/certificate-renewal-planning.md).

## Something Is Wrong

| You see | Go to |
|---|---|
| vCenter doesn't answer | [vCenter Down](../../topics/scenarios/vcenter-down.md) |
| A host is *Not responding* | [ESXi Host Disconnected](../../topics/scenarios/esxi-host-disconnected.md) |
| vSAN is red | [vSAN Degraded Objects](../runbooks/vsan-degraded-objects.md) |
| A datastore is full | [Datastore Full](../../topics/scenarios/datastore-full-capacity-alarm.md) |
| A backup failed | [Backup Failure](../runbooks/backup-failure.md) |
| Something else | [Virtualization Troubleshooting](../troubleshooting/index.md) |

## Verify

- Every line was checked, and the result is written down
- Every problem has a ticket and an owner

## See also

- [Virtualization Runbooks](../runbooks/index.md)
- [VMware Scenarios](../../topics/scenarios/index.md)
