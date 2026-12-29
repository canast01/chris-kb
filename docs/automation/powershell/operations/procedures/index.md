---
tags:
  - operations
  - powershell
description: "Put a PowerShell script into production, run it on a schedule with a managed account, change it safely, use HTTPS remoting, and sign scripts."
---
# PowerShell — Procedures

<div class="kb-summary">
Put a script into production, run it on a schedule, and change it safely.

*Applies to: PowerShell 7.6 (LTS) and 7.7, and Windows PowerShell 5.1 where noted*
</div>

```d2
direction: right
a: "Write and test"
b: "Review in Git"
c: "Put on the server"
d: "Schedule"
e: "Watch"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from [Microsoft's PowerShell documentation](https://learn.microsoft.com/en-us/powershell/), read in December 2026. The commands and scripts were **not run**. Test them on a test server first.

## Before you begin

- **Access:** an administrator of the server. For managed accounts, also someone who manages Active Directory
- **Changes:** test on a test server first. Get approval, and agree on a time, before you change production
- **Names:** replace anything in `<angle_brackets>` with your own value

## Put a Script on a Server

1. Let a second person read the script in Git.
2. Copy it to a folder that only administrators can change, such as `C:\Automation`. Check it:

    ```powershell
    Get-Acl -Path C:\Automation | Format-List Owner, AccessToString
    ```

    If a normal user can change a script that runs with more rights, that user has these rights too.

3. Run it with `-WhatIf`, if it supports that. Then run it for one item.

## Run a Script on a Schedule

Use a **group managed service account** (gMSA). Windows changes its password by itself, and nobody knows it. Your Active Directory team creates it.

1. On the server, check that it works:

    ```powershell
    Test-ADServiceAccount -Identity <gmsa>
    ```

2. Give the account only the rights that the script needs. Don't make it an administrator.
3. Create the task:

    ```powershell
    $action = New-ScheduledTaskAction -Execute 'C:\Program Files\PowerShell\7\pwsh.exe' `
        -Argument '-NoProfile -NonInteractive -File "C:\Automation\<script>.ps1"' `
        -WorkingDirectory 'C:\Automation'
    $trigger = New-ScheduledTaskTrigger -Daily -At '06:00'
    $principal = New-ScheduledTaskPrincipal -UserId '<DOMAIN>\<gmsa>$' -LogonType Password
    $settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew `
        -ExecutionTimeLimit (New-TimeSpan -Hours 1) -StartWhenAvailable
    Register-ScheduledTask -TaskPath '\Automation\' -TaskName '<task>' `
        -Action $action -Trigger $trigger -Principal $principal -Settings $settings
    ```

    You don't enter a password for a gMSA.

4. Run it once, and look at the result:

    ```powershell
    Start-ScheduledTask -TaskPath '\Automation\' -TaskName '<task>'
    Get-ScheduledTaskInfo -TaskPath '\Automation\' -TaskName '<task>'
    ```

Why these options?

- **`-Principal`:** without it, the task belongs to **you**, and runs only while you're logged in
- **`-File`:** the script's exit code reaches the Task Scheduler
- **`-MultipleInstances IgnoreNew`:** it never runs twice at the same time
- **`-StartWhenAvailable`:** a missed run starts later. Leave it out if it must not run during the day

## Change a Script

1. Change it in Git, with a review.
2. Turn off the task, and check that it isn't running:

    ```powershell
    Disable-ScheduledTask -TaskPath '\Automation\' -TaskName '<task>'
    (Get-ScheduledTask -TaskPath '\Automation\' -TaskName '<task>').State
    ```

    If it was running, it goes on until it's done. Wait for it.

3. Copy the new version to the server. Git has the old one.
4. Test it with `-WhatIf`, then for real. Look at the result.
5. Turn the task on again with `Enable-ScheduledTask`.

**To go back,** copy the old version from Git.

## Pause Tasks During Maintenance

Save which tasks are on now. Later, turn on only these:

```powershell
$on = Get-ScheduledTask -TaskPath '\Automation\' | Where-Object State -ne 'Disabled'
$on | Select-Object TaskPath, TaskName | Export-Csv -Path .\tasks-on.csv -NoTypeInformation
$on | Disable-ScheduledTask
```

After the maintenance:

```powershell
Import-Csv -Path .\tasks-on.csv | ForEach-Object {
    Enable-ScheduledTask -TaskPath $_.TaskPath -TaskName $_.TaskName
}
```

## Remoting over HTTPS

**Do you need it?** In a domain, normal remoting on port 5985 is already safe: Kerberos checks the server, and everything after the login is encrypted. You need HTTPS for servers **outside** the domain, or if your rules demand it.

1. Get a certificate from your CA, with the server's full name and the purpose **Server Authentication**. Put it in the computer's store.
2. On the server:

    ```powershell
    Get-ChildItem -Path Cert:\LocalMachine\My | Select-Object Subject, NotAfter, Thumbprint
    New-Item -Path WSMan:\localhost\Listener -Transport HTTPS -Address * `
        -CertificateThumbPrint '<thumbprint>' -Force
    New-NetFirewallRule -DisplayName 'WinRM HTTPS' -Direction Inbound -Protocol TCP `
        -LocalPort 5986 -Action Allow -RemoteAddress <management_network>
    ```

3. From your computer:

    ```powershell
    Enter-PSSession -ComputerName <full_server_name> -UseSSL -Credential (Get-Credential)
    ```

Don't use `-SkipCACheck` or `-SkipCNCheck`. They turn off what you just set up.

**When you renew the certificate,** the listener still uses the old one. Remove the listener and create it again with the new thumbprint. Put the date in your calendar.

## Sign a Script

You need a certificate for **code signing** from your CA.

```powershell
$cert = Get-ChildItem -Path Cert:\CurrentUser\My -CodeSigningCert | Select-Object -First 1
Set-AuthenticodeSignature -FilePath .\<script>.ps1 -Certificate $cert `
    -TimestampServer '<timestamp_server_url>'
Get-AuthenticodeSignature -FilePath .\<script>.ps1
```

- With the time stamp, the signature stays good after the certificate ends
- Sign as the last step. Any change to the file breaks the signature
- `HashMismatch` means that the file was changed after signing. **Don't run it**

## Make a Module

If several scripts need the same function, put it in a module:

```powershell
New-Item -Path .\MyTools -ItemType Directory
Set-Content -Path .\MyTools\MyTools.psm1 -Value (Get-Content -Path .\functions.ps1)
New-ModuleManifest -Path .\MyTools\MyTools.psd1 -RootModule 'MyTools.psm1' `
    -ModuleVersion '1.0.0' -FunctionsToExport 'Get-ServerStatus'
Import-Module .\MyTools\MyTools.psd1 -Force
Get-Command -Module MyTools
```

The folder and the files need the same name. For your company, use a private repository. The PowerShell Gallery is public.

## Verify

- The task ran twice on its own schedule, and the results are right
- A failed run shows a result that isn't `0x0`. Test this on purpose
- All tasks that were on before the maintenance are on again

## See also

- [Scripts](../scripts/index.md)
- [Health checks](../health-checks/index.md)
- [Access control](../../security/access-control/index.md)
