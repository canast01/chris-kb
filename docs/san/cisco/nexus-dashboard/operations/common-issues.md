---
tags:
  - san
  - operations
description: "Everyday Nexus Dashboard problems with SAN fabrics: discovery, zoning that is not active, missing SAN Insights data and uploads."
---
# Cisco Nexus Dashboard — Everyday Problems

<div class="kb-summary">
Small problems in daily work, and how to solve them.

*Applies to: Cisco Nexus Dashboard 4.3.1*
</div>

```d2
direction: down
q1: "Have hosts lost storage?" {shape: diamond}
mds: "Check the switches first"
q2: "Is the cluster healthy?" {shape: diamond}
cl: "Repair the cluster"
here: "Use the table below"
q1 -> mds: "Yes"
q1 -> q2: "No"
q2 -> cl: "No"
q2 -> here: "Yes"
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for 4.3.1, read in December 2026. **Nothing was run on a real cluster.** Try everything on a test system first.

## Before you begin

- **Access:** an Observer can do the checks
- **Changes:** nothing here changes a setting, unless a step says so
- **Names:** replace anything in `<angle_brackets>`, and `nd.example.com`, with your own values
- **Menus:** they are for 4.3.1. Version 3.x has different ones

If hosts have lost storage, go to [Cisco MDS — Common Issues](../../mds/troubleshooting/common-issues.md). If `acs health` shows problems, go to [Common Issues](../troubleshooting/common-issues.md).

## What Went Wrong?

| Problem | Likely cause | What to do |
|---|---|---|
| New fabric isn't found | Wrong SNMPv3 or SSH login, or a firewall | Use the address of `mgmt0`. Log in to the switch with the same account |
| Some switches are missing | They have a different login | Use the same account on every switch of the fabric |
| New zone has no effect | The zoneset wasn't **activated**, or the change wasn't **committed** | See [Zoning](procedures.md#add-a-zone) |
| Zone is in the list, but the host sees no storage | The list also shows zones that aren't active | Look at **Analyze > Active Zones** |
| Fabric has a lock icon | Someone else has an open change | Ask them first. **Don't clear the lock**, or their work is lost |
| No SAN Insights data | No licence, wrong time on the switch, or port 33000 is closed | In the setup, a wrong switch time is shown in red |
| Upload stops | The session ended | Raise the session timeout to 1800 seconds for the upload, then set it back |
| Old switch images are gone after an upgrade from 3.2.2m | They aren't copied | Upload them again |
| New VSAN can't be managed | It's suspended | Nexus Dashboard doesn't manage suspended VSANs |

"Likely cause" is our advice where Cisco doesn't name one.

## Verify

- The problem is gone in the web interface **and** on the switch
- The change is in your change record

## See also

- [Procedures](procedures.md)
- [Common Issues](../troubleshooting/common-issues.md)
- [Known Issues](../troubleshooting/known-issues.md)
