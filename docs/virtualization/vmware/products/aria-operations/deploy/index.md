---
description: "Deploying Aria Operations 8.18: OVF deployment, Express or New Installation, adding nodes, cloud proxies and first adapter, from Broadcom's documentation."
tags:
  - aria-operations
  - deployment
  - vmware
search:
  boost: 1.5

---
# Aria Operations — Deploy

<div class="kb-summary">
Deploying VMware Aria Operations 8.18 following Broadcom's guide: deploy the OVF to vCenter, run Express or New Installation from the primary node, add data nodes and cloud proxies, then connect vCenter.

*Applies to: VMware Aria Operations 8.18 (up to 8.18.8)*
</div>

## Before you begin

<!-- b1-aop -->
Facts come from Broadcom's **VMware Aria Operations 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations/vmware-aria-operations-8-18.pdf)). Nothing was run on a real system.

- Size the cluster with the Sizing Guidelines (KB 2093783).
- Give every node a static IP address and a resolvable host name.
- Check the media's checksum after download, as the hardening chapter asks.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Deploy OVF\nin vCenter"
n_b: "Express or\nNew Installation"
n_c: "Add data nodes"
n_d: "Add cloud proxies"
n_e: "Add vCenter\naccount"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

## Steps

1. In the vSphere Client, **Deploy OVF Template** with the Aria Operations OVA and choose the node size.
2. Power on the VM and open `https://<node>` (or `https://<node>/admin`).
3. Choose **Express Installation** (quickest) or **New Installation** (lets you choose the certificate, deployment settings and nodes; Express skips these) for the
   first node. Use **Expand an Existing Installation** on each extra node.
4. Start the cluster from the admin interface.
5. Deploy cloud proxies and register them under **Administration > Cloud Proxies**.
6. Add a vCenter account under **Administration > Integrations > Accounts**.

## Verify

- The cluster shows online in the admin interface, and vCenter objects appear in the inventory

---

## See also

- [Aria Operations — How It Works](../architecture/how-it-works/)
- [Aria Operations Health Checks](../operations/health-checks/)
- [Aria Operations Common Issues](../troubleshooting/common-issues/)
