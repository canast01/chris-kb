---
tags:
  - netapp
  - operations
description: "Open a NetApp support case: phone numbers, priorities, response times by contract, what to send, and how to get help faster."
---
# NetApp Operations — Support Cases

<div class="kb-summary">
Open a NetApp support case: phone numbers, priorities, response times, and what to have ready.

*Applies to: All NetApp products. Checked on 2026-12-28*
</div>

```d2
direction: down
q: "Can people still work?" {shape: diamond}
p1: "Storage is down.\nP1: phone NetApp"
p2: "Slow or not stable.\nP2: website or phone"
p3: "Small fault.\nP3: website"
p4: "Only a question.\nP4: website"
q -> p1: "no"
q -> p2: "badly"
q -> p3: "yes"
q -> p4: "no fault"
```

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** the names and addresses are examples. Replace them, and check the cluster name in the prompt before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's guides, but **weren't run on a real cluster**

## Phone numbers

| Where you are | Number |
|---|---|
| US and Canada | +1 888 463 8277 |
| Europe, Middle East and Africa | 00 800 44 638277 |
| Asia and Pacific | +800 800 80 800 |

Numbers can change. Check NetApp's [support page](https://mysupport.netapp.com/site/info/policies-and-offerings), and **save them outside your storage**: you need them when it's down.

## Choose the priority

| Priority | Use it when |
|---|---|
| **P1** | The system is down, can't give data, keeps crashing, or is so slow that work stops. **You must also be available day and night** |
| **P2** | It crashes now and then, or it's slow, but people can work |
| **P3** | A small fault with little effect, and you have a way around it |
| **P4** | A question, or information about a part to send back |

## How fast NetApp answers

This depends on your contract. It's the goal for the **first answer**, not for the repair:

| Priority | SupportEdge Expert | SupportEdge Advisor | SupportEdge Basic |
|---|---|---|---|
| P1 | 15 minutes | 15 minutes | 2 hours |
| P2 | 1 hour | 2 hours | 4 hours |
| P3 | Next business day | Next business day | Next business day |
| P4 | Next business day | Next business day | Next business day |

Source: NetApp's [support policies](https://mysupport.netapp.com/site/info/policies-and-offerings). Older contracts and cloud products have other times, so check your own contract **now**, not during a fault. New parts have separate delivery times.

## Open a case

1. Have the **serial number** of the node, and your NetApp Support Site account
2. For a P1, **phone**. For the others, use the [NetApp Support Site](https://mysupport.netapp.com/) or System Manager: **Support**
3. Say what doesn't work, since when, who notices it, and what changed
4. Write down the case number
5. Send the data:

```bash
system node show -fields serialnumber,model,health
version
system node autosupport invoke -node * -type all -message "Case number: problem in a few words"
system node autosupport history show
```

Official help: [NetApp, system node autosupport invoke](https://docs.netapp.com/us-en/ontap-cli/system-node-autosupport-invoke.html).

**Read [Check for secrets](../../ontap/troubleshooting/escalation.md#check-for-secrets) first.** That page also lists what to collect, and what not to touch.

NetApp may already have a case. AutoSupport can open one by itself for serious faults, so look at **My Cases** first.

## A case that doesn't move

Phone Support with the case number and ask for the **Duty Manager**. Then tell your NetApp account team. See NetApp's [steps](https://kb.netapp.com/cs/General_Support/How_to_escalate_a_NetApp_Technical_Support_Case).

If things get worse, ask for a **higher priority** on the same case. Don't open a second case.

## Keystone and cloud

- **Keystone:** see [Keystone — Vendor Support](../../keystone/vendor-support/index.md)
- **Cloud Volumes ONTAP and data services:** use the support page in [NetApp Console](https://docs.netapp.com/us-en/console-family/), which was called BlueXP

## Verify

- You have a case number, and the priority is right
- The AutoSupport message was sent
- A person in your team owns the case, with a next step and a time

## See also

- [ONTAP — Escalation](../../ontap/troubleshooting/escalation.md)
- [NetApp — Alerts](../alerts/index.md)
- [NetApp — Health Checks](../health-checks/index.md)
