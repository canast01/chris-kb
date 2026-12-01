---
tags:
  - operations
  - windows
description: "Active Directory domain and forest functional levels determine which features are available and which DC OS versions are supported. Raising functional..."
---
# Active Directory — Install & Upgrade

<div class="kb-summary">
Active Directory domain and forest functional levels determine which features are available and which DC OS versions are supported. Raising functional levels is a one-way operation and requires all DCs to run at least the corresponding Windows Server version.

*Applies to: Windows Server 2019 / 2022*
</div>
![Active Directory — Install & Upgrade](../../../../assets/compute-windows-server-active-directory-operations-install-u.svg)

 SYSVOL replication must be migrated from FRS to DFSR before the domain functional level can be raised to Windows Server 2008 R2 or higher.

## Before you begin

- **Access:** Local Administrator or Domain Admin on target hosts
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Domain Functional Level Upgrade Flow

```d2
direction: right

start: "Plan DFL / FFL upgrade" {shape: oval}
inventoryDCs: "Inventory all DCs\nGet-ADDomainController -Filter *" {shape: rectangle}
checkOS: "All DCs running\ntarget OS version?" {shape: rectangle}
upgradeOldDCs: "Promote new DCs at target OS\nDecommission old DCs first" {shape: rectangle}
checkSysvol: "SYSVOL using\nDFSR?" {shape: rectangle}
migrateDFSR: "Run dfsrmig migration\nPrepared → Redirected → Eliminated" {shape: rectangle}
runAdprep: "Run adprep /forestprep\nthen /domainprep" {shape: rectangle}
raiseDFL: "Set-ADDomainMode\n(raise DFL" {shape: rectangle}
raiseFFL: "Set-ADForestMode\n(raise FFL — after DFL" {shape: rectangle}
validate: "Validate:\ndcdiag /c + repadmin /replsummary" {shape: rectangle}

start -> inventoryDCs
inventoryDCs -> checkOS
checkOS -> upgradeOldDCs
checkOS -> checkSysvol
upgradeOldDCs -> checkSysvol
checkSysvol -> migrateDFSR
checkSysvol -> runAdprep
migrateDFSR -> runAdprep
runAdprep -> raiseDFL
raiseDFL -> raiseFFL
raiseFFL -> validate
```

---
## Domain and Forest Functional Levels

| Domain Functional Level | Minimum DC OS | Key Feature Unlocked |
|---|---|---|
| Windows Server 2016 | Server 2016 | Privileged Access Management, PAC compression |
| Windows Server 2025 | Server 2025 | Optional 32k database pages |

Windows Server 2019 and 2022 have no new functional levels: they use the 2016 level. Every DC must run Server 2025 before you raise to the 2025 level. See [functional levels](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/active-directory-functional-levels).

Raise domain functional level after confirming all DCs are running the target OS version:

```powershell
# Verify all DC OS versions before raising DFL
Get-ADDomainController -Filter * | Select-Object Name, OperatingSystem, OperatingSystemVersion

# Raise domain functional level
Set-ADDomainMode -Identity "corp.example.com" -DomainMode Windows2016Domain

# Raise forest functional level (requires DFL to already be at target level)
Set-ADForestMode -Identity "example.com" -ForestMode Windows2016Forest
```

---

## SYSVOL FRS to DFSR Migration

Run from the PDC Emulator. Do not skip states — wait for convergence at each stage.

```powershell
# Check current SYSVOL replication state
dfsrmig /GetMigrationState

# Run ONE stage at a time. Before each new stage, /GetMigrationState must say
# that all DCs have reached the current one.
dfsrmig /SetGlobalState 1   # Prepared
dfsrmig /GetMigrationState  # wait until every DC is done

# Only after every DC is Prepared:
# dfsrmig /SetGlobalState 2   # Redirected
# dfsrmig /GetMigrationState

# Only after every DC is Redirected, with backups and SYSVOL checked.
# WARNING: you cannot roll back after Eliminated.
# dfsrmig /SetGlobalState 3   # Eliminated
# dfsrmig /GetMigrationState
```

---

## AD Schema Updates

Schema updates are required before adding the first DC of a new OS version. Run `adprep` from the media of the highest new OS version being introduced.

```powershell
# From Windows Server installation media, run on the Schema Master:
adprep.exe /forestprep

# Run on each domain that will contain the new OS DC:
adprep.exe /domainprep

# Verify schema version
Get-ADObject (Get-ADRootDSE).schemaNamingContext -Property objectVersion |
  Select-Object objectVersion
```

Schema version reference: Server 2016 = 87, Server 2019 = 88, Server 2022 = 88, Server 2025 = 91.

---

## FSMO Role Management

```powershell
# Show current FSMO role holders
netdom query fsmo

# Transfer FSMO roles (preferred — run on the target DC)
Move-ADDirectoryServerOperationMasterRole -Identity "DC02" -OperationMasterRole `
  PDCEmulator, RIDMaster, InfrastructureMaster, SchemaMaster, DomainNamingMaster

# Seize FSMO roles (only if they can't be transferred and the old DC is permanently offline)
# WARNING: never reconnect the old DC with its old roles. Rebuild it or forcibly demote it,
# and clean up its metadata.
# https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/transfer-or-seize-operation-master-roles-in-ad-ds
# Seize only the roles the failed DC held. These are ntdsutil prompts, not a script.
ntdsutil
  roles
  connections
    connect to server DC02
    quit
  seize PDC
  seize RID master
  quit
quit
```

---

## DC Decommission Procedure

1. Confirm target DC is not holding any FSMO roles (transfer first if it is).
2. Confirm DNS and SYSVOL are healthy on remaining DCs.
3. Demote the DC gracefully:

```powershell
# Graceful demotion via PowerShell (preferred)
Uninstall-ADDSDomainController `
  -DemoteOperationMasterRole:$true `
  -RemoveDnsDelegation:$true `
  -Credential (Get-Credential)
```

4. If the DC is offline and cannot be demoted, clean up AD metadata:

Confirm the DC is permanently offline, then follow Microsoft's [metadata cleanup steps](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/deploy/ad-ds-metadata-cleanup). Check the server name carefully: removing the wrong DC can break replication.

5. Remove the associated DNS records and computer account from AD after demotion.

---

## AD Recycle Bin

Enable once per forest; requires DFL 2008 R2 or higher. Cannot be disabled after enabling.

```powershell
# Enable AD Recycle Bin
Enable-ADOptionalFeature 'Recycle Bin Feature' `
  -Scope ForestOrConfigurationSet `
  -Target "example.com"

# Find the deleted object and confirm its GUID, then restore only that one
Get-ADObject -Filter {DisplayName -eq "John Smith" -and isDeleted -eq $true} -IncludeDeletedObjects
Restore-ADObject -Identity <ObjectGUID>
```

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Active Directory — Procedures](../procedures/)
- [Active Directory — Health Checks](../health-checks/)
- [Active Directory — Deploy](../../deploy/)
