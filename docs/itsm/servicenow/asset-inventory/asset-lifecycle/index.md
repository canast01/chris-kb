---
tags:
  - servicenow
  - asset-management
description: "Asset lifecycle in ServiceNow: stages and states, receive a device, replacement planning by age and vendor dates, and a budget for the next three years."
---
# Asset Lifecycle Management

<div class="kb-summary">
From the request to the replacement: who does what, which state it has in ServiceNow, and how to plan the money for it.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

r: "Requested"
o: "On order"
s: "In stock"
u: "In use"
m: "In maintenance"
x: "Retired"

r -> o -> s -> u
u -> m -> u
u -> s: "returned"
u -> x
s -> x
```

## Who does what

| Stage | State in ServiceNow | Responsible | Done when |
|---|---|---|---|
| Request | Request, no asset yet | Department | Approved, with cost center |
| Order | *On order* | Purchasing | Order number is in the asset |
| Receive | *In stock*, *Available* | Stockroom | Serial number scanned, tag attached |
| Hand out | *In use* | Service desk, operations | Assigned to a person or place |
| Repair | *In maintenance*, or *In stock*, *Pending repair* | Service desk | Back, or replaced |
| Take back | *In stock* | Service desk | Data erased, state checked |
| End | *Retired*, with the reason | Asset manager | Proof is attached |

All states: [Asset Tracking](../asset-tracking/index.md). The technical side with vendor dates and erasing disks: [Hardware Lifecycle](../hardware-lifecycle/index.md).

## Receive a device

The best moment for correct data is when the box is opened:

1. Compare delivery note, order and content.
2. Scan the serial number. Don't type it: O and 0 look the same.
3. Attach the tag and enter it.
4. Model, purchase date, price, cost center, warranty until.
5. Stockroom and shelf.

Without this step, everything later is guesswork.

## What needs replacing next?

For each device, the **earliest** of these dates counts:

- End of support by the vendor
- End of the contract that can no longer be extended
- Planned age, for example five years for servers
- Room or performance runs out

And because of the time for purchase and moving, start 6 to 18 months earlier.

## Budget for three years

1. List of assets *In use* with model, purchase date and end of support.
2. Calculate the year of replacement as above.
3. Price per kind **today**, plus a reserve. Ask the vendor, prices for memory and storage change quickly.
4. Add: licenses, support, installation, power, network ports, disposal.
5. Check for alternatives: do we still need it? Virtual, cloud, used parts?

An example with invented numbers:

| Kind | 2027 | 2028 | 2029 |
|---|---|---|---|
| Servers | 4 × 14,000 = 56,000 | 0 | 6 × 15,000 = 90,000 |
| Switches | 2 × 9,000 = 18,000 | 2 × 9,500 = 19,000 | 0 |
| Laptops | 60 × 1,200 = 72,000 | 60 × 1,250 = 75,000 | 60 × 1,300 = 78,000 |
| **Sum** | **146,000** | **94,000** | **168,000** |

If one year stands out, bring part of it forward. Finance likes even numbers. For everything that's postponed, write down the risk and **who accepts it**.

## Small things with a large effect

- Take devices back on the last working day, with a task in the exit process.
- Look at the stock before you order.
- Devices older than their support never go to the internet.
- One model for each purpose: fewer spare parts and images.

## Sources

- [States and substates](https://www.servicenow.com/docs/r/it-asset-management/asset-management/t_SettingAssetStatesAndSubstates.html)
- [Dates of a model](https://www.servicenow.com/docs/r/it-asset-management/hardware-asset-management/model-lifecycle-fields.html)
- [Refresh and disposal](https://www.servicenow.com/docs/r/it-asset-management/hardware-asset-management/asset-lifecycle-disposal-ham.html)

## See also

- [Inventory — Support Contracts](../support-contracts/index.md)
- [Inventory — Hardware Lifecycle](../hardware-lifecycle/index.md)
