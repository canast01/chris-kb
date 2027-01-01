---
tags:
  - vmware
  - architecture
description: "How ESXi, vCenter, PowerCLI and other tools talk to each other: ports, APIs, and what works when vCenter is down."
---
# Compute — Interaction Map

<div class="kb-summary">
How the hosts, vCenter and your tools talk to each other.

*Applies to: vSphere 8. In VCF 9, some names have changed*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
t: "PowerCLI, backup,\nmonitoring"
c: "vSphere Client\n(browser)"
v: "vCenter"
h: "ESXi hosts"
m: "VMs"
t -> v: "443"
c -> v: "443"
v -> h: "443, 902"
h -> v: "UDP 902:\nI'm alive"
h -> m: "runs"
```

## Who Talks to Whom

| From | To | Port | For |
|---|---|---|---|
| Browser, PowerCLI, tools | vCenter | TCP 443 | Everything |
| vCenter | Hosts | TCP 443 and 902 | Give orders, read data |
| Hosts | vCenter | **UDP 902** | "I'm alive", every 10 seconds |
| Browser, PowerCLI | One host | TCP 443 | Only when vCenter is down |

Does vCenter hear nothing for 60 seconds? Then the host is *Not Responding*, **although its VMs may be fine**. A firewall that blocks UDP 902 is a common cause ([KB 318647](https://knowledge.broadcom.com/external/article/318647)).

The full list: [vCenter ports](../../virtualization/vmware/products/vcenter/architecture/ports.md).

## Two APIs

vCenter has two, and both are in use:

| API | Address | Used by |
|---|---|---|
| Web Services (SOAP) | `https://<vcenter>/sdk` | PowerCLI, pyVmomi, most backup products |
| Automation (REST) | `https://<vcenter>/api` | New tools and scripts |

Hosts have only the first one: `https://<host>/sdk`. So a script for the REST API can't work with a single host.

## Rules

- **Work through vCenter,** not on the host. vCenter doesn't always notice direct changes at once
- Each tool gets **its own account** with only the rights that it needs
- **Never switch off the certificate check.** Give the tool the CA certificate instead

## See also

- [Management map](management.md)
- [PowerCLI cheat sheet](../cheat-sheets/powercli.md)
- [vCenter architecture](../../virtualization/vmware/products/vcenter/architecture/index.md)
