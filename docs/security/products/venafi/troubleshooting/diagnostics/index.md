---
tags:
  - security
  - troubleshooting
search:
  boost: 1.5
description: "Find the cause of a Venafi problem: check services, database, ports, events and the CA, turn on debug logging, and collect details for support."
---
# Venafi — Diagnostics

<div class="kb-summary">
Find out where the problem is: the server, the database, the CA or the target.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: right
a: "Status of\nthe servers"
b: "Database"
c: "Events of the\ncertificate"
d: "CA or target"
e: "Debug log"
a -> b -> c -> d -> e
```

!!! note "What was checked"
    The facts come from the [vendor's documentation for version 26.2](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php), read in December 2026. **Nothing was run on a real Venafi server.** Menus can differ in your version.

    Venafi Trust Protection Platform is now called **Trust Protection Foundation**, from Palo Alto Networks. The part for certificates is called **Certificate Manager, Self-Hosted**.

## Before you begin

- **Access:** administrator on the Venafi servers, and *Read* on the certificate
- **Changes:** steps 1 to 4 only read. Debug logging writes a lot into the database
- **Names:** replace anything in `<angle_brackets>` with your own value

## Step 1: Are the Servers Up?

Open the **System Status** dashboard. Then, on a server that has a problem:

```powershell
# Old versions say "Venafi", new versions can say "Palo Alto Networks"
Get-Service | Where-Object DisplayName -match 'Venafi|Palo Alto Networks|Trust Protection' |
  Format-Table Name, DisplayName, Status

Get-Service W3SVC

# Errors of the last day
Get-WinEvent -FilterHashtable @{ LogName = 'Application'; Level = 1,2; StartTime = (Get-Date).AddDays(-1) } |
  Where-Object ProviderName -match 'Venafi|Trust Protection|MSSQL|\.NET|ASP' |
  Select-Object -First 30 TimeCreated, ProviderName, Message | Format-List
```

Start and stop the services in the **Configuration Console > Product**. If a service stops again, find out why first.

## Step 2: Does the Database Answer?

```powershell
Test-NetConnection "<sql_server>" -Port 1433
```

`TcpTestSucceeded` must be `True`. This only tests the network. For more, ask the database team: is the disk full, are there locks, does *Always On* sync?

## Step 3: What Happened to This Certificate?

1. Open the certificate, and read the red banner and the [stage number](../known-issues.md#stages).
2. Read its log. **The first error is mostly the real one.**
3. Which server did the work? It isn't always the one that you're signed in to.
4. In the Configuration Console, the **Event Viewer** shows the events of the last 7 days.

## Step 4: Can It Reach the CA and the Target?

Run this on the server that did the work:

```powershell
# Microsoft CA
Test-NetConnection "<ca_server>" -Port 135
certutil -ping -config "<ca_server>\<ca_name>"

# Another CA, or a load balancer
Test-NetConnection "<host>" -Port 443

# Linux
Test-NetConnection "<host>" -Port 22

# Windows, with WinRM and TLS
Test-NetConnection "<host>" -Port 5986
```

From a Linux computer, look at what a server really shows:

```bash
openssl s_client -connect <server>:443 -servername <server> -showcerts </dev/null
```

## Step 5: Turn On Debug Logging

!!! warning "Only for a short time"
    It writes a lot into the database. Turn it off as soon as you have the error.

1. In the **Policy Tree**, change to the **Platforms** tree, and open the server.
2. Tick **Log Debug**, and save.
3. Do what fails again, and note the exact time.
4. **Clear *Log Debug* again.**

## Collect Details for Support

- The exact error, the stage number, the time and time zone
- The version from the *System Status*
- What changed before it started
- The events of this certificate, as CSV. In the **Logging** tree, open the *Default SQL Channel*, and use *Export*
- Files in `C:\Program Files\Venafi\Logs` from the time of the error

Support may ask for the *Venafi Support Console*. It's a tool that comes with the installer and records errors inside a program.

**[Check everything for secrets](../escalation/index.md#check-for-secrets-first) before you send it.**

## Verify

- *Log Debug* is off again on all servers
- What failed now works, two times in a row

## See also

- [Common issues](../common-issues/index.md)
- [Escalation](../escalation/index.md)
- [Vendor article: debug logging](https://community.cyberark.com/s/article/How-to--Enable-Debug-logging-on-Venafi-Trust-Protection-Platform)
- [Vendor: events in the console](https://docs.venafi.com/Docs/current/TopNav/Content/Configuration/r-vcc-event-viewer-node.php)
- [Vendor: support tool](https://docs.venafi.com/Docs/current/TopNav/Content/Install/c-support-center-install.php)
