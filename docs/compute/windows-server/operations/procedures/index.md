---
tags:
  - windows
  - operations
description: "Step-by-step Windows Server tasks: safe restarts, disks, services, scheduled tasks, shared folders, roles, IP addresses, certificates and firewall rules."
---
# Windows Server — Procedures

<div class="kb-summary">
Everyday Windows Server tasks, step by step, with a way to check each one.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: right
a: "Check the server"
b: "Make one change"
c: "Verify"
d: "Write it down"
a -> b -> c -> d
```

!!! note "What was checked"
    The facts come from [Microsoft's Windows Server documentation](https://learn.microsoft.com/en-us/windows-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** local Administrator
- **Changes:** get approval, agree on a time, and check that you have a recent backup
- **Names:** replace anything in `<angle brackets>` with your own value

## Restart a Server Safely

1. See who is logged in, and tell them:

    ```cmd
    quser
    ```

2. In a cluster, move its roles to another node first.
3. Restart with a reason, so the next person can see why:

    ```cmd
    shutdown /r /t 60 /d p:4:1 /c "<change-number>"
    ```

4. After it starts, check the services and the application.

To stop the restart during the 60 seconds, run `shutdown /a`.

## See If a Restart Is Waiting

```powershell
Test-Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Component Based Servicing\RebootPending'
Test-Path 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\RebootRequired'
(Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager').PendingFileRenameOperations
```

A restart is waiting if either of the first two says `True`. The third lists files that will be replaced at the next start. Some programs add files there all the time, so it isn't proof on its own.

## Add a Data Disk

!!! danger "Check the disk number twice"
    `Initialize-Disk` and `Format-Volume` on the wrong disk destroy its data. Compare the size and serial number with the disk you added.

1. Find the new disk. Its partition style should be `RAW`:

    ```powershell
    Get-Disk | Select-Object Number, FriendlyName, SerialNumber, Size, PartitionStyle, IsOffline
    ```

2. Prepare that one disk:

    ```powershell
    Set-Disk -Number <number> -IsOffline $false
    Initialize-Disk -Number <number> -PartitionStyle GPT
    New-Partition -DiskNumber <number> -UseMaximumSize -DriveLetter <letter>
    Format-Volume -DriveLetter <letter> -FileSystem NTFS -NewFileSystemLabel "<label>"
    ```

`RAW` can also mean a disk whose partition table is damaged. If you didn't just add it, stop.

## Grow a Drive

Make the disk bigger in the storage or VM settings first. Then:

```powershell
Update-HostStorageCache
$max = (Get-PartitionSupportedSize -DriveLetter <letter>).SizeMax
Resize-Partition -DriveLetter <letter> -Size $max
```

This only works if the free space comes right after the partition. A recovery partition in between blocks it.

## Change a Service

```powershell
Get-Service <name> | Select-Object Status, StartType, DependentServices, ServicesDependedOn
Restart-Service <name>
```

If other services depend on it, `Restart-Service` stops and asks for `-Force`. That restarts them too, so check the list first.

Run services with a [managed service account](../../security/authentication/index.md#service-accounts) when you can.

## Create a Scheduled Task

```powershell
$do   = New-ScheduledTaskAction -Execute 'powershell.exe' -Argument '-NoProfile -File "C:\Scripts\<script>.ps1"'
$when = New-ScheduledTaskTrigger -Daily -At 3am
Register-ScheduledTask -TaskName '<task-name>' -Action $do -Trigger $when -User 'NT AUTHORITY\SYSTEM' -RunLevel Highest
```

- Only administrators should be able to change the script file. Anyone who can edit it can run commands as SYSTEM
- `Get-ScheduledTaskInfo '<task-name>'` shows the last result. `0` means it worked

## Share a Folder

1. Create the share for one group, not for everyone:

    ```powershell
    New-Item -ItemType Directory -Path <drive>:\<folder>
    New-SmbShare -Name <share> -Path <drive>:\<folder> -ChangeAccess "<domain>\<group>" -FolderEnumerationMode AccessBased
    ```

2. Give the same group access to the files:

    ```cmd
    icacls <drive>:\<folder> /grant "<domain>\<group>:(OI)(CI)M"
    ```

Users get the **stricter** of the two permissions. Don't deny access to Everyone. A deny always wins, so nobody could use the share.

## Add a Role or Feature

```powershell
Get-WindowsFeature *<word>*
Install-WindowsFeature <name> -IncludeManagementTools -WhatIf
Install-WindowsFeature <name> -IncludeManagementTools
```

The second line shows what would be installed, and if a restart is needed.

## Change the IP Address

Do this from the server's console, not over Remote Desktop. You lose the connection.

```powershell
Get-NetIPConfiguration
New-NetIPAddress -InterfaceAlias "<adapter>" -IPAddress <new-ip> -PrefixLength <length>
Remove-NetIPAddress -InterfaceAlias "<adapter>" -IPAddress <old-ip>
Register-DnsClient
```

If the gateway changes too, replace the default route as well. Then update firewall rules, monitoring and anything else that uses the old address.

## Install a Certificate

1. Import it so that the private key can't be exported again. You are asked for the password:

    ```powershell
    Import-PfxCertificate -FilePath <file>.pfx -CertStoreLocation Cert:\LocalMachine\My -Password (Read-Host -AsSecureString 'PFX password')
    ```

2. Check the name and the end date:

    ```powershell
    Get-ChildItem Cert:\LocalMachine\My | Select-Object Subject, Thumbprint, NotAfter, HasPrivateKey
    ```

3. Choose the new certificate in the application, such as IIS.
4. Delete the `.pfx` file. It holds the private key.

## Open a Firewall Port

```powershell
New-NetFirewallRule -DisplayName "<app> from <where>" -Direction Inbound -Protocol TCP -LocalPort <port> -RemoteAddress <allowed-subnet> -Profile Domain -Action Allow
```

Always set `-RemoteAddress`. Without it, the port is open to everyone who can reach the server.

## Verify

1. Check the thing you changed:

    ```powershell
    Get-Volume
    Get-Service <name>
    Get-SmbShareAccess <share>
    Test-NetConnection <server> -Port <port>
    ```

2. Run the last command from another computer.
3. Look for new errors in the System and Application logs.
4. Ask a user to try it.

## See also

- [Windows Server — CLI Reference](../cli-reference/index.md)
- [Windows Server — Install & Upgrade](../install-upgrade/index.md)
- [Windows Server — Access Control](../../security/access-control/index.md)
