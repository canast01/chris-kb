---
tags:
  - azure
  - compute
description: "Azure boot diagnostics: turn it on, read the screenshot and the log, what common messages mean, and repair the disk of a VM that does not start."
---
# Boot Diagnostics

<div class="kb-summary">
Boot diagnostics shows the screen and the start messages of a VM. It's the first thing to look at if a server doesn't answer.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

vm: "VM doesn't\nanswer"
s: "Screenshot"
l: "Start messages"
c: "Serial Console"
r: "Repair VM"

vm -> s: "Windows"
vm -> l: "Linux"
s -> c: "sign in"
l -> c
c -> r: "if nothing helps"
```

## Turn it on

```bash
az vm boot-diagnostics enable --resource-group <rg> --name <vm>
```

Without `--storage`, Azure keeps the data itself. That's recommended and costs nothing. It needs no restart. You also need it for the [Serial Console](../serial-console/index.md).

Which servers don't have it?

```bash
az vm list --query "[?diagnosticsProfile.bootDiagnostics.enabled!=\`true\`].{name:name, group:resourceGroup}" --output table
```

## Look

- **Screenshot:** the VM → **Help** → **Boot diagnostics** → **Screenshot**. Good for Windows.
- **Messages:** good for Linux:

```bash
az vm boot-diagnostics get-boot-log --resource-group <rg> --name <vm> | tail -60
```

The messages can contain names, addresses and sometimes passwords of start scripts. Read them before you send them to somebody.

## What does it mean?

| You see | Meaning | Next step |
|---|---|---|
| Sign-in screen (Windows), `login:` (Linux) | The server runs | It's the network: [Network Watcher](../../networking/network-watcher/index.md) |
| "Getting Windows ready", "Working on updates" | Updates | **Wait**, an hour or longer. A restart now can damage it |
| Blue screen with a code | Windows error | Search for the code in Microsoft's guides |
| `INACCESSIBLE_BOOT_DEVICE` | Windows can't find its disk | Repair VM |
| BitLocker asks for a key | Disk is locked | Get the recovery key |
| `Give root password for maintenance`, `emergency mode` | Often a wrong line in `/etc/fstab` | [Serial Console](../serial-console/index.md) |
| `grub>` or `grub rescue>` | Start program doesn't find the system | Repair VM |
| `Kernel panic` | Kernel or its files are damaged | Start the older kernel in the menu |
| `Out of memory: Killed process` | Memory is full | Larger size, find the program |
| `No space left on device` | Disk is full | Clean up, or [make it bigger](../../storage/managed-disks/index.md#make-a-disk-bigger) |

## Repair the disk

If the Serial Console doesn't help, repair the disk from another VM. Azure makes a **copy** of the system disk, so the original stays as it is.

```bash
az extension add --name vm-repair
az vm repair create --resource-group <rg> --name <vm> --verbose
```

1. The command asks for a user name and a password for the repair VM.
2. Sign in to the repair VM. The copy is there as an additional disk.
3. Correct the mistake, for example the line in `etc/fstab` on this disk.
4. Swap the disk of the broken VM for the repaired one:

```bash
az vm repair restore --resource-group <rg> --name <vm> --verbose
```

5. Test, and keep the old disk for a few days.

Before that, ask yourself if a restore from the [backup](../../backup-dr/index.md) isn't faster.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| No picture | VM is off, or just started | Start it, wait a few minutes |
| `403` or no data | Own storage account with firewall | Change to the managed one: `enable` without `--storage` |
| Linux log is empty | The image doesn't write to the serial port | `console=ttyS0` in the kernel settings |

## Sources

- [Boot diagnostics](https://learn.microsoft.com/azure/virtual-machines/boot-diagnostics)
- [Start errors on Windows](https://learn.microsoft.com/troubleshoot/azure/virtual-machines/windows/boot-error-troubleshoot)
- [Repair with commands](https://learn.microsoft.com/troubleshoot/azure/virtual-machines/windows/repair-windows-vm-using-azure-virtual-machine-repair-commands)

## See also

- [Serial Console](../serial-console/index.md)
- [Virtual Machines](../virtual-machines/index.md)
