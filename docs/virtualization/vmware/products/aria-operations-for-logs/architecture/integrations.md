---
description: "Aria Operations for Logs integrations: vSphere, Aria Operations, Active Directory, Workspace ONE Access, forwarding, SMTP, webhooks and agents, from Broadcom's 8.18 documentation."
tags:
  - architecture
  - aria-logs
  - vmware

---
# Aria Operations for Logs — Integrations

<div class="kb-summary">
What VMware Aria Operations for Logs 8.18 connects to, from Broadcom's documentation: vSphere (vCenter and ESXi syslog), VMware Aria Operations, Active Directory and Workspace ONE Access, NSX Identity Firewall, log forwarding destinations, SMTP, webhooks and its agents.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Integrations

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_v: "vSphere"
n_l: "Aria Operations\nfor Logs"
n_a: "Agents"
n_o: "Aria Operations\n(alerts, launch in context)"
n_f: "Forwarding\ndestinations"
n_d: "AD / Workspace ONE"
n_v -> n_l
n_a -> n_l
n_l -> n_o
n_l -> n_f
n_d -> n_l
```

| Integration | What it does |
|---|---|
| vSphere | Connects to vCenter, collects vCenter events and configures ESXi hosts to send syslog |
| VMware Aria Operations | Sends alerts to Aria Operations and links between the two products; port 9543 must be open between them |
| Active Directory | User sign-in and AD groups (no child domains) |
| Workspace ONE Access / VMware SSO | Alternative sign-in, including child domains through Workspace ONE |
| Log forwarding | Sends events on to other syslog or Aria Operations for Logs destinations |
| SMTP and webhooks | Email notifications and webhook alerts |
| Agents | Windows and Linux agents send OS events and log files over the Ingestion API |
| NSX Identity Firewall | Supplies login events for identity-based firewall rules |

---

## See also

- [Aria Operations for Logs — How It Works](../how-it-works/)
- [Aria Operations for Logs — Deploy](../../deploy/)
