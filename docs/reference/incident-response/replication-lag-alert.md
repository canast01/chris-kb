---
tags:
  - disaster-recovery
  - netapp
  - vmware
  - incident-response
description: "First actions when the copy at the other site is too old: measure the gap, rule out damaged data, find the cause and let replication catch up."
---
# INC-004: Replication Lag / DR Gap Alert

<div class="kb-summary">
The copy at the other site is older than allowed. Find out how old it is, and make sure that you don't copy damaged data.

*Applies to: NetApp SnapMirror · vSphere Replication*
</div>

The *RPO* is how much data, in time, you accept to lose. With an RPO of 1 hour, a copy that is 3 hours old is a **P1**: if the main site fails now, you lose 3 hours.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "How old is the copy?\nTell the app owner"
b: "Could the source data\nbe damaged?" {shape: diamond}
c: "Stop. Call security.\nProtect both copies"
d: "Find the cause"
e: "Let it catch up"
a -> b
b -> c: "yes, or not sure"
b -> d: "no"
d -> e
```

## First Ten Minutes

1. **Measure the gap.** On ONTAP, run this on the **destination** cluster:

    ```text
    snapmirror show -fields state,status,healthy,unhealthy-reason,lag-time,last-transfer-error
    ```

    In vSphere: **Site Recovery → Replications**, column *last sync*.

2. **Tell the app owner** how old the copy is. They may want to delay risky work.
3. **One relationship, or all?** All at once point to the link, a firewall or a full destination.
4. **Look at the amount of changes.** Much more than normal can be a batch job. It can also be [ransomware](ransomware-detection.md).

!!! danger "Damaged data travels too"
    Not sure that the source is good? Then **don't start an update.** The copy at the other site may be your last good one.

## Usual Causes

| Cause | How you see it |
|---|---|
| The link is slow or full | All relationships are late. Ask the network team |
| Too many changes for the link | Late at the same time every day, or since a new app |
| A speed limit (throttle) | `snapmirror show -fields throttle` |
| The destination is full | `volume show -vserver <svm> -volume <volume> -fields available,percent-used` |
| The schedule is missing or too rare | `snapmirror show -fields schedule,policy` |
| Network between the clusters | `cluster peer health show` |

## Let It Catch Up

1. **Repair the cause** first.
2. **Speed limit?** You can lift it on the destination. A change works from the **next** update on, not for the one that runs now. Write down the old value, and set it again afterwards:

    ```text
    snapmirror modify -destination-path <svm>:<volume> -throttle unlimited
    ```

3. **Full destination?** [Grow the volume](../../storage/products/netapp/ontap/operations/procedures.md#grow-a-volume).
4. Wait for the next update, or start one when the source is good. A large backlog takes time.

## Don't

- **Don't run `break`, `resync`, `initialize`, `delete`, `release` or `abort`** just to clear an error. Some of them can delete data or leave you without a copy
- **Don't delete snapshots** that start with `snapmirror`
- **Don't choose a shorter RPO** to fix lag. It makes it worse

## Verify

- [ ] The lag is under the RPO for several updates, also in the busiest hour
- [ ] `healthy` is `true`, and there's no transfer error
- [ ] The old speed limit is back
- [ ] The app owner knows that the gap is closed

## See also

- [SnapMirror: common issues](../../storage/products/netapp/snapmirror/troubleshooting/common-issues.md)
- [vSphere Replication: RPO violation](../../virtualization/vmware/topics/scenarios/srm-replication-lag-rpo-violation.md)
- [Monitoring thresholds](../monitoring-thresholds/index.md)
- [Incident playbooks](index.md)
