---
tags:
  - servicenow
  - asset-management
description: "Asset tracking in ServiceNow: asset or CI, states and substates, collect serial numbers from Linux, Windows, vSphere, AWS and Azure, and an inventory check."
---
# Inventory — Asset Tracking

<div class="kb-summary">
Know at any time what you own, where it is, who uses it and in which state it is.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

o: "On order"
s: "In stock"
u: "In use"
m: "In maintenance"
r: "Retired"
x: "Missing"

o -> s -> u
u -> m -> u
u -> s: "returned"
u -> r
u -> x
```

## Asset or configuration item?

| | Asset | Configuration item (CI) |
|---|---|---|
| Question | What does it cost, who owns it, where is it? | What does it do, what depends on it? |
| Table | `alm_asset` | `cmdb_ci` |
| Lives | From order to disposal | While it's running |
| Example | Laptop in the cupboard | Virtual server |

A physical server is both, and ServiceNow connects them. A cable is only an asset, a cluster only a CI.

## States

| State | Meaning | Important substates |
|---|---|---|
| On order | Ordered, not there yet | |
| In stock | In a stockroom | Available, Reserved, Defective, Pending disposal, Legal hold |
| In transit | On its way | |
| In use | Somebody has it or it's running | |
| In maintenance | Being repaired | |
| Retired | No longer yours or no longer used | Disposed, Sold, Donated, Lease return |
| Missing | Can't be found | Lost, Stolen |

- Don't change the list of states. Reports and processes depend on it. You can adapt substates.
- **Only delete an entry if it was created by mistake.** Otherwise set it to *Retired*.
- *Stolen*: tell the security team at once, so that the device can be locked.

## Collect data

**Linux**

```bash
sudo dmidecode -s system-manufacturer
sudo dmidecode -s system-product-name
sudo dmidecode -s system-serial-number
lsblk -d -o NAME,MODEL,SERIAL,SIZE
```

**Windows**

```powershell
Get-CimInstance Win32_ComputerSystem | Select-Object Manufacturer, Model, Name
(Get-CimInstance Win32_BIOS).SerialNumber
```

**vSphere hosts**

```powershell
Get-VMHost | Select-Object Name, Manufacturer, Model, Version, @{N='Serial'; E={$_.ExtensionData.Hardware.SystemInfo.SerialNumber}}
```

**AWS and Azure:** nobody needs to count. Tags are what's missing:

```bash
aws ec2 describe-instances --query "Reservations[].Instances[?!not_null(Tags[?Key=='owner'].Value | [0])][].[InstanceId, InstanceType]" --output table
az graph query --output table --query "data[]" -q "resources | where isempty(tags['owner']) | project name, type, resourceGroup"
```

In Azure, resources **don't** inherit the tags of their resource group. More: [Tagging Standards](../../../../cloud/azure/governance/tagging-standards/index.md).

## Check the inventory

Once a year for everything, every three months for a sample:

1. Go with a scanner or phone through **one** room or stockroom.
2. Compare: in the list but not there? There but not in the list?
3. Look for each difference **on the same day**. After a month nobody remembers.
4. Under 2 % wrong is good. With more, look for the cause: usually return and relocation.

With *Hardware Asset Management*, this is in the **Hardware Asset Workspace** under **Asset audit**.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Laptop still belongs to somebody who left | No return in the exit process | Task for each exit |
| Serial number *To be filled by O.E.M.* | Maker didn't set it | Use your own asset tag |
| VM has a serial number like `VMware-56 4d …` | That's the ID of the VM | Not an asset. Only a CI |

## Sources

- [States and substates](https://www.servicenow.com/docs/r/it-asset-management/asset-management/t_SettingAssetStatesAndSubstates.html)
- [Audit your inventory](https://www.servicenow.com/docs/r/it-asset-management/hardware-asset-management/audit-your-inventory.html)

## See also

- [Inventory — Hardware Lifecycle](../hardware-lifecycle/index.md)
- [Asset Audit](../audit/index.md)
