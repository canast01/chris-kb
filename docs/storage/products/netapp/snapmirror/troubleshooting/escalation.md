---
tags:
  - netapp
  - troubleshooting
search:
  boost: 1.5
description: "What to collect and what to avoid when you open a SnapMirror case with NetApp."
---
# SnapMirror — Escalation

<div class="kb-summary">
What to collect and what to avoid when you open a SnapMirror case with NetApp.

*Applies to: SnapMirror Async, Sync, SM-BC, SVM-DR on ONTAP 9.x*
</div>
![SnapMirror — Escalation](../../../../../assets/storage-netapp-snapmirror-troubleshooting-escalation.svg)

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** replace the example names, and check **both paths and the cluster** before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real cluster**

- **Support agreement:** use it for severity levels, response times and phone numbers

---

## Before you open a case

1. If production or DR is at risk, **call NetApp now**. Don't wait to collect everything.
2. Find out which copy clients are using, and what data could be lost.
3. Note when the problem started, the last successful transfer and any recent changes.
4. Collect the details below from **both clusters**.

## Collect the details

```bash
# On both clusters
cluster image show
cluster identity show
snapmirror show -instance
snapmirror show-history
cluster peer show -instance
event log show -message-name snapmirror*
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/snapmirror-show.html
```

If the case is about active sync, include `snapmirror mediator show`. Include the snapshot
lists for the affected volumes too.

If your company lets you send AutoSupport data to NetApp, run this on both clusters:

```bash
system node autosupport invoke -node * -type all -message "SnapMirror case <case-number>"
system node autosupport history show -node *
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/system-node-autosupport-invoke.html
```

Check that the history shows it was sent. Don't put private details in the message.
Remove passwords, keys and other private details from any files you send, and upload them
only to the location NetApp gives you.

## What NOT to Do

| Don't | Why | Do this instead |
|---|---|---|
| Resync before you know which copy is correct | It can delete newer data on its destination | Compare both copies first |
| Delete snapshots to free up space | You may need them for a resync | Add space or ask NetApp |
| Restore a vault with break and reverse resync | NetApp doesn't support using `break` this way, and resync can delete newer data | Use the [restore steps](../../operations/backup-restore/#restore-a-full-volume-from-a-vault) |
| Delete and recreate the relationship or peer | It can remove details and snapshots you need | Ask NetApp |
| Delay an approved DR failover for a support case | Clients may stay offline longer than necessary | Follow your DR plan and call NetApp |

---

## Verify resolution

- Every affected relationship is healthy, and its lag is within your RPO
- Application owners have checked the data
- The case notes explain the cause and any follow-up work

---

## See also

- [SnapMirror — Diagnostics](../diagnostics/)
- [SnapMirror — Common Issues](../common-issues/)

---
