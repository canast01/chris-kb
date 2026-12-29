---
tags:
  - operations
  - security
description: "A daily and weekly check for Venafi: servers, certificates with errors, certificates that end soon, backups, tokens and unassigned certificates."
---
# Venafi — Health Checks

<div class="kb-summary">
What to check in Venafi each day, week and month.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: right
s: "Servers run"
e: "No errors"
x: "Nothing ends\nsoon"
b: "Backup worked"
s -> e -> x -> b
```

!!! note "What was checked"
    The facts come from the [vendor's documentation for version 26.2](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php), read in December 2026. **Nothing was run on a real Venafi server.** Menus can differ in your version.

    Venafi Trust Protection Platform is now called **Trust Protection Foundation**, from Palo Alto Networks. The part for certificates is called **Certificate Manager, Self-Hosted**.

## Before you begin

- **Access:** a user with *View* and *Read*. For the system status, also on the root of the Platforms tree
- **Changes:** these checks only read
- **Names:** replace anything in `<angle_brackets>` with your own value

## Run This Routine

Do it every morning, in this order:

1. Open the **System Status** dashboard. Every server must be up. It's updated every 5 minutes, and shows a server as down after 6 minutes.
2. In **Inventory > Certificates**, set the filter *Status* to **In Error**. The list should be empty.
3. Look at the certificates that end in the next 30 days. **Each one needs an owner and a plan.**
4. Look for requests that wait for an approval.
5. Check that last night's database backup worked.

On a Venafi server, in PowerShell:

```powershell
# Old versions say "Venafi", new versions can say "Palo Alto Networks"
Get-Service | Where-Object DisplayName -match 'Venafi|Palo Alto Networks|Trust Protection' |
  Format-Table Name, DisplayName, Status, StartType

# IIS must run too
Get-Service W3SVC

# Can this server reach the database?
Test-NetConnection "<sql_server>" -Port 1433

# Disk space
Get-PSDrive C | Select-Object Used, Free
```

With monitoring, use the [API check](../cli-reference/index.md#check-the-servers-with-the-api) and the [expiry report](../scripts/index.md#expiry-report). **Send an alert if a check can't run**, and not only if it finds something.

## What the Results Mean

| You see | It means | Do this |
|---|---|---|
| A server is down | No contact for 6 minutes | Check the server, its services and the database |
| IIS shows *Unknown* | The main service on that server is down, so nobody checks IIS | Start the main service first |
| A server that you removed is still there | Its entry still exists | Delete it in the Platforms tree |
| Failed validation | The real server has another certificate | See [the results](../../troubleshooting/known-issues.md#validation-results) |
| No new events | The log service may be down | At least one server must run *Logging* |

## Every Week

- Certificates without an owner: filter by the risk **No Owner Assigned**
- Certificates that should be installed automatically, but have nowhere to go: **No Provisioning Targets**
- Weak keys, and certificates from a CA that you don't allow
- Certificates of type *Unassigned*. **They give no warning before they end**
- Did all discovery jobs finish?
- The database team rebuilds the indexes. The vendor asks for this once a week

## Every Month

- Test a [restore](../backup-restore/index.md#test-the-restore) of the database **with its key**, in a closed network
- When do tokens of important programs end? By default, an access token works for 90 days, and its grant for one year
- When does the certificate of the Venafi servers themselves end?
- Who is *Master Admin*? See [Access control](../../security/access-control/index.md)
- Is your version [still supported](../install-upgrade/index.md#supported-versions)?

## See also

- [Diagnostics](../../troubleshooting/diagnostics/index.md)
- [Vendor: system status](https://docs.venafi.com/Docs/current/TopNav/Content/Dashboard/c-dashboard-systemstatus-widget.php)
- [Vendor: status and risks](https://docs.venafi.com/Docs/current/TopNav/Content/Certificates/r-cert-statuses-explained.php)
