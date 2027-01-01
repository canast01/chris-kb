---
tags:
  - operations
  - esxi
  - vmware
description: "Save and restore the settings of an ESXi host with PowerCLI, and what to do with a TPM."
---
# ESXi — Backup & Restore

<div class="kb-summary">
Save the settings of a host, and bring them back after a new installation.

*Applies to: ESX 9.x (VCF/VVF 9) and ESXi 8.0 U3 (support ends 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

s: "Save the settings"
f: "The host breaks"
i: "Install the same build"
r: "Restore the settings"
c: "Check"
s -> f -> i -> r -> c
```

This saves the **host**, such as its network, storage settings and passwords. It doesn't save the virtual machines. For those you need a backup tool, see [Backup](../architecture/integrations.md).

## Before you begin

- **Access:** *Administrator* on the host
- **Same build:** you can only restore to exactly the same ESXi build. Write it down with each backup
- **Same server:** the ID of the server must match too
- **Private:** the file holds secrets, such as password hashes. Keep it like a password, and never in Git
- **When:** before each update, and after each change of the settings

Do you manage the cluster with a [configuration profile](../architecture/design-standards.md#one-configuration-for-the-cluster)? Then it's often faster to install the host again, and apply the profile.

## Save the Settings

One host, or all of them:

```powershell
$folder = 'C:\ESXi-Backup'
New-Item -ItemType Directory -Path $folder -Force | Out-Null

Get-VMHost | Where-Object ConnectionState -ne 'NotResponding' | ForEach-Object {
    Get-VMHostFirmware -VMHost $_ -BackupConfiguration -DestinationPath $folder
}
Get-VMHost | Select-Object Name, Version, Build | Export-Csv -Path "$folder\builds.csv" -NoTypeInformation
```

It needs ports 80 and 443 to the hosts. Without PowerCLI, on the host itself:

```bash
vim-cmd hostsvc/firmware/sync_config
vim-cmd hostsvc/firmware/backup_config
```

The second command shows a web address. Replace the `*` in it with the address of the host, and download the file soon.

## Save the Recovery Key

A host with a TPM encrypts its settings. If the TPM or the mainboard is replaced, the host only starts with this key:

```bash
esxcli system settings encryption recovery list
```

Keep the key in your password safe, together with the host name.

## Restore

!!! danger "The host restarts at once"
    The restore replaces **all** settings, also the root password. The host must be in maintenance mode.

1. Install exactly the same build, and give the host its old address.
2. Connect PowerCLI **directly to the host**, not to vCenter.
3. Restore:

    ```powershell
    Connect-VIServer -Server <host> -Credential (Get-Credential)
    Set-VMHost -State Maintenance
    Set-VMHostFirmware -VMHost <host> -Restore -SourcePath C:\ESXi-Backup\<file>.tgz
    ```

4. It asks for the root login, then restarts the host.
5. Connect the host in vCenter again.

New mainboard? Then the ID is different. Add `-Force`, and check afterwards that no other host uses the same ID. Broadcom describes it all in [KB 313510](https://knowledge.broadcom.com/external/article/313510).

## Verify

- [ ] The host is connected in vCenter, in the right cluster
- [ ] All VMkernel adapters answer
- [ ] All datastores are there
- [ ] Time and logs work
- [ ] A test machine can move to the host
- [ ] The host has left maintenance mode

Test the restore once a year on a spare host. Only then do you know that it works.

## See also

- [ESXi — Install & Upgrade](install-upgrade.md)
- [ESXi — Procedures](procedures.md)
- [vCenter — Backup & Restore](../../vcenter/operations/backup-restore.md)
