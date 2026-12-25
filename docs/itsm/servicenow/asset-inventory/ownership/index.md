---
tags:
  - servicenow
  - cmdb
description: "Asset ownership: technical and business owner, the ServiceNow fields for it, assign and hand over, what happens when somebody leaves, and find systems without an owner."
---
# Asset Ownership and Accountability

<div class="kb-summary">
Every system has a person who decides about it. Without one, nobody updates it and nobody dares to switch it off.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

n: "New system"
o: "Two owners"
y: "Confirm\nonce a year"
l: "Somebody\nleaves"
h: "Handover"

n -> o -> y -> o
o -> l -> h -> o
```

## Two people, two questions

| | Technical owner | Business owner |
|---|---|---|
| Decides | How it's run, when it's updated | Whether it's needed, what it may cost |
| Approves | Changes to the technology | Interruptions, end of the system |
| Asked in an incident | How do we repair it? | How bad is it? What comes first? |
| Example | Team lead of database operations | Head of sales |

- **Always a person**, with a deputy. *IT* isn't an owner.
- For alerts and tickets, use a **group**. Otherwise they go to somebody on vacation.

## Fields in ServiceNow

| Field | Content |
|---|---|
| **Owned by** (`owned_by`) | Business owner |
| **Managed by** (`managed_by`) | Technical owner |
| **Support group** (`support_group`) | Gets incidents |
| **Approval group** (`change_control`) | Approves changes, if you use it that way |
| **Assigned to** (`assigned_to`) | Person who uses the device, such as a laptop |
| **Cost center** (`cost_center`) | Who pays |

Decide once what each field means in your company, write it down, and use it everywhere. Mixed meanings are worse than empty fields.

## Assign

1. No new system without both names: make it a mandatory field in the request.
2. Ask the person. **Somebody who doesn't know they're the owner isn't one.**
3. Tell them what's expected: approve updates, answer in an incident, confirm once a year.

## Handover

Before the last day, not after it:

- [ ] List of all systems, services, certificates, contracts and accounts of the person
- [ ] New owner agreed
- [ ] One hour together: what's special, what's open, who are the contacts?
- [ ] Fields in ServiceNow changed, also the deputy
- [ ] Reminder mails for certificates and contracts go to the new person
- [ ] Rights of the old owner removed

Find everything of one person: open their user record in ServiceNow, or filter the list `cmdb_ci.list` by *Owned by* and *Managed by*.

## Find systems without an owner

```text
cmdb_ci_server.list   →   Operational status is Operational
                          AND Owned by is empty
                          OR  Owned by.Active is false      <- people who left
```

The second one is forgotten most often: the field is filled, but the person is gone.

If nobody answers:

1. Look who signs in, who's connected, who pays, who requested it.
2. Announce it: *If nobody answers by March 1, we'll switch it off.*
3. Agree with your manager, switch it off, and **wait four weeks** before anything is deleted. See [Decommission](../../lifecycle/system-decommission/index.md).

## Once a year

Each owner gets their list with three questions: *Still yours? Still needed? Are importance and support group right?* The certification function in ServiceNow can send this as tasks and count the answers.

## Sources

- [Desired State and certification](https://www.servicenow.com/docs/r/servicenow-platform/configuration-management-database-cmdb/c_DesiredState.html)

## See also

- [CMDB Data Quality and Management](../cmdb/index.md)
- [Environment Readiness Checklist](../../lifecycle/environment-readiness/index.md)
