---
tags:
  - reference
description: "Which tool manages what in a VMware environment, how to open it, and what to use when vCenter is down."
---
# Management Tools

<div class="kb-summary">
Which tool does what, how to open it, and what still works when another tool is down.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
direction: down

you: "You"
vc: "vCenter\nhosts, VMs, vSAN"
nsx: "NSX Manager\nnetwork, firewall"
aria: "Aria\nmonitoring, logs"
lcm: "VxRail Manager or\nSDDC Manager\nupdates"
host: "ESXi hosts"
bmc: "iDRAC / iLO\nhardware"

you -> vc
you -> nsx
you -> aria
you -> lcm
vc -> host
nsx -> host
lcm -> vc
aria -> vc: reads
you -> bmc: "if nothing else works"
bmc -> host
```

## Which tool for what?

| Tool | Use it for | Open it |
|---|---|---|
| [vCenter](../../products/vcenter/index.md) (vSphere Client) | Hosts, VMs, clusters, vSAN | `https://<vcenter>/ui` |
| vCenter management page | vCenter's backup, services, disks, updates | `https://<vcenter>:5480`, as `root` |
| ESXi host client | One host, when vCenter is down | `https://<host>/ui` |
| [NSX Manager](../../products/nsx/index.md) | Segments, gateways, firewall | `https://<nsx-manager>` |
| [Aria Operations](../../products/aria-operations/index.md) | Performance, capacity, alerts | `https://<aria-operations>` |
| [Aria Operations for Logs](../../products/aria-operations-for-logs/index.md) | Search all logs in one place | `https://<logs-server>` |
| [Aria Operations for Networks](../../products/aria-operations-for-networks/index.md) | Network flows, firewall planning | `https://<networks-server>` |
| [Aria Automation](../../products/aria-automation/index.md) | Self-service and automation | `https://<automation-server>` |
| [Aria Suite Lifecycle](../../products/aria-suite-lifecycle/index.md) | Updates of the Aria products | `https://<lifecycle-server>` |
| [VxRail](../../products/vxrail/index.md) | Updates and hardware of VxRail clusters | In the vSphere Client |
| SDDC Manager | Updates of [Cloud Foundation](../../products/vmware-cloud-foundation/index.md) | `https://<sddc-manager>` |
| [PowerCLI](../../products/powercli/index.md) | Reports and repeated work | PowerShell |
| iDRAC, iLO or similar | Power, console, hardware log | Its own address |

## Your list

Fill this in, and keep a **copy that you can read when vCenter and the wiki are down**.

| Tool | Address | Version | Owner | Where does it run? | Last backup test |
|---|---|---|---|---|---|
| vCenter | | | | | |
| NSX Manager | | | | | |
| | | | | | |

**Don't write passwords here.** Write down the name of the entry in your password vault.

## Rules for access

- Use personal accounts with multi-factor login, not `root` or `administrator@vsphere.local`
- Keep the emergency accounts in the vault. Test them, and note each use
- Management pages belong in a separate network, never on the internet
- The hardware consoles need their own network path, or they fail together with the rest

## When something is down

| Down | Use instead |
|---|---|
| vCenter | Host client on each host: [vCenter Outage](../../operations/runbooks/vcenter-outage.md) |
| Login (Active Directory) | `administrator@vsphere.local` from the vault |
| Host network | Hardware console |
| Aria | Alarms and charts in vCenter |

## See also

- [Version inventory](version-inventory.md)
- [Service accounts](service-accounts.md)
- [Certificate inventory](certificate-inventory.md)
