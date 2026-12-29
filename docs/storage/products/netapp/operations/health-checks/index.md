---
tags:
  - netapp
  - operations
description: "A short daily, weekly and before-a-change check for all your ONTAP clusters, with what each result means."
---
# NetApp Operations — Health Checks

<div class="kb-summary">
A short check for all your ONTAP clusters: every day, every week, and before a change.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>

```d2
direction: down
c: "Run the daily check on each cluster"
q: "All good?" {shape: diamond}
w: "Write it down. Done"
f: "Look at the detail page"
n: "Data at risk: phone NetApp"
c -> q
q -> w: "yes"
q -> f: "no"
f -> n: "node, disk group or full tier"
```

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** the names and addresses are examples. Replace them, and check the cluster name in the prompt before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's guides, but **weren't run on a real cluster**

## Run This Routine

These commands only show information. Run them on **every** cluster:

```bash
cluster show
system health status show
system health alert show
storage failover show
storage disk show -broken
storage aggregate show -state !online
storage aggregate show -percent-used >80 -fields percent-used,availsize
volume show -state !online
volume show -percent-used >85 -fields percent-used,available
network interface show -status-oper down
network interface show -is-home false
snapmirror show -healthy false -fields state,lag-time,unhealthy-reason
event log show -severity EMERGENCY|ALERT|ERROR -time >1d
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/index.html
```

| Command | Good result |
|---|---|
| `cluster show` | Every node is `true` and `true` |
| `system health status show` | `ok`. The value `ok-with-suppressed` means that someone hid an alert. Find out why |
| `storage failover show` | Takeover is possible, and the state is `Connected to` the partner |
| `storage disk show -broken` | Nothing |
| The two `!online` commands | Nothing, or only volumes that you know are offline |
| The two `-percent-used` commands | Nothing. **80 and 85% are a start.** Choose your own, from how fast you grow |
| The two `network` commands | Nothing |
| `snapmirror show -healthy false` | Nothing. Run it on the **destination** cluster |
| `event log show` | Nothing new |

- **"There are no entries" is good. A command error isn't.** Read the message
- Healthy SnapMirror can still be **too late**. Check the lag with [SnapMirror — Health Checks](../../snapmirror/operations/health-checks.md)
- For more detail, use [ONTAP — Health Checks](../../ontap/operations/health-checks.md)

## Every week

1. Open [Digital Advisor](https://docs.netapp.com/us-en/active-iq/). Look at the new risks and at systems that are nearly full
2. Check that AutoSupport works: `system node autosupport history show`
3. Look at your open cases on the [NetApp Support Site](https://mysupport.netapp.com/)
4. Check spare disks: `storage aggregate show-spare-disks`
5. Compare the space with last week. When will it be full?

## Every month

- **Restore something.** A backup that nobody has tested isn't safe
- Check the [ONTAP release notes](../../ontap/release-notes.md) and [NetApp security advisories](https://security.netapp.com/advisory/)
- Check when licenses and certificates end. **Don't let the cluster's web certificate run out:**

```bash
system license show
security certificate show -fields expiration
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/security-certificate-show.html
```

## Before a change

- [ ] The daily check is clean on this cluster **and** its SnapMirror partner
- [ ] Takeover is possible
- [ ] No disk rebuild or volume move is running
- [ ] You have a recent backup outside this cluster
- [ ] You told NetApp about the [planned work](../alerts/index.md#autosupport)
- [ ] You know how to undo the change, and when to stop

Run the daily check **again after the change**, and compare.

## Verify

- You checked every cluster, not only the main one
- Each fault has an owner and a date

## See also

- [NetApp — Alerts](../alerts/index.md)
- [NetApp — Support Cases](../support-cases/index.md)
- [ONTAP — Morning Health Check](../../ontap/operations/morning-health-check/index.md)
