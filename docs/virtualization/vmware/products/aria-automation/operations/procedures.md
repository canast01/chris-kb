---
description: "Aria Automation procedures: shutdown and startup order, restart, scale out, log forwarding, proxy and NTP, from Broadcom's 8.18 documentation."
tags:
  - aria-automation
  - operations
  - vmware

---
# Aria Automation — Procedures

<div class="kb-summary">
Procedures for VMware Aria Automation 8.18 from Broadcom's guide: shutting down and starting the cluster in the right order, restarting services, scaling from one to three nodes, forwarding logs, and setting the proxy and NTP.

*Applies to: VMware Aria Automation 8.18 (8.18.0 and 8.18.1)*
</div>

## Before you begin

<!-- b1-aau -->
Facts come from Broadcom's **VMware Aria Automation 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-automation/vmware-aria-automation-8-18.pdf)). Nothing was run on a real system. Run shell commands over SSH or the VM console as root. Broadcom says to avoid `vracli reset vidm`: it resets
Workspace ONE Access settings and breaks the link between users and their resources.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "deploy.sh --shutdown"
n_b: "Power off\nappliances"
n_c: "Start vIDM and\nload balancers"
n_d: "Power on, run\ndeploy.sh"
n_e: "Check pods"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

**Shut down**

1. On any appliance, stop services on all nodes: `/opt/scripts/deploy.sh --shutdown`.
2. Shut down the appliances.

**Start**

1. Make sure load balancers and Workspace ONE Access are running first. Lifecycle can start at any time.
2. Power on all Aria Automation appliances and wait for them.
3. On any appliance, run `/opt/scripts/deploy.sh` to start services on all nodes.
4. Check with `kubectl get pods --all-namespaces` (or `kubectl -n prelude get pods`) until every service is Running or
   Completed.

**Restart**

Shut down and start as above, from any appliance.

**Scale out from one to three nodes**

Use Aria Suite Lifecycle, following "Scale out VMware Aria Automation from one to three nodes" in the guide.

**Forward logs**

`vracli vrli set https://<fqdn>:9543` sends logs to Aria Operations for Logs; `vracli remote-syslog set` sends them to
a syslog server.

**Proxy and NTP**

`vracli proxy show` and `vracli proxy set` manage the internet proxy; `vracli ntp status` shows time settings.

## Verify

- All pods Running or Completed after each change

---

## See also

- [Aria Automation — Health Checks](../health-checks/)
- [Aria Automation — Common Issues](../../troubleshooting/common-issues/)
- [Aria Automation — CLI Reference](../cli-reference/)
