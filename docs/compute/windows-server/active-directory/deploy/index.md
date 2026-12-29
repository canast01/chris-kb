---
tags:
  - deployment
  - windows
search:
  boost: 1.5
description: "Deploy a new Active Directory forest: naming, first domain controller, time, DNS, second domain controller, sites, OUs and first backup."
---
# Active Directory — Initial Deployment

<div class="kb-summary">
Build a new Active Directory forest with two domain controllers, working DNS and time, and a first backup.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
a: "Choose the name"
b: "Build the first DC"
c: "Set time and DNS"
d: "Add a second DC"
e: "Add sites and OUs"
f: "Back up and check"
a -> b
b -> c
c -> d
d -> e
e -> f
```

DC means domain controller.

!!! note "What was checked"
    The facts come from [Microsoft's Active Directory documentation](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview). Nothing here was run on a production domain.

## Before you begin

- **Access:** local administrator on the new servers
- **Changes:** some choices, such as the domain name, are very hard to change later. Read the first section before you start
- **Names:** replace anything in `<angle brackets>` with your own value

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: How to create an Active Directory domain (Windows Server 2025)](https://www.youtube.com/watch?v=ADakXsa8ry8){ .md-button }
<!-- /video-link -->

## Decide These First

| Choice | Advice |
|---|---|
| Name | A part of a domain that you **own**, such as `corp.example.com`. Don't use your public website's name, or `.local` |
| Short name | 15 characters or fewer |
| Number of domains | One, unless you have a strong reason for more |
| DCs | At least two, on different hosts |
| Windows version | The newest one that your apps support |

New Windows Server 2025 domains require LDAP signing. Check that your old apps can do it.

## Prepare the Servers

1. Install Windows Server and all updates
2. Set the final computer name now
3. Give it a fixed IP address:

    ```powershell
    New-NetIPAddress -InterfaceAlias "<nic>" -IPAddress <ip> -PrefixLength <prefix> -DefaultGateway <gateway>
    ```

4. For virtual DCs, stop the host from setting their time
5. Open the [needed ports](../architecture/ports.md) between the DCs, and from the clients

## Create the Forest

1. Install the role on the first server:

    ```powershell
    Install-WindowsFeature AD-Domain-Services -IncludeManagementTools
    ```

2. Test first. It asks for a new DSRM password. **Save it in your password vault**, because you need it for restores:

    ```powershell
    Test-ADDSForestInstallation -DomainName "corp.example.com" -DomainNetbiosName "CORP" -InstallDns
    ```

3. Create the forest. The server restarts:

    ```powershell
    Install-ADDSForest -DomainName "corp.example.com" -DomainNetbiosName "CORP" -InstallDns
    ```

A warning about DNS delegation is normal for a new internal name.

## Set the Time

The first DC gets its time from outside, and everything else follows it. See [Set the time source](../operations/procedures.md#set-the-time-source).

## Set Up DNS

1. Forward other names to your company's DNS servers, or your provider's:

    ```powershell
    Set-DnsServerForwarder -IPAddress <dns1>, <dns2>
    ```

2. Add a reverse zone for each network:

    ```powershell
    Add-DnsServerPrimaryZone -NetworkId "<network>/<prefix>" -ReplicationScope Domain -DynamicUpdate Secure
    ```

3. Clean up old records by turning on scavenging. Try it on one zone first, because it deletes records

**Clients must use only the DCs for DNS.** Don't add a public server as the second one, or logins will fail now and then.

## Add the Second DC

Do this **before** you put users in the domain. Follow [Add a DC](../operations/procedures.md#add-a-dc).

Then set DNS on both. Each DC uses the **other one first**, and itself (`127.0.0.1`) second.

## Add Sites and Subnets

If you have more than one location, tell AD, so that people use a DC near them:

```powershell
New-ADReplicationSite -Name "<site>"
New-ADReplicationSubnet -Name "<network>/<prefix>" -Site "<site>"
New-ADReplicationSiteLink -Name "<link>" -SitesIncluded "<site1>", "<site2>" -Cost 100 -ReplicationFrequencyInMinutes 15
```

## Create the OUs

Keep it simple. Make an OU when you need a different policy or a different team:

```powershell
$root = (Get-ADDomain).DistinguishedName
'Admin', 'Servers', 'Workstations', 'Users and Groups', 'Service Accounts' | ForEach-Object {
  New-ADOrganizationalUnit -Name $_ -Path $root -ProtectedFromAccidentalDeletion $true
}
```

**Leave the DCs in the built-in Domain Controllers OU.** Their policies are linked there.

Send new computers to the right place, instead of the default container:

```cmd
redircmp "OU=Workstations,<domain_DN>"
```

## Protect It Before You Use It

1. [Turn on the Recycle Bin](../operations/backup-restore.md#turn-on-the-recycle-bin)
2. Link [Microsoft's baseline](../security/hardening.md#use-microsofts-security-baseline) to the Domain Controllers OU
3. Set up the [admin tiers](../security/access-control.md#split-your-admins-into-tiers) and your own admin accounts
4. Put the built-in Administrator's password in the vault, and stop using that account
5. [Back up both DCs](../operations/backup-restore.md#back-up-a-dc)

## Verify

```cmd
dcdiag /e /q
repadmin /replsummary
netdom query fsmo
nltest /dsgetdc:corp.example.com
```

- There are no errors, and both DCs share `SYSVOL` and `NETLOGON`
- A test computer can join, and a test user can log in
- Turn off the first DC for a moment. Logins **still work**

## See also

- [Active Directory — Health checks](../operations/health-checks.md)
- [Active Directory — Hardening](../security/hardening.md)
- [Install AD DS (microsoft.com)](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/install-active-directory-domain-services--level-100-)
