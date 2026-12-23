---
tags:
  - azure
  - cost
description: "Azure Advisor for costs: read recommendations with commands, make a VM smaller safely, other common savings, settings that make the advice better, and postpone."
---
# Advisor Recommendations

<div class="kb-summary">
Azure Advisor looks for waste by itself. It sees only numbers, not your reasons, so check each recommendation before you act.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

a: "Advisor"
c: "Check: is it\nreally idle?"
o: "Ask the owner"
d: "Do it"
p: "Postpone\nwith a reason"

a -> c -> o
o -> d: "yes"
o -> p: "no"
```

## The list

```bash
az advisor recommendation list --category Cost \
  --query "sort_by([].{what:shortDescription.solution, on:impactedValue, group:resourceGroup, perYear:extendedProperties.annualSavingsAmount, currency:extendedProperties.savingsCurrency}, &to_string(perYear))" --output table
```

For all subscriptions, sorted by the amount, in **Resource Graph Explorer**:

```kusto
advisorresources
| where type == "microsoft.advisor/recommendations" and properties.category == "Cost"
| extend perYear = todouble(properties.extendedProperties.annualSavingsAmount)
| summarize Total = sum(perYear), Number = count() by What = tostring(properties.shortDescription.solution)
| order by Total desc
```

Start with the largest amount, not with the longest list.

## "Right-size or shut down underutilized VMs"

Advisor looks at the last 7 days. That's too short for a server that works at the end of the month. **Configuration** → **VM/Virtual Machine Scale Sets right sizing** → set 30, 60 or 90 days. It takes up to 48 hours until the advice changes.

Before you make one smaller:

1. **Memory:** look at `Available Memory Percentage` over 30 days.
2. **Maximum**, not average, for the CPU. See [Metrics](../../monitoring/metrics/index.md#average-maximum-or-total).
3. Can the smaller size carry the disks and network speed? Smaller sizes have fewer IOPS and allow fewer disks.
4. Does a licence or manufacturer demand a minimum size?
5. Is there a reservation for the old size?

Then in a maintenance window, because the VM restarts:

```bash
az vm list-vm-resize-options --resource-group <rg> --name <vm> --query "[].name" --output tsv
az vm resize --resource-group <rg> --name <vm> --size Standard_D2s_v5
```

Watch it for a week. The way back is the same command with the old size.

## Other common advice

| Advice | Check first |
|---|---|
| Buy reservations or a savings plan | Do this **last**, after switching off and making smaller |
| Delete unattached disks | Ask the owner, take a snapshot |
| Use Standard storage for snapshots | Almost always right |
| Delete idle gateways and addresses | Is it a line for emergencies? |
| Shut down the old App Service plan | Are there really no apps in it? |

## What Advisor doesn't see

- Test servers that could be off at night
- Windows and SQL licenses you already own:

```bash
az vm list --query "[?storageProfile.osDisk.osType=='Windows' && licenseType!='Windows_Server'].{vm:name, group:resourceGroup, size:hardwareProfile.vmSize}" --output table
```

You may turn on *Hybrid Benefit* only if you have licenses with Software Assurance or a subscription. At least 8 cores are needed for each VM.

- Old backups, and logs that nobody reads

## Not now

**Postpone** or **Dismiss**, with a note in the ticket. If advice is always wrong for a resource group, exclude it under **Configuration**. A list with 200 old entries is read by nobody.

## Sources

- [Cost advice](https://learn.microsoft.com/azure/advisor/advisor-cost-recommendations)
- [Hybrid Benefit for Windows](https://learn.microsoft.com/azure/virtual-machines/windows/hybrid-use-benefit-licensing)
- [Change the size](https://learn.microsoft.com/azure/virtual-machines/sizes/resize-vm)

## See also

- [Reservations](../reservations/index.md)
- [Azure VM Sizes and Compute](../../compute/index.md)
