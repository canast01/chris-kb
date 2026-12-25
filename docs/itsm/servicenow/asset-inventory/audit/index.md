---
tags:
  - servicenow
  - asset-management
description: "Asset audit: scope and sample, compare the CMDB with other sources, walk through the data center, solve differences by cause, and measure the result."
---
# Asset Audit Process

<div class="kb-summary">
Compare the list with reality. What matters is not the number of differences but why they occur.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

s: "Choose\na scope"
c: "Compare\ntwo lists"
l: "Go there\nand look"
d: "Solve each\ndifference"
w: "Change the\nprocess"

s -> c -> l -> d -> w
```

## How often?

| What | Rhythm | How |
|---|---|---|
| Servers, cloud | Monthly, automatically | Compare lists: [System Inventory](../system-inventory/index.md) |
| Sample | Every three months | 50 random entries, checked closely |
| Data center | Yearly | Go through with a scanner |
| Laptops and phones | Yearly | Users confirm, management tool shows the last contact |
| Stockroom | Every three months | Count |

## Compare in both directions

| Difference | Usual cause | Do |
|---|---|---|
| **In the list, not in reality** | Switched off without telling anybody, sold | Ask the owner, set to *Retired*. Can't be found: *Missing*, and tell security |
| **In reality, not in the list** | Set up quickly, test, shadow IT | Find the owner, record it, secure it |
| **Different value** | Moved, rebuilt, entered by hand | Correct it **at the source** |
| **Twice** | Import without identification | [Clean up](../cleanup/index.md) |

Things in the second line are the most dangerous: nobody updates them.

## Scan the network

Only in your own networks, and **with permission from the security and network teams**. Some old devices and industrial systems crash from scans.

```bash
sudo nmap -sn 10.20.30.0/24 -oG - | awk '/Status: Up/ {print $2}' > found.txt
```

It only finds devices that answer. ARP tables of the router and the DHCP server's list show more.

## In the data center

- [ ] List by room and rack printed or on the tablet
- [ ] For each device: tag, serial number, height unit, state of the lamps
- [ ] Devices without a tag: photo, position
- [ ] Switched-on devices that aren't on the list
- [ ] Empty places that should be occupied
- [ ] Red lamps: open an incident at once

Two people: one reads aloud, one checks it off.

## Record the result

```text
Asset audit, data center North, January 2027               Checked: 412 of 412
Right:             391   (94.9 %)
Different:          21   of these solved: 18, open: 3 (tasks TASK…)
  Not there:         6   4 disposed without a ticket, 2 missing (reported to security)
  Not recorded:      5   3 test devices of the network team
  Wrong place:      10   all after the move in October
Cause:             The moving checklist has no step for ServiceNow
Change:            Step added, responsible: <name>, until February 15
```

**The last two lines are the reason for the audit.** Without them, you'll find the same thing next year.

## In ServiceNow

- *Hardware Asset Management*: **Hardware Asset Workspace** → **Inventory view** → tab **Asset audit**, with a scanner in the mobile app.
- *Certification audits* (role `certification_admin`): compare fields with rules and create tasks for differences.

## Sources

- [Audit your inventory](https://www.servicenow.com/docs/r/it-asset-management/hardware-asset-management/audit-your-inventory.html)
- [Certification audits](https://www.servicenow.com/docs/r/servicenow-platform/configuration-management-database-cmdb/c_CertificationAudits.html)

## See also

- [Inventory — Asset Tracking](../asset-tracking/index.md)
- [CMDB Data Quality and Management](../cmdb/index.md)
