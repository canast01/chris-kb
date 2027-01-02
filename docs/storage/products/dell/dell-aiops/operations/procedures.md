---
tags:
  - dell
  - operations
description: "Step-by-step Dell AIOps (formerly CloudIQ) tasks: plan maintenance, connect a system, act on alerts and health issues, and remove a system."
---
# Dell AIOps — Procedures

<div class="kb-summary">
Common Dell AIOps tasks, step by step: maintenance, connecting a system, alerts, health issues and removing a system.

*Applies to: Dell AIOps (formerly CloudIQ)*
</div>

```d2
direction: down
q: "What do you need to do?"
con: "Connect a system"
mnt: "Plan maintenance"
rev: "Act on an alert or health issue"
rep: "Make a report"
sys: "Do it on the storage system"
ciq: "Do it in Dell AIOps"
q -> con -> sys
q -> mnt -> sys
q -> rev -> sys
q -> rep -> ciq
```

## Before you begin

- **Access:** the Admin or Standard role. Webhooks and API keys also need the DevOps role
- **Timing:** looking at Dell AIOps changes nothing. Work on the storage systems needs your normal change process
- **Check first:** the system isn't already being updated or moved

## Plan maintenance

!!! danger "Command that turns off alerts removed"
    The old CloudIQ page used the API to turn off a system's alerts, so you could miss a real fault. Dell's API only reads. If you used that command, check that the alerts are on, then send a test alert.

1. Write down the health score and every open issue, so you can compare later
2. **Plan how you'll spot faults during the work.** Don't turn off every alert. If some must be paused, get approval, write down which ones and when they'll be turned on again, and make sure someone watches the system
3. If hosts will have only one path during the work, you can **temporarily pause host connection checks** in the health score, for Unity XT and SC Series. File system capacity checks can be paused for Unity XT and PowerMax. Set a reminder to turn them on again
4. Do the work on the storage system
5. Turn on everything you paused, then check that nothing is still paused
6. **Send a test alert, and make sure it reaches the right person**
7. Follow the [checks after a change](health-checks.md#after-a-change)

## Connect a system

1. Check that it has a valid support contract, and that you have approval to send its data to Dell
2. Find out how this type connects. See [Deploy](../deploy/index.md#connect-each-system)
3. In the system's support settings, choose your gateway. Port 9443 must be open from the system to the gateway
4. Turn on [cloud monitoring](../deploy/index.md#turn-on-cloud-monitoring) on the system
5. In Dell AIOps, go to **Monitor > Infrastructure** and check that it's there, with a recent Last Contact Time
6. Add [tags](../architecture/design-standards.md#system-tagging), and add the system to your own list
7. Send a **test alert** from the system, and check that people's **Sites and Systems** filters don't hide it

## Act on an alert

Alerts come from the storage system. They can only be cleared **on the system itself**.

1. Open the alerts list under **Monitor**, and filter by date, system or product
2. Select **Details** to read more
3. Fix the cause, then clear the alert in the system's own tool, for example Unisphere
4. Keep notes and the owner in your ticket. Dell's paper doesn't describe a place for them in Dell AIOps

## Act on a health issue

1. Go to **Monitor > Health Issues**, and select **Details** to read the recommended fix
2. Plan the fix, and do it in an approved change window
3. If you need Dell, open a case. Open cases are listed under **Monitor > Service Requests**
4. Afterwards, check that the issue is gone, **and** check the system itself

## Remove a system

1. Close or hand over its open cases and tickets
2. Turn off its connection to Dell, as its own guide describes. **Do this only when the system is really going away**: after this, Dell can't see its faults
3. Dell's paper doesn't describe removing a system from the screens. If it stays listed, ask Dell support
4. Update your own list, webhooks, reports and filters

## Other tasks

- Reports and exports: [Reporting](../reporting/index.md)
- Emails: [Alerts](../alerts/index.md#emails)
- Performance anomalies: [Insights](../insights/index.md#check-a-performance-anomaly)
- Replace an API key: [Lifecycle](../lifecycle/index.md#replace-an-api-key)

## Verify

- The system's Last Contact Time is after your change
- A test alert reached the right person
- Nothing is still paused, and the ticket says what you did

## See also

- [Health Checks](health-checks.md)
- [Deploy](../deploy/index.md)
- [Troubleshooting](../troubleshooting/index.md)
