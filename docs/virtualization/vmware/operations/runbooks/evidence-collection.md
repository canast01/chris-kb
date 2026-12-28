---
tags:
  - operations
description: "What to collect before a support case or incident review, and how to export vCenter and ESXi logs."
---
# Evidence Collection Runbook

<div class="kb-summary">
Collect the facts and the logs before they're overwritten, for a support case or an incident review.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: right

t: "Facts\ntime, scope, error"
s: "Screenshots\nalarms, tasks, events"
l: "Logs\nvCenter, hosts"
c: "Check for\npasswords"
u: "Upload to\nthe case"

t -> s -> l -> c -> u
```

!!! danger "Check for passwords before you share anything"
    Logs, screenshots and support bundles can contain passwords, keys and customer data. Follow [these rules](../../reference/quick-reference/escalation-checklist.md) first.

## Before you begin

- **Service comes first,** but collect what you can **before a reboot**. A reboot can delete the cause
- **Access:** *Global → Diagnostics* in vCenter, or `root`
- **Space:** log bundles are large

## Step 1: Write down the facts

- When did it start and end? Include the **time zone**
- What's affected: VMs, hosts, cluster, datastore, network?
- What's the exact error text?
- What changed in the last days?
- What have you already tried, and when?

## Step 2: Screenshots

- [ ] Triggered alarms
- [ ] **Monitor → Tasks** and **Monitor → Events** for the affected object
- [ ] Performance charts for the time of the problem
- [ ] The host's console, if it shows a purple screen

Vendors can't search in a picture, so copy the error text too.

## Step 3: Logs

### vCenter

**In the vSphere Client:** right-click vCenter, then **Export System Logs**. Select the affected hosts, and include the vCenter and client logs.

**If the client doesn't open:** log in to `https://<vcenter-fqdn>:5480`, then **Actions → Create Support Bundle**.

**If that doesn't work either,** use SSH as `root`, then `shell`:

```bash
df -h /storage/log /storage/core
vc-support -l
```

The file is in `/storage/log`. If that disk is nearly full, write to another one: `vc-support -w /storage/core`. A full log disk stops vCenter ([KB 418919](https://knowledge.broadcom.com/external/article/418919)).

All three ways: [KB 330178](https://knowledge.broadcom.com/external/article/330178).

### ESXi host without vCenter

```bash
vm-support -w /vmfs/volumes/<datastore>
```

Core dumps can contain data from memory. Tell support and your security team if you include them.

### Hardware

Export the hardware log from the server's remote console (iDRAC, iLO).

## Step 4: Hand it over

1. Name the files with the ticket number, the host and the date.
2. Check them for passwords.
3. Upload them with the vendor's official upload, to the right case.
4. Delete large bundles from vCenter afterwards. Old ones fill the log disk.

## Verify

- [ ] Somebody who wasn't there can understand the notes
- [ ] Times in the notes and logs match, or the difference is written down
- [ ] The files open, and support confirms that they arrived

## See also

- [Escalation checklist](../../reference/quick-reference/escalation-checklist.md)
- [Incident Response](incident-response.md)
- [RCA Template](rca-template.md)
