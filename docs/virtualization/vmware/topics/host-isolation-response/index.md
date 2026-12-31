---
tags:
  - vmware
description: "What vSphere HA does with VMs when a host loses its network but still runs, which setting to choose with vSAN or shared storage, and how to check it."
---
# Host Isolation Response

<div class="kb-summary">
A host has lost its network but still runs. What happens to its VMs?

*Applies to: vSphere 7, 8 and 9*
</div>

## When is a host isolated?

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Host hears no\nother HA host"
b: "Can it ping its\nisolation address?"
n: "Not isolated.\nIt does nothing"
y: "Isolated: it runs\nthe response"
a -> b
b -> n: "yes"
b -> y: "no"
```

The isolation address is normally the **gateway of the management network**. If your gateway doesn't answer ping, set another address.

## Which setting?

| Your storage | Setting | Why |
|---|---|---|
| **vSAN** | **Power off and restart VMs** | An isolated host can't reach its storage either. The VMs can't write any more |
| Storage over the **same network** (NFS, iSCSI) | Power off and restart VMs | Usually the storage is gone too |
| Storage over **Fibre Channel** | Disabled, or *Shut down and restart VMs* | The VM can still write. Often only the management network has failed |

- **Disabled:** the VMs stay where they are. HA doesn't restart them while they run.
- **Shut down** needs VMware Tools. After 300 seconds HA switches the VM off hard.
- The setting also needs **Host Monitoring** to be on.

Broadcom's own pages **don't agree on the default**. Don't trust it, look at your cluster.

## Look and change

vSphere Client: cluster > **Configure > vSphere Availability > Edit > Failures and responses > Response for Host Isolation**.

```powershell
Get-Cluster | Select-Object Name, HAEnabled, HAIsolationResponse

# VMs with their own setting
Get-VM | Where-Object HAIsolationResponse -ne 'AsSpecifiedByCluster' |
  Select-Object Name, HAIsolationResponse
```

```powershell
# vSAN cluster: change it, first only as a test
Set-Cluster -Cluster <cluster> -HAIsolationResponse PowerOff -WhatIf
```

`DoNothing` in PowerCLI is *Disabled* in the vSphere Client.

## With vSAN: set your own addresses

HA talks over the **vSAN network** when vSAN is on. So the ping must test that network too. Under **Advanced Options**:

| Option | Value |
|---|---|
| `das.isolationaddress0` | An address in the vSAN network that always answers |
| `das.isolationaddress1` | A second one. In a stretched cluster: one in each site |
| `das.usedefaultisolationaddress` | `false` |

## Heartbeat over storage

HA also writes a sign of life to **two datastores**. So it can see: *the host is alive, only the network is gone*.

**A vSAN datastore can't be used for this.** With vSAN alone there is no heartbeat over storage. That's normal, and a reason more to set the addresses above.

## Find out what happened

```powershell
Get-VIEvent -Start (Get-Date).AddDays(-1) -MaxSamples 5000 |
  Where-Object FullFormattedMessage -match 'isolat' |
  Select-Object CreatedTime, FullFormattedMessage
```

On the host: `grep -i isolat /var/log/fdm.log`

Sources: [responses to host problems](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-availability/creating-and-using-vsphere-ha-clusters/how-vsphere-ha-works/determining-responses-to-host-issues.html), [datastore heartbeat](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-availability/creating-and-using-vsphere-ha-clusters/how-vsphere-ha-works/datastore-heartbeating.html), [vSAN design guide](https://www.vmware.com/docs/vmware-vsan-design-guide), [Set-Cluster](https://developer.broadcom.com/powercli/latest/vmware.vimautomation.core/commands/set-cluster)

## See also

- [HA admission control](../ha-admission-control/index.md)
- [A VM is gone after a host failure](../scenarios/vm-inaccessible-ha-failover.md)
