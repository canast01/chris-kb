---
description: "vSphere Supervisor design: zones, host counts, HA and DRS, shared storage, control plane sizes and production cluster settings, from Broadcom's documentation."
tags:
  - architecture
  - tanzu
  - vmware

---
# Tanzu — Design Standards

<div class="kb-summary">
Design standards for vSphere Supervisor from Broadcom's guide: one-zone or three-zone Supervisors, at least three hosts (four with vSAN) for production, vSphere HA and fully automated DRS, shared storage, and control plane sizes from Tiny to Large that can only be scaled up.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Zones

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system.

```mermaid
flowchart LR
    Z1["One zone:<br/>1 vSphere cluster"] --> H["Host-level HA"]
    Z3["Three zones:<br/>3 vSphere clusters"] --> C["Cluster-level HA"]
```

- A Supervisor runs on one vSphere cluster or on three, each mapped to a vSphere Zone. A one-zone Supervisor can't be
  expanded to three zones later.

## Cluster Requirements

| Item | Requirement |
|---|---|
| Hosts (test) | At least 1; at least 2 with vSAN |
| Hosts (production) | At least 3; at least 4 with vSAN |
| Storage | Shared storage such as vSAN |
| Availability | vSphere HA on; DRS fully automated |

## Control Plane Size

| Size | CPUs | Memory | Storage |
|---|---|---|---|
| Tiny | 2 | 8 GB | 32 GB |
| Small | 4 | 16 GB | 32 GB |
| Medium | 8 | 16 GB | 32 GB |
| Large | 16 | 32 GB | 32 GB |

You can scale the control plane up but never down. Production VKS clusters need 3 control plane nodes.

---

## See also

- [Tanzu — How It Works](../how-it-works/)
- [Tanzu — Deploy](../../deploy/)
