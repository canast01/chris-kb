---
tags:
  - servicenow
  - asset-management
description: "Hardware lifecycle: the vendor dates that matter, plan replacements, firmware overview, decommission a device, erase or destroy disks safely, and keep the proof."
---
# Inventory — Hardware Lifecycle

<div class="kb-summary">
From purchase to disposal: plan replacements in time, and get rid of old devices without giving away your data.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

p: "Plan and buy"
i: "Install"
u: "Run"
e: "End of support\nis near"
d: "Decommission"
w: "Erase or\ndestroy disks"
o: "Dispose,\nwith proof"

p -> i -> u -> e -> d -> w -> o
```

## Dates from the vendor

| Date | Means | Do |
|---|---|---|
| End of sale | Can't be bought anymore | Buy the last expansions. Plan the successor |
| End of support | No regular help or parts anymore | Must be replaced **before** that |
| End of extended support | Only limited help until here | Only as a bridge, with a date |
| End of life | Vendor has finished with it | Shouldn't be running anymore |

ServiceNow stores them at the **model**, not at each device. So one entry covers all devices of the same type. *Publisher* dates come from the vendor, *Internal* ones are your own.

**Security updates usually end with support.** For firewalls and other devices at the internet, that's the date that counts, even if they still work well.

## Plan replacements

| Device | Usual time | Start planning |
|---|---|---|
| Server | 5 to 7 years | 12 months before |
| Storage | 5 to 7 years | 18 months before, because data has to move |
| Switch | 7 to 10 years | 12 months before |
| Firewall | 5 to 7 years | 12 months before |
| Laptop | 3 to 5 years | 6 months before |
| UPS battery | 3 to 5 years | At the yearly test |

These are common values, not rules. What counts are the vendor's dates, failures and power use.

## Firmware at a glance

```bash
sudo dmidecode -s bios-version
sudo dmidecode -s bios-release-date
fwupdmgr get-devices          # which devices can fwupd update?
fwupdmgr get-updates          # only shows, installs nothing
```

An update needs a [change](../../change-management/change-request/index.md) with a way back. Often there's none for firmware.

## Decommission a device

1. Who still uses it? Look at connections and ask the owner in writing.
2. Is the data somewhere else, and was a restore tested?
3. Switch it off and wait two to four weeks. **Don't remove anything yet.**
4. Remove it from monitoring, backup, DNS, directory, firewall rules and licenses.
5. Set the CI to *Retired* and the asset to *In stock*, *Pending disposal*.
6. End the [support contract](../support-contracts/index.md) for this serial number.

## Erase disks

!!! danger "Erasing a disk can't be undone"
    There are **no erase commands to copy here**. Old ones named `/dev/sda`, which is
    often the computer's **main disk**. If they were run on the wrong disk, stop using that
    system and contact the data owner straight away.

1. Check that its data isn't needed, including for backups, legal holds or investigations.
   Make sure anything that must be kept can be restored.
2. Match the asset tag, model and **serial number** with the approved disposal record. Have
   the owner and a second person check them. **A device name isn't enough.**
3. If you can, move the disk to an approved erase station with **no other data disks**.
4. Use an approved method for that **exact type of disk**. Overwriting may not erase
   everything on an SSD, so follow the maker's instructions and your security rules.
5. Check the result and keep the erase or destruction record. If it fails, keep the disk
   secure and follow your destruction process.

The usual guide is NIST SP 800-88. It knows three levels: *Clear* (overwrite), *Purge* (for example the disk's own secure erase or deleting its key) and *Destroy*. Think also of flash memory in switches, printers and controllers.

## Dispose

- Give it only to a company with a contract for data protection. Count the devices at handover, by serial number.
- Keep the **certificate** with serial numbers at the asset.
- With *Hardware Asset Management*, a **disposal order** leads through it: verify assets, schedule the pickup, departure, confirmation of the vendor, documents. It can be canceled only until the transit stage.
- At the end: asset to *Retired*, *Disposed*. Don't delete it.

## Sources

- [Lifecycle dates](https://www.servicenow.com/docs/r/it-asset-management/hardware-asset-management/model-lifecycle-fields.html)
- [Stages of a disposal order](https://www.servicenow.com/docs/r/it-asset-management/hardware-asset-management/hardware-disposal-stages.html)
- [Create a disposal order](https://www.servicenow.com/docs/r/it-asset-management/hardware-asset-management/create-disposal-order.html)
- [NIST SP 800-88](https://csrc.nist.gov/pubs/sp/800/88/r2/final)

## See also

- [Asset Lifecycle Management](../asset-lifecycle/index.md)
- [System Decommission](../../lifecycle/system-decommission/index.md)
