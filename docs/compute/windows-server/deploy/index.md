---
tags:
  - windows
  - deployment
search:
  boost: 1.5
description: "Set up a new Windows Server: plan, install, set the name and network, update, join the domain, allow remote management, secure it and hand it over."
---
# Windows Server — Initial Deployment

<div class="kb-summary">
Take a new server from empty to ready, in an order that keeps it safe.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
a: "Plan"
b: "Install"
c: "Name and network"
d: "Install updates"
e: "Join the domain"
f: "Secure it"
g: "Verify and hand over"
a -> b -> c -> d -> e -> f -> g
```

!!! note "What was checked"
    The facts come from [Microsoft's Windows Server documentation](https://learn.microsoft.com/en-us/windows-server/). Nothing here was run on a production server.

## Before you begin

- **Access:** local Administrator, and an account that may join computers to the domain
- **Changes:** a new server changes little. Ask before you use an IP address or a name
- **Names:** replace anything in `<angle brackets>` with your own value

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: Learn Windows Server 2022 in Just 30 Mins](https://www.youtube.com/watch?v=QxsqVuwWrZs){ .md-button }
<!-- /video-link -->

## Plan

| Decide | Tip |
|---|---|
| Version | Windows Server 2025, if the application supports it |
| Server Core or Desktop Experience | Core has less to attack and update. You can't switch later without installing again |
| Name | Up to 15 characters |
| Network | IP address, prefix length, gateway and two DNS servers |
| Disks | Keep data on a separate drive from Windows |
| Owner | Who to call, and who approves restarts |

If you build many servers, make a template or use your deployment tool, so that they all come out the same.

## Install Windows

1. Start from the official installation media. For a virtual machine, turn on UEFI and Secure Boot first.
2. Choose the edition. The ones without **Desktop Experience** in the name are Server Core.
3. Choose a new installation, and the right disk. **Everything on that disk is erased.**
4. Set a long Administrator password.
5. On a virtual machine, install the guest tools. On a physical one, install the vendor's drivers.

On Server Core, the `SConfig` menu does most of the next steps.

## Set the Name and Network

```powershell
Get-NetAdapter
New-NetIPAddress -InterfaceAlias "<adapter>" -IPAddress <ip> -PrefixLength <length> -DefaultGateway <gateway>
Set-DnsClientServerAddress -InterfaceAlias "<adapter>" -ServerAddresses <dns-1>,<dns-2>
Set-TimeZone -Id "<time-zone>"
Rename-Computer -NewName <name> -Restart
```

A server in a domain must use the **domain's** DNS servers only. A public one, even as the second choice, causes login problems.

## Install Updates

Install every update **before** the server does real work:

- **With a desktop:** Settings > Windows Update
- **Server Core:** `SConfig`, option 6

Restart, and check again until nothing is left. Then add the server to your normal [update plan](../operations/install-upgrade/index.md#install-monthly-updates).

## Join the Domain

1. Check that the server can find a domain controller:

    ```powershell
    Resolve-DnsName -Type SRV _ldap._tcp.dc._msdcs.<domain>
    ```

2. Join it, straight into the right OU, so that it gets the right policies:

    ```powershell
    Add-Computer -DomainName <domain> -OUPath "<servers-ou>" -Credential (Get-Credential) -Restart
    ```

A domain member takes its time from the domain, so don't set a time server on it. For a server outside a domain:

```cmd
w32tm /config /syncfromflags:manual /manualpeerlist:"<ntp-1> <ntp-2>" /update
w32tm /resync
```

## Allow Remote Management

PowerShell remoting is already on in Windows Server. Limit who can reach it:

```powershell
Test-WSMan
Set-NetFirewallRule -DisplayGroup "Windows Remote Management" -RemoteAddress <admin-subnet>
```

In a domain, Kerberos protects the login, and the traffic is encrypted. Outside a domain, use HTTPS. The server first needs a certificate from a trusted authority, with its own name on it:

```cmd
winrm quickconfig -transport:https
winrm enumerate winrm/config/listener
```

Then allow TCP port 5986 from your admin network.

If you need Remote Desktop, allow it for that network only:

```powershell
Set-NetFirewallRule -DisplayGroup "Remote Desktop" -RemoteAddress <admin-subnet>
Enable-NetFirewallRule -DisplayGroup "Remote Desktop"
Set-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\Terminal Server' -Name fDenyTSConnections -Value 0
```

## Secure It

1. Apply the [Microsoft baseline](../security/hardening/index.md#use-the-microsoft-baseline).
2. Set up [Windows LAPS](../security/access-control/index.md#local-administrator-passwords).
3. Check the antivirus and the firewall.
4. Install your monitoring and backup agents.

## Add the Role

Now [add the disks](../operations/procedures/index.md#add-a-data-disk) and [the role](../operations/procedures/index.md#add-a-role-or-feature), or install the application.

## Verify

```powershell
Get-ComputerInfo -Property WindowsProductName, OsBuildNumber, CsName, CsDomain
Test-ComputerSecureChannel
Get-NetFirewallProfile | Select-Object Name, Enabled
Get-CimInstance Win32_Service -Filter "StartMode='Auto' AND State<>'Running'" | Select-Object Name, State
cscript //nologo C:\Windows\System32\slmgr.vbs /xpr
```

- `Test-ComputerSecureChannel` should say `True` on a domain member
- The firewall should be on for all three profiles
- The last command says if Windows is activated

Before you hand it over:

1. Restart it once, and check that everything comes back.
2. Take a first backup, and [restore a file from it](../operations/backup-restore/index.md#restore-files).
3. Save the [health check](../operations/health-checks/index.md) results as your "normal day".
4. Write down the name, address, owner and purpose.

## See also

- [Windows Server — Hardening](../security/hardening/index.md)
- [Windows Server — Procedures](../operations/procedures/index.md)
- [SConfig (microsoft.com)](https://learn.microsoft.com/en-us/windows-server/administration/server-core/server-core-sconfig)
