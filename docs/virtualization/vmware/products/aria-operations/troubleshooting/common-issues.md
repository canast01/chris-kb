---
description: "Aria Operations common issues: cloud proxy first boot, offline status, ports, certificates, log space, services and registration keys, from Broadcom's 8.18 cloud proxy troubleshooting."
tags:
  - aria-operations
  - troubleshooting
  - vmware
search:
  boost: 1.5
---
# Aria Operations — Common Issues

<div class="kb-summary">
Common VMware Aria Operations 8.18 problems documented by Broadcom, mostly for cloud proxies: first boot failure, a proxy shown offline because of network proxy settings, closed ports, invalid certificates, a full /storage/log, stopped services or an expired registration key.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system. Most fixes for a proxy that's offline start by setting `connectretry` to 0 in
`/storage/db/vmware-vrops-cprc/configuration/cprc.configuration`, so the proxy retries the connection.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Proxy offline"
n_b: "cprc-cli -s"
n_c: "Network, ports,\ncertificate?"
n_d: "Fix, set\nconnectretry 0"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

| Symptom | Cause | Fix from the guide |
|---|---|---|
| First boot failed (`/var/log/firstboot` has no "Succeeded" file) | Invalid registration key | Redeploy the cloud proxy |
| Proxy offline | Wrong network proxy settings | Shut down the proxy, correct its vApp options in vCenter, start it |
| Proxy offline | Required ports closed | Open the ports in "Configuring Cloud Proxies" |
| Proxy offline | Invalid certificate | Follow KB 83698 |
| Proxy offline | `/storage/log` full | Remove log files (normally they're archived on their own) |
| Proxy offline | `httpd-north`, `haproxy` or `collector` service down | `systemctl status` then `systemctl start` the service |
| Proxy offline | Registration key expired | Redeploy with a new key |
| Customized dashboards or alerts changed after upgrade | Upgrade overwrote out-of-the-box content | Restore from your clone or export |

## Verify resolution

- `cprc-cli -s` shows the proxy connected and it's online under Administration > Cloud Proxies

---

## See also

- [Aria Operations — Diagnostics](../diagnostics/)
- [Aria Operations — Escalation](../escalation/)
- [Aria Operations Health Checks](../../operations/health-checks/)
