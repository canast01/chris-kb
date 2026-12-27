---
tags:
  - servicenow
  - operations
description: "ServiceNow procedures: create, escalate and resolve incidents, change states and approvals, requests, problems, business rules, LDAP import, export and history."
---
# ServiceNow — Operations Procedures

<div class="kb-summary">
The most common tasks, step by step in the web interface. Where it helps, with the matching API call.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

i: "Incident:\nit's broken"
p: "Problem:\nwhy?"
c: "Change:\nfix it for good"
k: "Known error,\nworkaround"

i -> p: "happens again,\nor cause unknown"
p -> k: "until it's fixed"
p -> c: "needs a change"
i -> c: "needs a change\nstraight away"
```

## Before you begin

- The examples use an account with only the roles it needs. To work on incidents, that's usually `itil`.
- **Names and numbers can be different on your instance.** Administrators can change states, categories and close codes. Look at an existing record first.
- For the API, prepare the function `sn` in Bash:

```bash
export SN_INSTANCE="https://<instance>.service-now.com"
read -rp 'User: ' SN_USER; read -rsp 'Password: ' SN_PW; echo     # not saved in the history

# sn PATH [curl options]: the password goes to curl through a pipe, not the command line
sn() {
  local path="$1" pw="${SN_PW//\\/\\\\}"; shift; pw="${pw//\"/\\\"}"
  curl -sS --fail-with-body --max-time 60 -K <(printf 'user = "%s:%s"\n' "$SN_USER" "$pw") \
    -H 'Accept: application/json' -H 'Content-Type: application/json' "$@" "$SN_INSTANCE$path"
}
```

In the examples, `<sys_id>` is the 32-character ID of the record. For users and groups too, give the `sys_id`, not the name. Try API calls that change something on a test instance first.

## Create an incident

1. *Incident > Create New*
2. Fill in **Caller**, **Category**, **Service** or **Configuration item**.
3. Set **Impact** and **Urgency**. ServiceNow works out the priority from them. How to choose: [Impact](../../incident-management/impact/index.md).
4. Short description: what doesn't work, where, since when. Not "Help!".
5. Set the assignment group, and **Submit**.

```bash
sn /api/now/table/incident -X POST -d '{
  "short_description": "Order portal: login fails for all users since 09:10 UTC",
  "impact": "1", "urgency": "1",
  "caller_id": "<sys_id of the user>",
  "assignment_group": "<sys_id of the group>"
}' | jq '.result | {number, sys_id, priority, assignment_group}'
```

Read the answer. An unknown field name is easy to miss, so check that the values really were saved.

## Find open incidents without an owner

```bash
sn /api/now/table/incident -G \
  --data-urlencode 'sysparm_query=active=true^priorityIN1,2^assigned_toISEMPTY^ORDERBYsys_created_on' \
  --data-urlencode 'sysparm_fields=number,priority,short_description,sys_created_on' \
  --data-urlencode 'sysparm_limit=100' | jq -r '.result[] | [.number, .priority, .short_description] | @tsv'
```

## Escalate an incident

1. **Call** the next team. A ticket alone may not be seen.
2. Write in the work notes: what's affected, what has been tried, what you need, who you spoke to.
3. Change the assignment group when the other team has accepted.
4. Has the impact grown? Correct impact and urgency, not the priority itself.

```bash
sn /api/now/table/incident/<sys_id> -X PATCH -d '{
  "assignment_group": "<sys_id of the group>",
  "work_notes": "Accepted by the network team at 14:20 UTC. BGP session to the provider is down. Tried so far: ..."
}' | jq '.result | {number, assignment_group, assigned_to}'
```

When and to whom: [Escalation](../../incident-management/escalation/index.md).

## Work notes or comments?

| Field | Who sees it |
|---|---|
| **Work notes** (`work_notes`) | Only people who work on it |
| **Additional comments** (`comments`) | **The caller too**, often by email |

Good notes have a time, a finding and the next step. No passwords, tokens or customer data in either of them.

## Resolve an incident

1. Check with the caller that it works again.
2. Fill in **Resolution code** and **Resolution notes**: cause, solution, how it was checked.
3. **Resolve**.

A resolved incident is closed automatically, by default after seven business days. If the caller says it's not fixed, it goes back to *In Progress*. Closing by hand needs the role `itil_admin` or `admin`.

| Incident state | Usual value |
|---|---|
| New | 1 |
| In Progress | 2 |
| On Hold | 3 |
| Resolved | 6 |
| Closed | 7 |
| Canceled | 8 |

## Create a change

1. *Change > Create New*, and choose the kind: normal, standard or emergency.
2. Fill in: what and why, configuration items, plan, **backout plan**, test plan, risk, start and end.
3. Check for conflicts with other changes.
4. **Request Approval**.

What belongs in it: [Change Request](../../change-management/change-request/index.md). For something urgent: [Emergency Change](../../change-management/emergency-change/index.md).

```bash
sn /api/sn_chg_rest/change/normal -X POST -d '{
  "short_description": "db01: update PostgreSQL to the current minor version",
  "assignment_group": "<sys_id of the group>",
  "start_date": "2027-01-16 21:00:00", "end_date": "2027-01-16 23:00:00"
}' | jq '.result | {number, sys_id, state, start_date}'
```

Check the times in the web interface afterward. The API and the form can use different time zones.

## Change states

!!! danger "The old version of this page had wrong numbers"
    It said that `-1` means *Authorize*. **`-1` means *Implement*.** Don't use saved copies, and check scripts that were built from it.

| State | Value | Meaning |
|---|---|---|
| New | -5 | Being written |
| Assess | -4 | Technical check |
| Authorize | -3 | Waiting for approval by the CAB |
| Scheduled | -2 | Approved, waiting for the start |
| Implement | -1 | Work is in progress |
| Review | 0 | Done, being checked. Can't be canceled anymore |
| Closed | 3 | Finished |
| Canceled | 4 | Not carried out |

Normal changes go through all states up to *Closed*. Standard changes skip *Assess* and *Authorize*. Emergency changes skip *Assess*, but **still need the approval**.

**Don't write a state directly into the table to get around an approval.** Ask which states are possible now, and what's missing:

```bash
sn /api/sn_chg_rest/change/<sys_id>/nextstates | jq '.result'
```

Which changes are waiting for the CAB?

```bash
sn /api/now/table/change_request -G \
  --data-urlencode 'sysparm_query=active=true^type=normal^state=-3^ORDERBYstart_date' \
  --data-urlencode 'sysparm_fields=number,short_description,risk,start_date' \
  --data-urlencode 'sysparm_limit=100' | jq -r '.result[] | [.number, .risk, .start_date, .short_description] | @csv'
```

## Approve or reject

1. *Self-Service > My Approvals*
2. Open the change itself, not only the approval. Read plan, backout plan and risk.
3. **Approve** or **Reject**. A rejection needs a reason.

With the API you approve **as the user who is signed in**:

```bash
sn /api/sn_chg_rest/change/<sys_id>/approvals -X PATCH \
  -d '{"state": "rejected", "comments": "The backout plan is missing"}'
```

Never approve for someone else, and never your own change. An administrator who sets approvals in the table makes the record worthless as evidence.

## Requests from the catalog

One order consists of three levels:

| Level | Table | Number |
|---|---|---|
| Request, the whole order | `sc_request` | REQ… |
| Item, what was ordered | `sc_req_item` | RITM… |
| Task, what someone has to do | `sc_task` | SCTASK… |

Work on the **task**. When all tasks are done, the flow normally closes item and request.

```bash
# Items that are overdue
sn /api/now/table/sc_req_item -G \
  --data-urlencode 'sysparm_query=active=true^due_date<javascript:gs.nowDateTime()^ORDERBYdue_date' \
  --data-urlencode 'sysparm_fields=number,short_description,due_date,assigned_to' \
  --data-urlencode 'sysparm_display_value=true' --data-urlencode 'sysparm_limit=100' | jq '.result'

# Order an item. This starts real work: test instance first
sn /api/sn_sc/servicecatalog/items/<sys_id>/order_now -X POST \
  -d '{"sysparm_quantity": "1", "variables": {"environment": "dev"}}' | jq '.result'
```

## Create a problem

For incidents that keep coming back, or a serious one with an unknown cause.

1. From the incident: menu of the form > *Create Problem*. So the two are connected.
2. Connect the other incidents.
3. Write down the workaround, and make it available to the service desk.
4. Find the cause. Template: [RCA](../../templates/rca-template/index.md).
5. Fix it with a change. Close the problem only when the fix has proved itself.

## Business rules and flows

1. On the **development** instance, select your own update set.
2. Is there a standard function? If not, use Flow Designer first. A business rule is for small checks when saving.
3. Business rule: *System Definition > Business Rules*. Set the table and a **condition**, so that it doesn't run for each record.
4. Don't change rules that came with the system. They are skipped in upgrades from then on.
5. Test with an ordinary user, not only as an administrator.
6. Move it with the update set: *Preview*, solve problems, *Commit*.

## Import users from Active Directory

Through a MID Server, with LDAPS, and an account that can **only read**. Never open the domain controller to the internet.

1. *System LDAP > Create New Server*, and select the MID Server.
2. Test the connection. Limit it to the organizational units you need.
3. Look at the mapping. Which attribute identifies a person permanently? Not the name, it can change.
4. Import a **few test users** and check them.
5. Then schedule the import.
6. What happens to people who leave? Test exactly this case.

People sign in with single sign-on: [Authentication](../../security/authentication/index.md).

## Export a list

1. Open the list, filter it, and select only the columns you need.
2. Right-click a column heading > *Export*, and choose the format.
3. Check the number of rows against the list. Large exports can be cut off by limits.

An export contains personal data. Save it where only the right people have access, and delete it afterward. For regular reports: [Scripts](../scripts/index.md#export-resolved-incidents).

## Who changed what?

In the record: menu of the form > *History > List*. With the API, if the table is audited:

```bash
sn /api/now/table/sys_audit -G \
  --data-urlencode 'sysparm_query=documentkey=<sys_id>^ORDERBYsys_created_on' \
  --data-urlencode 'sysparm_fields=sys_created_on,user,fieldname,oldvalue,newvalue' \
  --data-urlencode 'sysparm_limit=200' | jq -r '.result[] | [.sys_created_on, .user, .fieldname, .oldvalue, .newvalue] | @tsv'
```

An empty result doesn't prove that nothing was changed. Perhaps the table isn't audited, or the account isn't allowed to read it.

## When you're done

```bash
unset SN_PW
```

- [ ] The record shows the values you wanted, checked in the web interface
- [ ] No unwanted notifications were sent

## Sources

- [Incident life cycle](https://www.servicenow.com/docs/r/it-service-management/incident-management/c_IncidentManagementStateModel.html)
- [Resolve and close an incident](https://www.servicenow.com/docs/r/it-service-management/incident-management/resolve-and-close-an-incident.html)
- [Change states and values](https://www.servicenow.com/docs/r/it-service-management/change-management/c_ChangeStateModel.html)
- [Order of states for each kind of change](https://www.servicenow.com/docs/r/it-service-management/change-management/normal-standard-emergency-states.html)
- [Change Management API](https://www.servicenow.com/docs/r/api-reference/rest-apis/change-management-api.html)
- [Service Catalog API](https://www.servicenow.com/docs/r/api-reference/rest-apis/c_ServiceCatalogAPI.html)

## See also

- [ServiceNow — CLI Reference](../cli-reference/index.md)
- [ServiceNow — Common Issues](../../troubleshooting/common-issues/index.md)
