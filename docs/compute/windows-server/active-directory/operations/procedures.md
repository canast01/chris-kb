---
tags:
  - windows
  - operations
description: "Active Directory procedures: users and groups, Group Policy, adding and removing domain controllers, FSMO roles, password policies and krbtgt."
---
# Active Directory — Procedures

<div class="kb-summary">
Step-by-step Active Directory jobs: groups, Group Policy, domain controllers, roles and passwords.

*Applies to: Windows Server 2019, 2022 and 2025*
</div>

```d2
direction: down
q: "Is the old DC still working?" {shape: diamond}
a: "Transfer the roles"
r: "Will it ever come back?" {shape: diamond}
b: "Fix it, then transfer"
c: "Seize the roles"
d: "Never turn the old DC on again"
q -> a: "Yes"
q -> r: "No"
r -> b: "Yes"
r -> c: "No"
c -> d
```

DC means domain controller.

!!! note "What was checked"
    The facts come from [Microsoft's Active Directory documentation](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview). Nothing here was run on a production domain.

## Before you begin

- **Access:** the right to manage the OU, or Domain Admin for DCs and roles
- **Changes:** get approval, agree on a time, and check that you have a recent backup of two domain controllers
- **Names:** replace anything in `<angle brackets>` with your own value

## Add a User to a Group

```powershell
Add-ADGroupMember -Identity "<group>" -Members "<user>"
Get-ADGroupMember -Identity "<group>" | Select-Object Name, SamAccountName
```

The user must log out and in again. Their login token still has the old groups.

## Create a Group for Access

Use two groups. People go in the first, and only the second gets the permission:

```powershell
New-ADGroup -Name "<role_group>" -GroupScope Global -GroupCategory Security -Path "<ou_DN>"
New-ADGroup -Name "<access_group>" -GroupScope DomainLocal -GroupCategory Security -Path "<ou_DN>"
Add-ADGroupMember -Identity "<access_group>" -Members "<role_group>"
```

| Scope | Who can be in it | Use it for |
|---|---|---|
| Global | People and global groups from the same domain | A job or team |
| Domain local | People and groups from any trusted domain | A permission |
| Universal | People, global and universal groups from the forest | A team across domains |

## When Someone Leaves

1. Disable the account, and write down its groups
2. Reset the password
3. Remove it from admin groups
4. Close its sessions in other systems, such as VPN and Microsoft 365
5. Delete it only after the waiting time in your rules

## Create a Group Policy

1. Make it, without a link:

    ```powershell
    New-GPO -Name "<policy>" -Comment "<owner and reason>"
    ```

2. Edit it in **Group Policy Management**
3. Link it to a **test OU** first:

    ```powershell
    New-GPLink -Name "<policy>" -Target "<test_ou_DN>"
    ```

4. On a test computer, run `gpupdate`, then `gpresult /h <file>.html`
5. Link it to the real OU

Policies apply in this order: local, site, domain, OU, then child OU. The last one wins, unless a higher one is **Enforced**.

If you limit a policy to one group, keep **Read** for `Authenticated Users` or `Domain Computers`. Without it, user settings don't apply.

## Back Up and Restore Group Policy

```powershell
Backup-GPO -All -Path "<empty_folder>"
Restore-GPO -Name "<policy>" -Path "<folder>"
```

`Restore-GPO` **replaces the current settings**. It doesn't restore links, so write those down too.

## Add a DC

1. Install Windows Server, give it a fixed IP address, and install all updates
2. Point its DNS to a working DC
3. Install the role:

    ```powershell
    Install-WindowsFeature AD-Domain-Services -IncludeManagementTools
    ```

4. Test first, then promote it. Both ask for a DSRM password. Save it in your password vault:

    ```powershell
    Test-ADDSDomainControllerInstallation -DomainName "<domain>" -InstallDns -Credential (Get-Credential)
    Install-ADDSDomainController -DomainName "<domain>" -SiteName "<site>" -InstallDns -Credential (Get-Credential)
    ```

5. After it restarts, run the [health check](health-checks.md)
6. Add it to your backups and monitoring

## Remove a DC

1. Check that other DCs are healthy, and that one of them is a global catalog
2. [Move its roles](#move-the-fsmo-roles)
3. Find out who still uses its IP address for DNS, LDAP or time
4. Test, then demote it. It asks for a new local administrator password:

    ```powershell
    Test-ADDSDomainControllerUninstallation
    Uninstall-ADDSDomainController
    ```

5. Check that it's gone from DNS and from **Sites and Services**

## Remove a DC That Is Gone

Only do this if the DC will **never** come back.

1. Make sure it can't start: remove its network, or delete the VM
2. In **Active Directory Users and Computers**, open the **Domain Controllers** OU
3. **Check the name twice**, then delete its computer object, and say that it's permanently offline
4. Delete it from **Sites and Services** too, and remove its old DNS records

See [Microsoft's cleanup steps](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/ad-ds-metadata-cleanup).

## Move the FSMO Roles

Five special jobs are each done by one DC only. See who has them:

```cmd
netdom query fsmo
```

Transfer them while both DCs work:

```powershell
Move-ADDirectoryServerOperationMasterRole -Identity <new_dc> `
  -OperationMasterRole PDCEmulator, RIDMaster, InfrastructureMaster
```

The other two are `SchemaMaster` and `DomainNamingMaster`. Use the DC's short name, because the full name can fail. If you move the PDC emulator, [set its time source](#set-the-time-source) too.

!!! danger "Seize a role only if the old DC is gone for good"
    Adding `-Force` to the command above seizes the roles. After that, **never connect the old DC again**. Two DCs with the same role can damage the domain. Clean up the old one with the steps above.

## Set the Time Source

The DC with the PDC emulator role gets its time from outside. All the others follow it. On that DC:

```cmd
w32tm /config /manualpeerlist:"<ntp1>,0x8 <ntp2>,0x8" /syncfromflags:manual /reliable:yes /update
w32tm /resync
w32tm /query /source
```

On a DC that no longer has the role:

```cmd
w32tm /config /syncfromflags:domhier /reliable:no /update
```

If the DCs are VMs, don't let the host set their time as well.

## Set Stricter Password Rules for a Group

```powershell
New-ADFineGrainedPasswordPolicy -Name "<policy>" -Precedence 10 `
  -MinPasswordLength 20 -PasswordHistoryCount 24 -ComplexityEnabled $true `
  -LockoutThreshold 10 -LockoutDuration "00:15:00" -LockoutObservationWindow "00:15:00"
Add-ADFineGrainedPasswordPolicySubject -Identity "<policy>" -Subjects "<group>"
Get-ADUserResultantPasswordPolicy -Identity "<user>"
```

If a user has more than one, the lowest precedence number wins. The numbers above are examples. Use your own rules.

## Change the krbtgt Password

This account signs every Kerberos ticket. Defender for Identity warns if its password is more than 180 days old.

1. Check that replication has **no failures**
2. Reset the password of `krbtgt` in **Active Directory Users and Computers**. What you type doesn't matter, because AD makes its own
3. Wait until every DC has the change, and for **at least 10 hours**
4. Watch for login problems
5. Reset it a **second time**

If you do it twice too quickly, logins and services fail across the domain. If you think it was stolen, call your security team first.

## Verify

- The change shows on more than one DC
- `repadmin /replsummary` shows no failures
- You tested as a normal user, not only as an administrator

## See also

- [Active Directory — Health checks](health-checks.md)
- [Active Directory — CLI reference](cli-reference.md)
- [Active Directory — Backup and restore](backup-restore.md)
