---
tags:
  - servicenow
  - asset-management
description: "License management: entitlements against installations, how Microsoft and VMware count cores, collect the numbers with scripts, and prepare for an audit."
---
# Inventory — License Management

<div class="kb-summary">
Compare what you bought with what is installed. Too little is a legal risk, too much is wasted money.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

b: "Bought:\ncontracts, invoices"
i: "Installed:\nscan"
c: "Compare"
m: "Too few:\nbuy or remove"
l: "Too many:\nuse again"

b -> c
i -> c
c -> m
c -> l
```

## What's counted?

| Way | Example | Trap |
|---|---|---|
| Per user | Microsoft 365 | Accounts of people who left |
| Per device | Some desktop programs | Old computers in the cupboard |
| Per core | Windows Server, SQL Server, VMware | **Minimum numbers** |
| Subscription | Adobe, many cloud services | Renews by itself |

**Minimum numbers for cores:**

| Product | At least |
|---|---|
| Windows Server | 8 cores per processor and 16 per server |
| SQL Server, by core | 4 per processor, or 4 per VM |
| VMware vSphere, VCF | 16 per processor |

So a server with 2 processors of 12 cores needs 24 for Windows, but **32** for VMware. Always check the present terms and your own contract, because they change.

*Windows Server Standard* allows two VMs for each full set of licenses for the server. With many VMs, *Datacenter* is cheaper. If VMs move between hosts, **each host** must be licensed for the largest number.

## Collect numbers

**Microsoft 365**

```powershell
Connect-MgGraph -Scopes "Organization.Read.All"
Get-MgSubscribedSku | Select-Object SkuPartNumber, @{N='Bought'; E={$_.PrepaidUnits.Enabled}}, @{N='Used'; E={$_.ConsumedUnits}}
```

**vSphere:** cores as VMware counts them

```powershell
Get-VMHost | ForEach-Object {
  $cpu = $_.ExtensionData.Hardware.CpuInfo
  $perCpu = $cpu.NumCpuCores / $cpu.NumCpuPackages
  [pscustomobject]@{ Host = $_.Name; CPUs = $cpu.NumCpuPackages; CoresPerCPU = $perCpu; Licenses = $cpu.NumCpuPackages * [math]::Max(16, $perCpu) }
}
```

**SQL Server**

```sql
SELECT SERVERPROPERTY('MachineName') AS server, SERVERPROPERTY('Edition') AS edition,
       SERVERPROPERTY('ProductVersion') AS version, cpu_count
FROM sys.dm_os_sys_info;
```

`cpu_count` shows logical processors. With hyper-threading on a physical server, that's twice the cores. *Developer* is free, but not for production.

**Linux:** `rpm -qa` or `dpkg-query -W` list the packages. For Red Hat: `sudo subscription-manager status`.

## In ServiceNow

**Asset** → **Portfolios** → **License Assets** → **New**. In **Rights** goes the number you bought. Connect the [contract](../support-contracts/index.md) and the invoice.

The comparison with the installations is done by *Software Asset Management*, which is a separate product. Without it, a monthly table is enough.

## Every three months

1. Compare bought with installed, for the five most expensive products first.
2. Take licenses from accounts that haven't signed in for 90 days. Ask first.
3. Look at what renews in the next 120 days.

## If an audit is announced

- Tell legal and purchasing **first**. Nobody sends data on their own.
- Read in the contract what the vendor may ask for, and in what time.
- Don't uninstall anything quickly. That shows in the logs and looks bad.
- Let one person speak with the vendor, and write down what was sent.

## Sources

- [License assets](https://www.servicenow.com/docs/r/it-asset-management/asset-management/t_CreatingLicenseAssets.html)
- [Microsoft licensing](https://www.microsoft.com/licensing/guidance/Windows-Server-2025)
- [Microsoft product terms](https://www.microsoft.com/licensing/terms/)

## See also

- [Inventory — Support Contracts](../support-contracts/index.md)
- [Inventory — Asset Tracking](../asset-tracking/index.md)
