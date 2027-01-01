---
description: "Aria Operations for Logs hardening: root account, network placement, ports, patches, session timeout and FIPS, from Broadcom's 8.18 documentation."
tags:
  - aria-logs
  - security
  - vmware

---
# Aria Operations for Logs — Hardening

<div class="kb-summary">
Hardening VMware Aria Operations for Logs 8.18 following Broadcom's security considerations: protect the root account, place nodes on a firewalled management network, open only the required ports, patch, and keep session timeouts.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Before you begin

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Protect root"
n_b: "Management\nnetwork + firewall"
n_c: "Only required\nports"
n_d: "Patch"
n_e: "Session timeout"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

## Checklist

1. Set a strong root password at deployment; SSH stays off until it's set. Protect root: it can reach every security
   setting.
2. Put the nodes on a management network segment behind a firewall.
3. Open only the [required ports](../architecture/ports.md); open the inter-node ports only on the primary node, from the
   workers.
4. Apply maintenance releases, which carry security fixes for the Photon OS appliance.
5. Keep the web session timeout (30 minutes by default, in **Configuration > General**). Don't set it to -1, which turns
   it off.
6. Use TLS for ingestion, and consider [FIPS mode](encryption.md).
7. Give access through [roles and data sets](access-control.md).

---

## See also

- [Aria Ops for Logs — Access Control](../access-control/)
- [Aria Ops for Logs — Authentication](../authentication/)
- [Aria Operations for Logs — Health Checks](../../operations/health-checks/)
