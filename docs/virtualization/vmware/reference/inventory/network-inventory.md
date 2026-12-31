---
tags:
  - inventory
  - vmware
  - reference
description: "List vSphere switches, port groups, VLANs and VMkernel adapters with PowerCLI, plus an MTU test and a checklist."
---
# VMware — Network Inventory

<div class="kb-summary">
A template for your switches, port groups and host addresses, and a script that fills it in.

*Applies to: vSphere 8 and 9*
</div>

!!! note "The rows are examples"
    All names, addresses and numbers in the tables are invented. Copy the table and fill in your own. **Don't put real addresses, account names or gaps in your protection on a public page.**

| Port group | Switch | VLAN | MTU | Purpose | Owner |
|---|---|---|---|---|---|
| `pg-mgmt` | `vds-prod-01` | 101 | 1500 | Host management | Network team |
| `pg-vmotion` | `vds-prod-01` | 102 | 9000 | vMotion | Platform team |
| `pg-vsan` | `vds-prod-01` | 103 | 9000 | vSAN | Platform team |
| `pg-app` | `vds-prod-01` | 201 | 1500 | App servers | App team |

NSX makes its own segments, and the hosts get their overlay (TEP) addresses from NSX. **They aren't port groups that you create,** so list them from NSX Manager.

## Fill it with a script

Connect with PowerCLI first. It asks for your password:

```powershell
Connect-VIServer -Server vcenter.example.com
```

A read-only account is enough for this.

```powershell
Get-VDSwitch | Select-Object Name, Version, Mtu, NumUplinkPorts,
  @{N='Hosts';E={($_ | Get-VMHost).Count}} | Export-Csv ./switches.csv -NoTypeInformation

Get-VDPortgroup | Select-Object Name, VDSwitch, VlanConfiguration, NumPorts |
  Export-Csv ./portgroups.csv -NoTypeInformation

Get-VMHostNetworkAdapter -VMKernel | Select-Object VMHost, Name, IP, SubnetMask, Mtu,
  PortGroupName, ManagementTrafficEnabled, VMotionEnabled, VsanTrafficEnabled |
  Export-Csv ./vmkernel.csv -NoTypeInformation
```

## MTU

- A bigger MTU must be the same **everywhere on the path**: host, virtual switch and physical switches
- NSX overlay traffic needs an MTU of **at least 1600**. Broadcom recommends 9000 where the network allows it
- If one part is wrong, small packets work and big ones disappear. vMotion or vSAN then hang

Test from one host to another. This sends one big packet that may not be split:

```bash
vmkping -I vmk1 -d -s 8972 <address_of_the_other_host>    # for MTU 9000
vmkping -I vmk1 -d -s 1472 <address_of_the_other_host>    # for MTU 1500
```

For vMotion with its own network stack, use `vmkping -S vmotion -d -s 8972 <address>`.

## Before you change a network

- [ ] You have exported the switch's configuration
- [ ] You have **another way to the host**, for example iDRAC or iLO, if you touch the management network
- [ ] You test with one host first
- [ ] You know how to go back, and who decides

## Verify

After a change: `vmkping` works between all hosts, vSAN health is green, and a test VM can move and still answers.
