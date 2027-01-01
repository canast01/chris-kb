---
tags:
  - reference
  - vmware
  - esxi
description: "ESXi shell commands to look at hosts, network, storage and VMs, plus the few that change something."
---
# ESXi Cheat Sheet

<div class="kb-summary">
Commands for the ESXi shell. The tables with "Look" only read. Everything that changes the host is in its own table.

*Applies to: VMware ESXi 8.0*
</div>

## Look: the host

| Command | What it shows |
|---|---|
| `esxcli system version get` | Version and build |
| `esxcli hardware platform get` | Server model and serial number |
| `esxcli system maintenanceMode get` | Is the host in maintenance mode? |
| `esxcli software vib list` | Installed packages |
| `esxcli software profile get` | Image profile |
| `esxtop` | Live load. `c` CPU, `m` memory, `n` network, `u` disk devices, `q` quit |

## Look: network

| Command | What it shows |
|---|---|
| `esxcli network nic list` | Physical network cards: link and speed |
| `esxcli network nic stats get -n vmnic0` | Errors and dropped packets of one card |
| `esxcli network vswitch standard list` | Standard switches |
| `esxcli network ip interface ipv4 get` | VMkernel addresses |
| `esxcli network ip route ipv4 list` | Routes |
| `esxcli network ip dns server list` | DNS servers |
| `vmkping -I vmk0 <gateway>` | Can this VMkernel port reach the gateway? |
| `vmkping -I vmk1 -d -s 8972 <other-host>` | Do large packets (MTU 9000) get through? |

## Look: storage

| Command | What it shows |
|---|---|
| `esxcli storage filesystem list` | Datastores, size and free space |
| `esxcli storage core device list` | Disks and LUNs |
| `esxcli storage core path list` | Paths and their state |
| `esxcli storage nmp device list` | Path policy of each device |
| `esxcli storage core adapter list` | Storage adapters |

## Look: VMs

| Command | What it shows |
|---|---|
| `vim-cmd vmsvc/getallvms` | All VMs on this host, with their number |
| `vim-cmd vmsvc/power.getstate <number>` | On or off |
| `vim-cmd vmsvc/snapshot.get <number>` | Snapshots of a VM |
| `esxcli vm process list` | Running VMs, with their world ID |

## Change something

| Command | What it does | Before you run it |
|---|---|---|
| `esxcli storage core adapter rescan --all` | Looks for new LUNs | Can take a while on hosts with many LUNs |
| `esxcli system maintenanceMode set --enable true` | Starts maintenance mode | Move or stop the VMs first. On vSAN, use the vSphere Client so that you can choose what happens to the data |
| `esxcli system shutdown reboot -r "reason"` | Restarts the host | Only in maintenance mode |
| `vim-cmd vmsvc/power.shutdown <number>` | Shuts down the guest | Needs VMware Tools |
| `/etc/init.d/hostd restart` | Restarts the host agent | The host leaves vCenter for a moment. VMs keep running |

!!! warning "Do VM work in vCenter"
    Power, snapshot and delete commands here don't ask "are you sure?". Use them only if vCenter is down.

## Logs

| File | Use |
|---|---|
| `/var/run/log/vmkernel.log` | Storage, network and drivers |
| `/var/run/log/hostd.log` | Host agent and tasks |
| `/var/run/log/vpxa.log` | Connection to vCenter |
| `/var/run/log/fdm.log` | vSphere HA |

`vm-support` makes a log bundle for Broadcom Support.

## See also

- [Command reference](../../virtualization/vmware/products/esxi/operations/cli-reference.md)
- [Procedures](../../virtualization/vmware/products/esxi/operations/procedures.md)
- [Health checks](../../virtualization/vmware/products/esxi/operations/health-checks.md)
