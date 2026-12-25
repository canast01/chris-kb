---
tags:
  - servicenow
  - asset-management
description: "Support contracts in ServiceNow: what to record, contract states, find contracts that end soon, a renewal calendar, and what to check before you sign."
---
# Inventory — Support Contracts

<div class="kb-summary">
Which contract covers which device, until when, and who renews it. So that nobody finds out at night that support ended last month.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

d: "Draft"
a: "Active"
r: "Renewed"
e: "Expired"

d -> a: "approved and\nstart date reached"
a -> r: "in time"
r -> a
a -> e: "end date\nreached"
```

## What to record

**Contract** → **Contracts** → **All** (table `ast_contract`).

| Field | Why |
|---|---|
| Vendor, contract number | Support asks for it first |
| Start and end | ServiceNow sets the state from them each night |
| Devices (*Assets Covered*) with serial number | A contract without devices helps nobody |
| Level: hours, response time, parts on site | *Next business day* doesn't help on a Saturday |
| How to open a case: phone, portal, who is allowed | Test it **before** you need it |
| Contract manager, a person with a deputy | Gets the reminders |
| Notice period | Some contracts renew by themselves |

ServiceNow keeps earlier versions when dates or terms change: related list **Contract History**.

## Find contracts that end soon

In the list: filter **End date** → *before* → 120 days from now. Or by script:

```bash
END=$(python3 -c "import datetime; print(datetime.date.today()+datetime.timedelta(days=120))")
curl -sS --fail --netrc-file ~/.servicenow-netrc -G "https://<instance>.service-now.com/api/now/table/ast_contract" \
  -H "Accept: application/json" \
  --data-urlencode "sysparm_query=ends>=$(date +%F)^ends<=$END^ORDERBYends" \
  --data-urlencode "sysparm_fields=number,short_description,vendor,ends" \
  --data-urlencode "sysparm_display_value=true" | python3 -m json.tool
```

The user name and password are in a file that only you can read (`chmod 600`), not in the command. The account needs only read access.

## Calendar for a renewal

| Before the end | What |
|---|---|
| 120 days | Is the device still needed? For how long does the vendor support it? |
| 90 days | Get a quote. For large sums, two |
| 60 days | Approval and order |
| 30 days | Ordered. Confirmation is there |
| Day 0 | New end date in ServiceNow, and the vendor's portal shows it for **each serial number** |

After a gap, many vendors charge for the time in between or for a new inspection. Ask before you let one run out on purpose.

## Check before you sign

- Do the serial numbers match your list? Remove devices that are gone, and add new ones.
- Do all end on the same date? That makes the next renewal easier.
- Is the end of support of the device **before** the end of the contract?
- Are software updates included, or only parts?
- May you keep broken disks, if there's sensitive data on them?

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Contract stays *Draft* | Not approved, or the start date is in the future | **Approvers** |
| Fields can't be edited | It's no longer a draft | **Adjust** or **Renew** |
| Vendor doesn't know the serial number | Bought second-hand or registered to another company | Have it transferred, with the proof of purchase |

## Sources

- [Life of a contract](https://www.servicenow.com/docs/r/it-asset-management/contract-management/c_ContractLifeCycle.html)
- [Renew](https://www.servicenow.com/docs/r/it-asset-management/contract-management/t_RenewAContract.html)
- [Monitor](https://www.servicenow.com/docs/r/it-asset-management/contract-management/t_MonitoringContracts.html)

## See also

- [Inventory — Hardware Lifecycle](../hardware-lifecycle/index.md)
- [Inventory — License Management](../license-management/index.md)
