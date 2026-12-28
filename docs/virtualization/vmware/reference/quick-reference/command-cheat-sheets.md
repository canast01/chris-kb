---
tags:
  - reference
  - vmware
  - esxi
description: "Read-only ESXi, vSAN and network commands for a quick check, and the few that change something."
---
# Command Cheat Sheet

<div class="kb-summary">
The ESXi commands you need most. Everything here only reads, except the last section.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: right

a: "Host:\nversion, state"
b: "Network:\ncards, ping"
c: "Storage and vSAN:\npaths, health"
d: "Logs:\nfirst error"

a -> b -> c -> d
```

## Host

```bash
vmware -vl                          # version and build
uptime
esxcli hardware platform get        # model and serial number
esxcli system maintenanceMode get
esxcli system ntp get
esxcli software vib list            # installed packages
```

## Network

```bash
esxcli network nic list             # network cards, link and MTU
esxcli network ip interface ipv4 get
esxcli network vswitch standard list
esxcli network vswitch dvs vmware list
esxcli network ip connection list
```

Test a path. `-d` means "don't split the packet":

```bash
vmkping -I vmk1 <ip>                # small packet
vmkping -I vmk1 -d -s 1472 <ip>     # MTU 1500
vmkping -I vmk1 -d -s 8972 <ip>     # MTU 9000
```

vMotion may use its own network stack. Then add `-S vmotion`. NSX tunnels need `-S vxlan` and `-s 1572`.

## Storage

```bash
esxcli storage filesystem list      # datastores and free space
esxcli storage core adapter list
esxcli storage core path list
esxcli storage core device list
```

## vSAN

```bash
esxcli vsan cluster get
esxcli vsan health cluster list
esxcli vsan debug object health summary get
esxcli vsan debug resync summary get
esxcli vsan storage list
```

## Logs

```bash
tail -50 /var/run/log/vmkernel.log  # storage, network, hardware
tail -50 /var/run/log/hostd.log     # the host and its VMs
tail -50 /var/run/log/vpxa.log      # the link to vCenter
```

## Commands that change something

!!! danger "Not `services.sh restart`"
    It restarts all services, also those for storage and network. Broadcom warns against it on hosts with vSAN, NSX, LACP or shared graphics ([KB 320280](https://knowledge.broadcom.com/external/article/320280)).

Only these two, when a host doesn't connect. VMs keep running, but tasks on the host stop:

```bash
/etc/init.d/hostd restart
/etc/init.d/vpxa restart
```

## See also

- [ESXi commands](../../products/esxi/operations/cli-reference.md)
- [vCenter commands](vcenter-commands.md)
- [Logs](logs-quick-reference.md)
