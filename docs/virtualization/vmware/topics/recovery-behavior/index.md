---
tags:
  - vmware
description: "What is normal after a host, storage or network failure in vSphere and vSAN, how long each step takes, and when to get help."
---
# Recovery Behavior Expectations

<div class="kb-summary">
What is normal after a failure, and when to worry.

*Applies to: vSphere and vSAN 7, 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Host fails"
b: "HA notices"
c: "VMs start on\nother hosts"
d: "vSAN waits,\nnormally 60 minutes"
q: "Host is back?"
y: "Copies only\nthe changes"
n: "Builds the missing\ncopies again"
a -> b -> c
a -> d -> q
q -> y: "yes"
q -> n: "no"
```

## A host fails

| When | What |
|---|---|
| After about 15 to 18 seconds | HA decides that the host is dead |
| Then | HA starts the VMs on other hosts, the most important ones first |
| Some minutes later | Systems and applications in the VMs are ready |
| After 60 minutes | If the host is still away, vSAN builds the missing copies |

**Don't change vSAN in the first hour.** The host may come back, and then only the changes are copied.

## A host has lost its network

After about **30 seconds** without contact, and if it can't ping its isolation address, the host calls itself **isolated**. What happens to its VMs is your choice: [Host isolation](../host-isolation-response/index.md).

## Storage is gone

| Message | Meaning | What happens |
|---|---|---|
| **APD**: all paths down | The host doesn't know if the storage comes back | It tries for **140 seconds**. After that VMs keep waiting, other work stops |
| **PDL**: device lost | The array says it's gone for good | The host stops trying |

HA can restart these VMs on another host, if **VM Component Protection** is on. It's in the cluster under *Failures and responses*.

## Look

```powershell
Get-VMHost | Select-Object Name, ConnectionState, PowerState

# VMs that HA has restarted
Get-VIEvent -Start (Get-Date).AddHours(-6) -MaxSamples 5000 |
  Where-Object { $_.GetType().Name -eq 'VmRestartedOnAlternateHostEvent' -or $_.EventTypeId -match 'ha.*restart' } |
  Select-Object CreatedTime, FullFormattedMessage
```

```bash
esxcli vsan debug object health summary get    # vSAN: which objects aren't healthy
esxcli vsan debug resync summary get           # vSAN: how much is left to copy
esxcli storage core path list | grep -c "State: dead"
grep -iE "APD|PDL" /var/log/vobd.log | tail
```

## Get help when

- VMs are still off after 15 minutes
- An object is **inaccessible**. That can mean data is lost, so change nothing
- The host has been away for more than an hour and vSAN **doesn't** start copying
- A **second** host or disk fails while vSAN is copying

**While vSAN is copying:** no other host into maintenance mode, and pull no disk.

Sources: [host failure and isolation](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere-sdks-tools/8-0/web-services-sdk-programming-guide/resource-management/managing-ha-clusters/failure-detection-and-host-network-isolation.html), [isolation times](https://knowledge.broadcom.com/external/article/322784), [APD](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-1/vsphere-storage/managing-esxi-storage-devices/identifying-esxi-storage-connectivity-problems/handling-apd-conditions.html), [vSAN repair time](https://knowledge.broadcom.com/external/article/327031), [HA times in detail](https://www.yellow-bricks.com/2025/03/13/vsphere-ha-restart-times-how-long-does-it-actually-take)

## See also

- [Host isolation](../host-isolation-response/index.md)
- [A VM is gone after a host failure](../scenarios/vm-inaccessible-ha-failover.md)
