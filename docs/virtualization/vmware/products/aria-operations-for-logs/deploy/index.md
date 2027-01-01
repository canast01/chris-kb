---
description: "Deploying Aria Operations for Logs 8.18: OVA deployment, sizing, root password, new or joined deployment, workers and the integrated load balancer, from Broadcom's documentation."
tags:
  - aria-logs
  - deployment
  - vmware
search:
  boost: 1.5

---
# Aria Operations for Logs — Deploy

<div class="kb-summary">
Deploying VMware Aria Operations for Logs 8.18: deploy the OVA with a preset size, set the root password, start a new deployment or join an existing one, then add worker nodes and the integrated load balancer.

*Applies to: VMware Aria Operations for Logs 8.18 (8.18.8, November 2026)*
</div>

## Before you begin

<!-- b1-aol -->
Facts come from Broadcom's **VMware Aria Operations for Logs 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-logs/vmware-aria-operations-for-logs-8-18.pdf)). Nothing was run on a real system.

- Choose a size: see [Design Standards](../architecture/design-standards.md). Use Medium or larger for clusters.
- Reserve static IP addresses and DNS names for each node and for the integrated load balancer.
- Open the [required ports](../architecture/ports.md).

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Deploy OVA\n(preset size)"
n_b: "Set root\npassword"
n_c: "Start new deployment\n(primary)"
n_d: "Join workers"
n_e: "Configure ILB"
n_f: "Point sources\nat the ILB"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
n_e -> n_f
```

## Steps

1. Deploy the OVA in vSphere and choose a preset size. Unless you set a root password during deployment, the root
   password is blank and you're asked to change it at the console; SSH stays off until you do.
2. Open the web interface of the first node and choose **Start New Deployment**. It becomes the primary node.
3. For each further node, deploy the OVA and choose **Join Existing Deployment**, giving the primary node's address.
4. In **Management > Cluster**, under **Integrated Load Balancer**, click **New Virtual IP Address** and enter the
   virtual IP.
5. Connect vSphere (**Integration > vSphere**) and other sources, sending them to the ILB address.

## Verify

- **Management > Cluster** lists every node as connected
- Events from the ESXi hosts appear in **Explore Logs**

---

## See also

- [Aria Operations for Logs — How It Works](../architecture/how-it-works/)
- [Aria Operations for Logs — Health Checks](../operations/health-checks/)
- [Aria Operations for Logs — Common Issues](../troubleshooting/common-issues/)
