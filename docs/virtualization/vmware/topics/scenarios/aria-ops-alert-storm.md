---
tags:
  - scenarios
  - vmware
  - aria-operations
description: "Hundreds of alerts at once usually have one cause: find the first one, fix it, and tune the alerts afterwards."
---
# Aria Operations Alert Storm

<div class="kb-summary">
Hundreds of alerts usually have one cause. Find the first alert and what the objects share, fix that, and tidy up the alerts later.

*Applies to: Aria Operations 8.18, checked against the 8.18 manual*
</div>

```d2
direction: down

a: "Hundreds of alerts"
b: "Are users affected?" {shape: diamond}
c: "Raise a major\nincident now"
d: "Is planned work\ngoing on?" {shape: diamond}
e: "Check that it explains\nall the alerts"
f: "Sort by time.\nFind the first alert"
g: "What do the\nobjects share?"
h: "Check it at\nthe source"
i: "Fix the cause"
j: "Watch the\nalerts clear"
k: "Tune the alerts\nlater"

a -> b
b -> c: yes
c -> f
b -> d: no
d -> e: yes
d -> f: no
e -> f
f -> g
g -> h
h -> i
i -> j
j -> k
```

## Step 1: Check the users first

1. Ask the service desk what users see. **An alert storm with no users affected can wait a few minutes. A real outage can't.**
2. Check the change calendar. Planned work can explain the alerts, but check that it explains **all** of them.
3. Open **one** incident for the storm, not one for each alert.

**Is Aria Operations itself the problem?** If everything turned red or grey at the same moment, check its own health and its connection to vCenter first.

## Step 2: Find the first alert

1. Go to **Operations → Troubleshoot → Alerts**.
2. Set the quick filter to **Status → Active**.
3. Change **Group By**:

| Group by | It shows |
|---|---|
| **Time** | Which alerts came first |
| **Definition** | Whether it's one alert, hundreds of times |
| **Object Type** | Whether hosts, datastores or VMs are affected |
| **Criticality** | What to look at first |

**The first alert is a clue, not proof.** Data is collected every few minutes, and some alerts wait for several rounds. The cause can show up after its effects.

## Step 3: Find what they share

Go from the VMs down to what they have in common:

| The affected VMs share | Suspect | Check it here |
|---|---|---|
| One host | The host, or its network cards | vCenter: the host's **Monitor → Events** |
| One datastore | Storage, or the path to it | [Storage path loss](storage-apd-datastore-inaccessible.md) |
| One vSAN cluster | vSAN | **Monitor → vSAN → Skyline Health** |
| One NSX segment or edge | NSX | [NSX edge failure](nsx-edge-failure-bgp-down.md) |
| Nothing, but many sign-in or certificate errors | Time or DNS | [Time problems](ntp-drift-sso-certificate.md) |
| Everything | vCenter, or the monitoring itself | [vCenter is down](vcenter-down.md) |

**Troubleshooting Workbench** can help. Open an alert, and click **Troubleshoot** at the top right. Make the scope wider to include the host, cluster and datastore. It lists changes and unusual values from the same time ([Aria Operations 8.18 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Treat them as hints.

## Step 4: Check it at the source

**Don't fix anything because of an alert alone.** Confirm it in vCenter, on the host, on the storage or in NSX. Then follow the page for that problem.

If you use Aria Operations for Logs, look at the few minutes **before** the first alert.

## Step 5: Handle the alerts

Know what each action does ([Aria Operations 8.18 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)):

| Action | What it does | Use it when |
|---|---|---|
| **Take Ownership** | Shows that you're working on it | Always |
| **Suspend** | Hides the effect for a number of minutes. The alert comes back if the problem is still there | You're working on it |
| **Cancel** | Removes the alert. **It doesn't fix anything.** Most come back at the next check if the problem is still there | The problem is fixed, but the alert stayed |
| **Deactivate** | Switches the alert off for a policy | Only after a review |

!!! warning "Careful with alerts about events and faults"
    If you cancel one of these, it only comes back when a **new** event happens. The old problem can still be there, with nothing on the screen.

An older version of this page said that cancelled alerts don't come back. That was wrong for most alerts.

## Step 6: Tune later, not during the storm

A day or two later, look at which alerts helped:

- **Maintenance:** use a maintenance schedule for planned work. No data is collected and no alerts are sent for those objects during that time ([Aria Operations 8.18 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). **Real problems are hidden too**, so keep it short
- **Too sensitive:** raise the **wait cycle** of the symptom, so that it must last longer
- **Not useful:** change it in the **policy** for the group that needs it, not for everyone
- **Notifications:** send only the alerts that need a person

Change one thing at a time. Write down the old value. **Don't copy limits from the internet**: use what's normal for your own systems.

## Verify

- [ ] The cause is fixed, and confirmed at the source
- [ ] The alerts cleared **on their own**
- [ ] Nothing is still suspended, deactivated or in maintenance mode by mistake
- [ ] Users confirm that it works
- [ ] The incident says which alert should have told you first

## See also

- [Alert Management](../../products/aria-operations/operations/alert-management.md)
- [Incident Response](../../operations/runbooks/incident-response.md)
- [VM performance is poor](vm-performance-degraded.md)
- [Scenarios](index.md)
