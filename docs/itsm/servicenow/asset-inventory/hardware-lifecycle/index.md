---
tags:
  - servicenow
---
# Inventory — Hardware Lifecycle

```bash
# Dell — check and update firmware via iDRAC
racadm getversion                        # current firmware versions
racadm fwupdate -g -u -a <tftp-server>  # update all components

# HPE iLO — firmware inventory
hponcfg -f get_fw_version.xml

# Check vendor EoS dates
# Dell: https://www.dell.com/support/lifecycle/
# HPE: https://support.hpe.com/hpesc/public/home

# Linux — check BIOS version
dmidecode -t bios | grep -E "Version|Release Date"

# Check if fwupd supports the device
fwupdmgr get-devices
fwupdmgr refresh && fwupdmgr update  # update via LVFS
```


```text title="Expected output"
Dell iDRAC Firmware Information:
Firmware Version: 2.63.60.00
System BIOS: 2.14.2
Baseboard Management Controller: 2.63.60.00
Lifecycle Controller: 2.14.2

HPE iLO Firmware Inventory:
iLO Firmware Version: 2.78
System ROM Version: U32 v2.14 (06/15/2023)

Linux BIOS Information:
	Version: F12
	Release Date: 03/21/2023

Available Devices:
 1. Dell System Update (com.dell.idrac)
    Current version: 2.63.60.00
    Upgradable: Yes
 2. System Firmware (org.uefi.capsule)
    Current version: 2.14.2
    Upgradable: Yes

Refreshing metadata from LVFS...
Successfully refreshed 3 remotes
Updating firmware...
Dell System Update: 2.63.60.00 → 2.64.10.00 [████████████████] 100%
System Firmware: 2.14.2 → 2.15.1 [████████████████] 100%
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `racadm: ERROR: DRAC IP <192.168.1.100> is not reachable` | Verify iDRAC network connectivity and ensure the IP address is correct with `ping <drac-ip>`. |
    | `hponcfg: ERROR: Unable to locate iLO interface` | Confirm HPE iLO is enabled in BIOS and accessible via the management network interface. |
    | `fwupdmgr: No devices found that support firmware updates` | Install the appropriate firmware plugin package (e.g., `fwupd-plugin-dell` or `fwupd-plugin-hpe`) for your hardware vendor. |
!!! danger "Erasing a disk can't be undone"
    There are **no erase commands to copy here**. The old ones named `/dev/sda`, which is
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

```d2
direction: down

component_a: "Component A" {shape: rectangle}
component_b: "Component B" {shape: rectangle}
component_c: "Component C" {shape: rectangle}

component_a -> component_b: uses
component_b -> component_c: uses
```
