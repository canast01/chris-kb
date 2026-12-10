---
description: "vSphere Supervisor integrations: NSX, Avi, HAProxy, storage policies, content libraries, Velero, Tanzu Mission Control and external identity providers, from Broadcom's documentation."
tags:
  - architecture
  - tanzu
  - vmware

---
# Tanzu — Integrations

<div class="kb-summary">
What vSphere Supervisor integrates with: NSX, Avi Load Balancer or HAProxy for networking, vSAN and storage policies for volumes, content libraries for Kubernetes release images, Velero for backups, Tanzu Mission Control, and external identity providers.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Integrations

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    S["Supervisor"] --> N["NSX, Avi, HAProxy"]
    S --> ST["Storage policies"]
    S --> CL["Content libraries<br/>(VKr images)"]
    S --> V["Velero"]
    S --> T["Tanzu Mission Control"]
```

| Integration | Use |
|---|---|
| NSX, Avi Load Balancer, HAProxy | Networking and load balancing |
| vSphere storage policies | Storage classes for control plane, pods and persistent volumes |
| Content libraries | Kubernetes release (VKr, formerly TKr) images; list them with `kubectl get tkr` |
| Velero | Back up vSphere Pods (Velero Plugin for vSphere) and VKS cluster workloads |
| Tanzu Mission Control | Manage VKS clusters; some newer ClusterClasses aren't supported there yet |
| External identity provider | Sign-in to VKS clusters with the Tanzu CLI |

---

## See also

- [Tanzu — How It Works](../how-it-works/)
- [Tanzu — Deploy](../../deploy/)
