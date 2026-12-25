---
tags:
  - servicenow
  - lifecycle
description: "Environment readiness: capacity, network, names, time, certificates, monitoring, backup and ownership, with read-only checks before a new system is built."
---
# Environment Readiness Checklist

<div class="kb-summary">
Before you build a new system: is there room, network, sign-in, backup, and somebody who is responsible for it?

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

c: "Capacity"
n: "Network\nand names"
s: "Security"
o: "Monitoring\nand backup"
w: "Owner"
g: "Ready to build"

c -> n -> s -> o -> w -> g
```

All commands here only read.

## Capacity

- [ ] Enough CPU, memory and storage, **even if one host fails**
- [ ] Growth for the next year included
- [ ] Licenses are there: operating system, database, backup, monitoring

```powershell
# vSphere: room in the cluster and on the datastores
Get-Cluster <cluster> | Get-VMHost | Select-Object Name, ConnectionState, @{N='CPU %'; E={[math]::Round(100*$_.CpuUsageMhz/$_.CpuTotalMhz)}}, @{N='RAM %'; E={[math]::Round(100*$_.MemoryUsageGB/$_.MemoryTotalGB)}}
Get-Datastore | Select-Object Name, @{N='Free %'; E={[math]::Round(100*$_.FreeSpaceGB/$_.CapacityGB)}}
```

With four hosts, each may be used up to 75 % at most, so that three can carry everything.

## Network and names

- [ ] VLAN is there on **all** hosts, not only on one
- [ ] Address is reserved in the address management
- [ ] Name follows the rules and is in DNS, in both directions
- [ ] Firewall rules are requested. That often takes longest

```bash
dig +short app01.example.com          # name to address
dig +short -x 10.20.30.41             # address to name
nc -zv -w 5 db01.example.com 5432     # from a server in the same network
chronyc sources                       # * is the time source in use
```

**A ping without an answer doesn't mean the address is free.** Many devices don't answer. Only the address management counts.

## Security

- [ ] Which data is processed, and which protection does it need?
- [ ] Sign-in through the directory, administrators in their own group
- [ ] Local administrator's password is in the vault
- [ ] Base image is up to date
- [ ] Protection against malware is planned
- [ ] Certificate is requested, and renewal is **automatic**

## Monitoring and backup

- [ ] Monitoring reaches the network of the new server
- [ ] It's clear who gets alerts, and what has to be done then
- [ ] Backup: how much data may be lost (RPO), how long may a restore take (RTO)? The department decides that
- [ ] Backup has enough room and time in the night
- [ ] Logs go to a central place

## Responsibility

- [ ] Technical and business owner, both by name
- [ ] Who installs updates, and when?
- [ ] End date, if it's only for a project
- [ ] Entry in ServiceNow is prepared

**Without an owner, don't build.** Such servers stay forever, and nobody dares to switch them off.

## Result

| Area | Ready | Open, until when | By |
|---|---|---|---|
| Capacity | | | |
| Network and names | | | |
| Security | | | |
| Monitoring and backup | | | |
| Responsibility | | | |

## Sources

- [chronyc](https://chrony-project.org/documentation.html)
- [PowerCLI: Get-VMHost](https://developer.broadcom.com/powercli/latest/vmware.vimautomation.core/commands/get-vmhost)

## See also

- [System Onboarding Procedure](../system-onboarding/index.md)
- [Asset Ownership and Accountability](../../asset-inventory/ownership/index.md)
