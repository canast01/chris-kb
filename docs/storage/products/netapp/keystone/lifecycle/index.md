---
tags:
  - netapp
description: "How to plan Keystone renewals, capacity changes, hardware changes, updates and migrations."
---
# NetApp Keystone Lifecycle

<div class="kb-summary">
How to plan Keystone renewals, capacity changes, hardware changes, updates and migrations.

*Applies to: Keystone STaaS*
</div>

```d2
direction: down

review_the_agreement: "Review the agreement" {shape: rectangle}
plan_the_change: "Plan the change" {shape: rectangle}
test_the_new_storage: "Test the new storage" {shape: rectangle}
move_data_safely: "Move data safely" {shape: rectangle}
close_the_subscription: "Close the subscription" {shape: rectangle}

review_the_agreement -> plan_the_change
plan_the_change -> test_the_new_storage
test_the_new_storage -> move_data_safely
move_data_safely -> close_the_subscription
```

## Before you begin

- **Agreement:** your Keystone agreement and who runs the service decide what applies to you
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check with your KSM (Keystone Success Manager) or partner
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real Keystone system**

---

## Subscription Terms and Renewal

Terms, prices and deadlines are in your agreement. Talk to your KSM or partner early,
because orders, deliveries and migrations can take time.

- [ ] Check the end date and whether **auto-renewal** is on
- [ ] Check usage, burst charges and growth
- [ ] Agree on service levels, capacity, rates and any hardware work
- [ ] Set up alerts in NetApp Console. Its automatic expiry alerts start 180, 90, 60, 30
      and 7 days before the end date

Sources: [new features](https://docs.netapp.com/us-en/keystone-staas/whats-new.html),
[alert monitors](https://docs.netapp.com/us-en/keystone-staas/integrations/monitoring-alert-monitors.html)

## Capacity changes

### Increase capacity or change the service level

You can ask for more capacity during the term, **except in the last 90 days** unless
you're renewing. You can move to a higher service level, but not a lower one.

### Reduce capacity

Some subscriptions can be reduced **before renewal**. All of these must be true:

- The subscription is **on-premises** and **Annual in Advance**, with a term of at least
  24 months. Cloud services can't be reduced
- NetApp gets your written request **at least 60 days** before the next annual period
- The reduction is no more than **25%** of your committed capacity at that time
- You haven't used all your reductions. Terms of 2–3 years allow one, and terms of 4–5
  years allow two
- You still meet the service level's minimum capacity
- Your on-premises annual payments stay at or above **USD 200K**

Approved reductions start with the next annual period.

### Move spending to the cloud

**Hybrid cloud services** can move on-premises spending to the cloud, **but not back**.
Ask your KSM. These are the main limits:

- You can move up to 25% of the annual contract value
- The on-premises minimum payment must stay at or above **USD 16,667 a month** for each
  subscription
- You must wait at least 90 days after the last move takes effect
- You can't do this in the last 90 days of the term unless you're renewing
- NetApp needs your request at least five business days before the next billing cycle

This moves **spending, not the same amount of capacity**. Source for this section:
[capacity rules](https://docs.netapp.com/us-en/keystone-staas/concepts/capacity-requirements.html)

## Billing

See [Usage Reporting](../usage-reporting/).

## Hardware changes

NetApp decides when to refresh hardware. The guides used here don't give a schedule or
promise no downtime. Agree on the timing, data protection, rollback plan and any cost
before work starts. Source: [Keystone infrastructure](https://docs.netapp.com/us-en/keystone-staas/concepts/infra.html)

## Collector updates

See [Install & Upgrade](../operations/install-upgrade/). On the vSphere Collector, don't
update the operating system by hand with the old `yum` or `apt-get` steps.

## Subscription Exit and Migration

Agree on the end date, who moves the data, how it will be erased and when the hardware
will be collected. Leave time for a full test.

!!! danger "Don't use the old migration commands"
    They paused replication, started an update and broke the relationship. They didn't
    stop applications from writing data or **check that the update had worked**. **Newer
    data could be missing from the new storage.**

### Move data with SnapMirror

Use the [planned failover steps](../../snapmirror/operations/procedures/) for one
relationship at a time. Don't continue until each step is confirmed:

1. Make sure you have a **separate backup that you've restored and checked**.
2. Finish the first copy, then test the new storage with a clone.
3. Stop the applications, and confirm that **nothing can write to the source**.
4. Run the final update **before** you pause replication. Wait for it to finish, and
   confirm that it worked and includes the last changes.
5. Follow the planned failover steps, then check the data **before** users connect.
6. Keep the source unchanged until the data owner approves the move and the rollback
   period ends.

Switching back after new data has been written is a separate process. **Don't run a
resync to undo the move**, because it can delete newer data.

### Move data another way

Choose a method that the old and new storage both support. Test that it keeps permissions,
ACLs, links and file details. Stop all writes before the final copy, then compare both
sides. A copy tool finishing without errors **doesn't prove that the data is correct**.

### Before the hardware is removed

- [ ] Data owners have checked the new storage and approved the move **in writing**
- [ ] Backups of the new storage have been restored and checked
- [ ] No NFS, SMB, iSCSI, FC, NVMe or S3 clients use the old storage
- [ ] No clones, replicas, backups, legal holds or retention rules still need it
- [ ] DNS, mounts, shares, LUN mappings and monitoring use the new storage
- [ ] You can still access the encryption keys needed for old backups
- [ ] The rollback period has ended
- [ ] You've agreed on how data will be erased and what proof you'll get
- [ ] NetApp has the final usage data and agrees that the Collector can be shut down
- [ ] You've saved invoices and reports, and updated your asset records

**Don't shut down the Collector just because the data has moved.** The old service command
used a name that isn't in NetApp's guides.

---

## See also

- [Keystone — Usage Reporting](../usage-reporting/)
- [SnapMirror — Procedures](../../snapmirror/operations/procedures/)
