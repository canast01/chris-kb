---
tags:
  - scenarios
  - vmware
  - nsx
description: "Limit traffic between VMs one app at a time: map the traffic, tag the VMs, allow and log, then block."
---
# NSX Microsegmentation Rollout

<div class="kb-summary">
Block traffic that apps don't need, one app at a time. Watch and ask first, allow and log next, and block last.

*Applies to: NSX 4.x, checked against Broadcom's NSX guides and support articles*
</div>

*Microsegmentation* means that each app can only talk to what it needs. If an attacker gets into one VM, it's harder to reach the next.

```d2
direction: down

a: "Choose one small app"
b: "Map its traffic,\nand ask the owners"
c: "Add NSX tags and groups"
d: "Add allow rules, and a last\nrule: Allow + Log"
e: "Anything unexpected\nin the log?" {shape: diamond}
f: "Ask the owner:\nneeded or not?"
g: "Security and owners\napprove"
h: "Change the last rule\nto Drop + Log"
i: "Works for a full\nbusiness cycle?" {shape: diamond}
j: "Next app"
k: "Set the last rule\nback to Allow"

a -> b
b -> c
c -> d
d -> e
e -> f: yes
f -> d
e -> g: no
g -> h
h -> i
i -> j: yes
i -> k: no
k -> e
```

!!! warning "There's no safe \"monitor mode\" switch"
    An older version of this page described a "Monitor" mode for a firewall policy. **We couldn't confirm that it exists.** What works is a last rule with the action **Allow** and logging switched on. It blocks nothing, and shows you what the other rules missed.

## Step 1: Prepare

- Choose a small app that isn't critical, with an owner who can help
- Agree who can stop the change, and how
- Check that you can still reach **NSX Manager and vCenter** if a rule is wrong. Know what is in the firewall **exclusion list**
- Check that the hosts send their firewall logs to your log server

## Step 2: Map the traffic

Use the tool that you have: Aria Operations for Networks, Security Intelligence, or firewall logs. Collect at least a few weeks.

| From | To | Port | Needed? Who says so? |
|---|---|---|---|
| Web servers | App servers | TCP 8443 | Yes, app owner |
| App servers | Database | TCP 5432 | Yes, database team |
| All app VMs | DNS, time, sign-in servers | As designed | Yes, infrastructure team |
| Unknown PC | Database | TCP 5432 | **Ask before you allow it** |

**Traffic that you saw isn't always good, and good traffic isn't always seen.** Ask about month-end jobs, backups, monitoring, patching and disaster recovery.

If a tool suggests rules, treat them as a **draft**. Check each one with the owner.

## Step 3: Add tags and groups

1. In NSX Manager, go to **Inventory → Virtual Machines**, and add tags. For example, tag `web` with scope `tier`, and tag `shop` with scope `app`.
2. Go to **Inventory → Groups**, and create groups that use those tags.
3. Open **View Members** on each group. **Every expected VM must be there, and no others.**

**vCenter tags don't work here.** NSX groups only see NSX tags ([KB 446869](https://knowledge.broadcom.com/external/article/446869)).

Before you tag a VM, check which groups and rules already use that tag. **It can change live access straight away.**

## Step 4: Add the rules

NSX checks the categories from left to right, and each list from top to bottom. The first match wins.

| Category | Use it for |
|---|---|
| **Emergency** | Isolating a VM during an attack |
| **Infrastructure** | DNS, time, sign-in, backup and monitoring |
| **Environment** | Between zones, such as production and test |
| **Application** | Inside and between apps |

For your app, create a policy in **Application**:

1. One narrow **Allow** rule for each line that was approved in step 2.
2. A **last rule**: any traffic to and from the app group, action **Allow**, **logging on**.
3. Set **Applied To** to the app's group, so other apps aren't touched. Don't use a group that has only IP addresses. Rules with such a group in **Applied To** aren't enforced ([NSX groups guide](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/administration-guide/inventory/add-a-group.html)).

Broadcom's own design guide uses the same order: start with **Allow + Log**, check, then change to **Drop + Log** ([vDefend design library](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/security-and-load-balancing/vdefend/design-library-for-vdefend/design-library-for-vdefend.pdf)).

## Step 5: Watch the last rule

Look for hits on the last rule. Search by its rule ID in your log server, or on a host ([NSX firewall log guide](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-1/administration-guide/security/distributed-firewall/firewall-packet-logs.html)):

```bash
grep "/<rule-id> " /var/log/dfwpktlogs.log | tail -50
```

Each hit is traffic that has no rule yet. Decide with the owner: add a rule, or leave it out.

**Test that logging works.** Make a connection that should hit the rule, and find it in the log. An empty log can also mean that logging is broken.

## Step 6: Block

1. Get approval from the app owner and the security team.
2. Choose a quiet time, with the app team ready to test.
3. Change the last rule from **Allow** to **Drop**. Keep logging on. **Publish.**
4. Test the app, admin access, backup and monitoring.
5. **If something breaks**, set that one rule back to **Allow**, and publish. Then look in the log for what was missing.

!!! danger "Don't do this"
    - **Don't change the default rule for the whole data center** while some apps have no rules yet. It would block them.
    - **Don't roll back by publishing an old draft** unless you've read the changes. It replaces the whole firewall configuration ([NSX drafts guide](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/firewall-drafts.html)).
    - **Don't add allow rules just to make the log quiet.** Ask first.

## Step 7: Next app

Wait for a full business cycle, such as a month-end. Then take the next app. Only when **all** apps have rules, think about changing the default rule to drop. Broadcom recommends that as the final state ([vDefend Firewall 9.1 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/security-and-load-balancing/vdefend/vdefend-firewall/vmware-vdefend-firewall-9-1.pdf)).

## Verify

- [ ] Every group has the right members
- [ ] The app works, including jobs, backup and failover
- [ ] A connection that should be blocked **is** blocked, by the right rule
- [ ] The rules have an owner and a review date

## See also

- [DFW blocking application traffic](nsx-dfw-blocking-application-traffic.md)
- [NSX Procedures](../../products/nsx/operations/procedures.md)
- [NSX Hardening](../../products/nsx/security/hardening.md)
- [Scenarios](index.md)
