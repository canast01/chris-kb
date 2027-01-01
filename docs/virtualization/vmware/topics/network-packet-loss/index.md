---
tags:
  - vmware
description: "Find lost packets on ESXi: small and large ping, network card counters, MTU, VLAN and cable checks, with commands that only read."
---
# Network Packet Loss Validation

<div class="kb-summary">
vMotion is slow, vSAN shows a network error, or VMs lose their connection.

*Applies to: vSphere 7, 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Small ping OK?"
n: "Check VLAN,\ncable and port"
b: "Large ping OK?"
m: "MTU isn't the same\non the whole path"
c: "Look for errors on\nnetwork cards"
a -> n: "no"
a -> b: "yes"
b -> m: "no"
b -> c: "yes"
```

## 1. Small ping, then large ping

```bash
esxcli network ip interface ipv4 get              # find the right vmk
vmkping -I vmk2 <address of the other host>
vmkping -I vmk2 -d -s 8972 <address of the other host>   # MTU 9000
vmkping -I vmk2 -d -s 1472 <address of the other host>   # MTU 1500
```

`-d` forbids splitting the packet. The size is the **MTU minus 28**.

For NSX, test the tunnel network: `vmkping -S vxlan -I vmk10 -d -s 1572 <tunnel address of the other host>` for an MTU of 1600.

| Result | Meaning |
|---|---|
| Small one fails | VLAN, cable, address or firewall |
| Only the large one fails | The MTU is too small **somewhere**: adapter, virtual switch, or a physical switch |
| Some packets are lost | Cable, module or an overloaded port |

## 2. Counters of the network cards

```bash
esxcli network nic list
esxcli network nic stats get -n vmnic0
```

Run it twice, a minute apart. **Only numbers that grow matter.**

| Counter | Look at |
|---|---|
| CRC errors | Cable, optical module, switch port |
| Receive errors, missed | Driver, firmware, too much traffic |
| Dropped | Too much traffic, or a VM that can't keep up |

## 3. Which VM or uplink?

`esxtop`, then `n`: the columns `%DRPTX` and `%DRPRX` should be 0. If only one VM has losses, look inside this VM: number of processors, VMXNET3 driver, receive buffers.

## 4. All hosts at once

```powershell
Get-VMHost | Get-VMHostNetworkAdapter -Physical |
  Select-Object VMHost, Name, BitRatePerSec, FullDuplex | Sort-Object VMHost, Name

Get-VMHost | Get-VMHostNetworkAdapter -VMKernel |
  Select-Object VMHost, Name, IP, Mtu, VMotionEnabled, VsanTrafficEnabled
```

Speed 0 means: no link. Look for a host that is different from the others.

## Repair

- [ ] Same MTU on adapter, virtual switch and **each** physical switch
- [ ] VLAN allowed on **all** uplinks, not only on the first one
- [ ] Switch ports to hosts are set as *edge* ports (PortFast)
- [ ] Replace cable or module if CRC errors grow
- [ ] Driver and firmware fit the [Compatibility Guide](https://compatibilityguide.broadcom.com/)

**One uplink bad?** Take only this one out of use, and test again. Be sure that the other one works first.

## See also

- [DRS and vMotion](../drs-vmotion-behavior/index.md)
- [Storage latency](../storage-latency-troubleshooting/index.md)
