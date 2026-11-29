---
tags:
  - netapp
  - operations
description: "Common SnapMirror commands, where to run them, and the risks of each one."
---
# SnapMirror — CLI Reference

<div class="kb-summary">
Common SnapMirror commands, where to run them, and the risks of each one.

*Applies to: SnapMirror*
</div>
![SnapMirror — CLI Reference](../../../../../assets/storage-netapp-snapmirror-operations-cli-reference.svg)

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** replace the example names, and check **both paths and the cluster** before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real cluster**

---

## ONTAP CLI

| Command | Run it on | What it does |
|---|---|---|
| `snapmirror show` | Destination | Shows relationships whose destination is on this cluster |
| `snapmirror list-destinations` | Source | Shows destinations for this cluster's sources |
| `snapmirror show-history` | Destination | Shows the last 24 hours of operations |
| `snapmirror update` | Destination | Starts an update |
| `snapmirror quiesce` / `resume` | Destination | Stops or allows future transfers. **Quiesce isn't for active sync** |
| `snapmirror abort` | Destination | Stops the current transfer |
| `snapmirror break` | Destination | Makes a mirror writable. **Don't use it to restore a vault** |
| `snapmirror resync` | Destination | Restarts replication. **Can delete newer data on the destination** |
| `snapmirror restore` | Cluster that holds the volume to restore | **Can overwrite that volume** |
| `snapmirror delete` | Destination | Deletes the relationship |
| `snapmirror release` | Source | Removes the source's record. **Can delete its SnapMirror snapshots** |

When a relationship is reversed, its source and destination swap too.

### Status and Inspection

```bash
# On the destination cluster. Start with the FULL list.
snapmirror show -fields state,status,healthy,unhealthy-reason,lag-time,policy-type,schedule

# Then look for problems
snapmirror show -healthy false
snapmirror show -state Broken-off
snapmirror show -fields last-transfer-error,last-transfer-end-timestamp

# The last 24 hours of operations
snapmirror show-history
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/snapmirror-show.html
```

### Create and Initialize

Follow [Deploy](../../deploy/). To limit the transfer rate, use `-throttle` (in **KB/s**).
You can set `-schedule` when you create an XDP relationship.

### Failover, failback and deletion

Use the [procedures](../procedures/), because the order and the cluster matter:

- Don't start an update after you quiesce the relationship.
- Stop client access before the final failback update.
- Never delete `snapmirror*` snapshots by hand. You may need them for a resync.

---

## REST API

For read-only checks, use [snapmirror_health.py](../scripts/). It keeps certificate checks
on and doesn't put the password in a command.

!!! danger "Setting the state to `snapmirrored` isn't a normal update"
    On a broken async relationship, `PATCH` with `state=snapmirrored` **starts a resync**,
    which can delete newer data on the DR copy. It can also initialize or resume a
    relationship. NetApp's call to start an update is
    `POST /api/snapmirror/relationships/<uuid>/transfers`. It can also initialize a
    relationship, so check the state first.

Sources: [change a relationship](https://docs.netapp.com/us-en/ontap-restapi/patch-snapmirror-relationships-.html),
[start a transfer](https://docs.netapp.com/us-en/ontap-restapi/post-snapmirror-relationships-transfers.html)

---

## Verify

- Check the command's result in `snapmirror show-history`
- Check the state, health and lag in `snapmirror show`

---

## See also

- [Snapmirror — Procedures](../procedures/)
- [Snapmirror — Scripts](../scripts/)
- [Snapmirror — Health Checks](../health-checks/)
