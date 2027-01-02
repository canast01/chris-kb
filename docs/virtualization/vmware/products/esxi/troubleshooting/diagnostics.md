---
tags:
  - esxi
  - troubleshooting
  - vmware
  - vsphere-8
description: "An ESXi host has a problem? Check the logs, storage paths, network, speed and the connection to vCenter, in this order."
---
# ESXi — Diagnostics

<div class="kb-summary">
A host is slow, or not connected? Five checks, in this order.

*Applies to: ESX 9.x and ESXi 8.0 U3*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. Logs"
b: "2. Storage paths"
c: "3. Network"
d: "4. Speed: esxtop"
e: "5. Connection\nto vCenter"
a -> b -> c -> d -> e
```
## Before you begin

- **Access:** the vSphere Client. For the commands, SSH to the host, switched on only for this
- **Ask:** is it one VM, one datastore, one host or all hosts? Since when?
- **Safe steps:** everything only reads, unless it says something else

!!! danger "Don't restart the host to try it out"
    All its VMs stop. After a restart, some logs can be gone too. First move the VMs away, if that still works.

## 1. Logs

```bash
tail -200 /var/log/vmkernel.log     # storage, network, hardware
tail -200 /var/log/hostd.log        # starting VMs, snapshots
tail -200 /var/log/vpxa.log         # connection to vCenter
tail -200 /var/log/fdm.log          # vSphere HA
# Are the logs saved on a real disk?
esxcli system syslog config get
```

The logs use **UTC**, not your local time.

## 2. Storage Paths

```bash
# Nothing in the answer is good
esxcli storage core path list | grep -i "state: dead"
esxcli storage core adapter list
# Is each datastore there, and how full?
esxcli storage filesystem list
```

- **All paths of one disk are dead:** look at the array, the zoning or the network
- **Dead paths on one adapter only:** its cable, its port or the switch
- Words in `vmkernel.log`: **APD** means that the disk doesn't answer now. **PDL** means that the array says it's gone

## 3. Network

```bash
esxcli network nic list                      # Link Up, right speed?
esxcli network nic stats get -n vmnic0       # do errors grow?
esxcli network ip interface ipv4 get         # which vmk has which address?
vmkping -I vmk1 <address-of-another-host>
# Only if you use MTU 9000: does the whole way have it?
vmkping -I vmk1 -d -s 8972 <address-of-another-host>
```

## 4. Speed

Start `esxtop`. Change the view with `c` CPU, `m` memory, `u` disks, `n` network.

| Value | Look closer when | Often the reason |
|---|---|---|
| `%RDY` | over 10 for each vCPU | too many vCPUs on the host |
| `MCTLSZ`, `SWCUR` | not 0 | too little memory, now or earlier |
| `DAVG` | stays over 25 ms | array or SAN |
| `KAVG` | stays over 2 ms | a queue in the host |
| `%DRPRX` | not 0 | the VM is too busy to take the packets |

These are rules of thumb. Compare them with a good day. For support: `esxtop -b -d 5 -n 60 > /vmfs/volumes/<datastore>/esxtop.csv`.

## 5. Not Connected to vCenter

```bash
/etc/init.d/hostd status
/etc/init.d/vpxa status
nc -z <vcenter> 443
esxcli system time get
```

**The VMs usually go on running.** So there's time to look first.

**Changes something:** restart only these two services.

```bash
/etc/init.d/hostd restart
/etc/init.d/vpxa restart
```

!!! danger "Not without a look at what is running"
    - Running tasks, such as a **backup or a snapshot**, can be stopped. It can also slow down the VMs, or the host may need a restart afterwards
    - **Never** use `services.sh restart` with vSAN, NSX, LACP or shared graphics cards. VMs can lose the network
    - The old page called it *safe*. It isn't always. Read [KB 320280](https://knowledge.broadcom.com/external/article/320280) first

## Verify resolution

- The host is *Connected*, without new alarms
- No dead paths, and no new errors in `vmkernel.log`
- What failed before works now
- SSH is switched off again

## See also

- [ESXi — Common Issues](common-issues.md)
- [ESXi — Escalation](escalation.md): what to collect for Broadcom
- [ESXi — Health Checks](../operations/health-checks.md)
