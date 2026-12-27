---
tags:
  - servicenow
  - operations
description: "ServiceNow upgrades: clone and test, upgrade plan, schedule in Now Support, skipped records, MID Servers, checks afterward and what can be rolled back."
---
# ServiceNow — Install & Upgrade

<div class="kb-summary">
You don't install an instance yourself. Your work in an upgrade is the test: what have we changed, and does it still work?

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

c: "Clone production\nto test"
t: "Upgrade test,\nresolve skipped records"
u: "Users test"
g: "Go or no-go"
p: "Upgrade\nproduction"
v: "Check"

c -> t -> u -> g
g -> p: "go"
g -> t: "no"
p -> v
```

## Before you begin

- Roles: `upgrade_admin` for the upgrade, `clone_admin` for the clone.
- Access to Now Support, with permission to schedule upgrades.
- A test instance that nobody else needs for the time being. The clone overwrites it.
- People from the departments who have time to test. Without them, don't set a date.

## Patch or release?

| | Patch | New release, such as Brazil |
|---|---|---|
| Content | Corrections | New functions, changed behavior |
| Test | Your most important processes | Everything that you changed, and all interfaces |
| Going back | Within 10 days, see [below](#going-back) | **Not by yourself** |

Which versions are supported and until when, and which updates ServiceNow schedules for you, is shown in Now Support. Look at the date for your instance there: **don't assume that nothing happens on its own.**

## 1. Prepare

- [ ] Release notes read, for each release in between too
- [ ] List of interfaces, with someone who tests each one
- [ ] Test cases written, automated with the *Automated Test Framework* if possible
- [ ] Update sets on the test instance completed and **exported**
- [ ] Test instance freshly [cloned](../backup-restore/index.md#clone-an-instance) from production
- [ ] No other changes to the platform until the upgrade is finished

*Upgrade Console* guides you through these steps. Role: `upgrade_admin`. *Upgrade Preview* shows in advance what would be affected.

## 2. Upgrade the test instance

1. In *Upgrade Monitor* or *Upgrade Console*: *Schedule upgrade*. This takes you to Now Support.
2. Select version and time.
3. Follow the progress in *Upgrade Monitor*. Write down how long it takes. Production can take longer: more data, more nodes.
4. If *Upgrade Monitor* reports a problem with the upgrade jobs, solve it first. Otherwise the upgrade may not start.

## 3. Skipped records

If you've changed something that came with the system, the upgrade **leaves your version** and lists it as skipped. So corrections, also for security, may be missing there.

1. Open the list in *Upgrade History*, highest priority first.
2. For each one, decide: keep your version, take the new one, or merge.
3. Write down why.
4. Collect the decisions in an *Upgrade Plan* or update set, so that you don't do everything again on production.

A long list each time means: too much of the standard was changed.

## 4. Test

- [ ] Incident: create, assign, escalate, resolve, with an ordinary account
- [ ] Change with approval, request from the catalog
- [ ] Sign in with single sign-on, and with the emergency account
- [ ] Email out and in
- [ ] Each interface, in both directions
- [ ] Discovery and imports, with a comparison of the numbers
- [ ] Portal, on a phone too
- [ ] Reports that others rely on

People from the departments test their own processes. An administrator sees too much, so missing access isn't noticed.

## 5. Production

1. Change approved, users informed, people for the test available.
2. Schedule the time in Now Support.
3. Pause interfaces that can't deal with an interruption.
4. After the upgrade: apply the upgrade plan, look at the skipped records.
5. Check the MID Servers. They update themselves from `install.service-now.com`, and check for it hourly. If one is stuck: *MID Server Upgrade History*.
6. Run the tests, the short list first.
7. Look more closely at the [health checks](../health-checks/index.md) for a week.

Store applications have their own versions. They can't be downgraded, so try each update on test first.

## Going back

| What | Possible? |
|---|---|
| Patch, within the same release | Yes, for 10 days by default, one step at a time |
| Plugin | Only if it supports it. Same place, same time |
| New release back to the previous one | Not with this function. Ask Now Support **before** the upgrade what's possible |
| Store application | Can't be downgraded |

For a patch: *Rollback & Recovery > Rollback Contexts*, select it, *Rollback*. But first:

1. **Talk to Now Support.** ServiceNow asks for this itself, because the rollback also deletes evidence of the cause.
2. Ask what has been entered since then, and what would be lost.
3. The plugins `com.snc.undelete` and `com.glide.delete_recovery` must be active. Check that before the upgrade.

A single thing that doesn't work can usually be repaired faster than the whole upgrade can be undone.

## Install a MID Server

See [Deploy](../../deploy/index.md) and [Ports](../../architecture/ports.md).

## Sources

- [Before the upgrade](https://www.servicenow.com/docs/r/platform-administration/upgrade-management/um-pre-upgrade-activities.html)
- [Carrying it out](https://www.servicenow.com/docs/r/platform-administration/upgrade-management/um-implement-instance-upgrade-prod.html)
- [After the upgrade](https://www.servicenow.com/docs/r/platform-administration/upgrade-management/um-post-upgrade-activities.html)
- [What the duration depends on](https://www.servicenow.com/docs/r/platform-administration/upgrade-management/um-factors-duration.html)
- [Roll back patches and plugins](https://www.servicenow.com/docs/r/platform-administration/table-administration-and-data-management/roll-back-rollback-context.html)
- [MID Server upgrades](https://www.servicenow.com/docs/r/servicenow-platform/mid-server/c_UpgradeAndTestMIDServer.html)

## See also

- [Upgrade Readiness Checklist](../../lifecycle/upgrade-readiness/index.md)
- [Post-Upgrade Validation](../../lifecycle/post-upgrade-validation/index.md)
