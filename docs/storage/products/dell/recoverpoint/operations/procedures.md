---
tags:
  - dell
  - operations
description: "Everyday RecoverPoint tasks: check groups, pause for maintenance, test a copy, add volumes, change the RPO, and what to know before a failover."
---
# RecoverPoint — Procedures

<div class="kb-summary">
Everyday RecoverPoint tasks: check the groups, pause for maintenance, test a copy, add volumes, and what to know before a failover.

*Applies to: RecoverPoint 5.x*
</div>

A **consistency group** is a set of volumes that are copied together. Each copy has a **journal**: a diary of all changes, so you can go back to an earlier moment.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
p: "Production"
j: "Journal"
c: "Copy at the\nother site"
t: "Test server"
p -> j: "each change"
j -> c: "a bit later"
c -> t: "test a copy"
```

## Before you begin

- **Two products:** *RecoverPoint* (classic, with appliances called RPAs) and *RecoverPoint for VMs* (RP4VMs). Menus and commands differ
- **Access:** an account for RecoverPoint. Changes on hosts or storage need their owners
- **Approval:** each step that switches, tests or stops something needs it

The steps come from Dell's guides. Nothing here was run on a real system. Check your version.

## Check the Groups

Do this before and after each change. These commands only read:

```bash
ssh <cluster-mgmt-ip> -l admin      # the prompt is "RPA cluster>"
get_groups
get_group_state group=<group>
get_rpa_states
get_events_log
```

| Good | Not good |
|---|---|
| Every group is active, and copying | A group is paused, and nobody knows why |
| The delay (*lag*) is under the RPO | The lag grows |
| Nobody is testing a copy | A test from last month is still open |
| All RPAs are up | The journal is so full that old moments disappear |

Something wrong? See [Common Issues](../troubleshooting/common-issues.md).

## Pause for Maintenance

!!! danger "Pause the transfer. Don't disable the group"
    **Disable Group** deletes the journals. You lose every moment that you could go back to, and RecoverPoint must compare everything again.

1. Check that all groups are healthy.
2. In Unisphere for RecoverPoint: **Protection → Manage Protection**, choose the group, then **Status → Pause Transfer**.
3. Do the work. **During this time, the copy gets older.**
4. **Start Transfer** in the same place. It copies what it missed.
5. Wait until the lag is under the RPO again.

For several groups at once, use **Protection → Group Sets**. In RP4VMs, the commands are `pause_transfer` and `start_transfer`, each with `group=<group> copy=<copy>`.

## Test a Copy

Production goes on, and changes are still sent to the other site. They only wait in the journal there. **So don't leave a test open**: the journal fills up.

1. **Recovery → Test a Copy.**
2. Choose the group, the copy, and the moment: a bookmark or a time.
3. Follow the wizard until the test server can use the volumes. **Use a closed network.**
4. Let the app owner check the data, and write down how long it took.
5. Need something from it? **Copy it away now.** Finishing can throw away all changes that you made in the test.
6. **Recovery → Manage Recovery → Finish Testing.**
7. Check that the group is active and the lag is going down.

Forgot one? `get_group_state group=<group>` shows it. Ask the owner of the test before you finish it.

## Failover and Failback

!!! danger "No steps here, on purpose"
    If both sites write, data is lost. **A site that you can't reach may still be running.** Make sure it's off, or cut off from users and storage.

- Use a **test** for each exercise. A failover is only for a real loss of the site, with written approval
- It's done in **Recovery → Fail Over**. The wizard tests the copy first, then makes it production
- **Going back** is the same again, in the other direction: a second failover to the old production copy. Stop the apps at the DR site first
- **After an attack,** an old moment isn't proof that the data is clean. Let the security team check it on a closed system

First read [DR Failover](../../../../../backup/dr-operations/runbooks/failover/index.md). Then use Dell's guide for your exact version, or call Dell.

## Add Volumes to a Group

1. Check that there's a volume of the right size at the other site. **Everything on it will be lost.**
2. **Protection → Manage Protection**, and choose the group.
3. **Replication Sets → Add Replication Sets**, and follow the wizard.
4. Wait for the first full copy. Until then, the new volumes aren't protected.

With more volumes, the same journal reaches back **less far**. Check if that's still enough.

## Change the RPO

The RPO is how much data, in time, you accept to lose. It's set per link:

1. **Protection → Manage Protection**, choose the group, then **Link Policy**.
2. Change the **RPO**. Dell's default is 25 seconds.
3. Watch the lag for a day.

**It's a goal, not a promise.** RecoverPoint doesn't slow down production to reach it, unless you turn on application regulation.

## Verify

- [ ] All groups are active, and the lag is under the RPO
- [ ] No test is open
- [ ] No new errors in `get_events_log`
- [ ] You can still go back as far as agreed

## See also

- [Health Checks](health-checks.md)
- [CLI Reference](cli-reference.md)
- [Common Issues](../troubleshooting/common-issues.md)
