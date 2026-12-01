---
tags:
  - vmware
  - srm
  - netapp
  - snapmirror
  - disaster-recovery
  - failover
  - failback
  - runbook
description: "What to check before a DR failover or failback with SRM and NetApp SnapMirror, when to stop, and which steps to follow."
---

# DR Failover: VMware SRM with NetApp SnapMirror

*Applies to: Storage (multi-vendor)*

<div class="kb-summary">
What to check before a DR failover or failback with SRM and NetApp SnapMirror, when to stop, and which steps to follow.
</div>

![DR Failover: VMware SRM with NetApp SnapMirror — Diagram](../../assets/storage-runbooks-dr-failover-vmware-srm-snapmirror-diagram.svg)

## Before You Begin

**Architecture prerequisites:**

| Component | Primary Site | DR Site |
|---|---|---|
| vCenter | vcenter-prod.corp.local | vcenter-dr.corp.local |
| SRM | srm-prod.corp.local (Appliance 9.x+) | srm-dr.corp.local (paired) |
| ONTAP | ontap-primary cluster | ontap-dr cluster |
| SnapMirror | Source SVM: svm_prod | Destination SVM: svm_dr |
| Networking | Production VLANs | DR VLANs (mapped in SRM network mappings) |
| SRM Protection Groups | Configured and tested | — |
| SRM Recovery Plans | At least one full-site plan | — |

**Required credentials for DR execution:**

- vCenter administrator (both sites)
- SRM administrator (both sites)
- ONTAP cluster-admin (both clusters)
- Application owner contacts (see Escalation section)

---

## Pre-Failover Checks

!!! danger "The old steps were removed: they could lose data or fail over the wrong systems"
    The script ran a real failover on the **first** recovery plan it found. If the checks at DR failed, another step resynced the DR copy from the main site. That could erase data that existed only at DR. **Don't use saved or printed copies.** This is a general safety rule, not a vendor procedure.

```d2
direction: down

start: "A switch between sites is needed" {shape: rectangle}
guide: "Choose the approved guide for your\nreplication tool and exact version" {shape: rectangle}
protect: "Protect the data at both sites\nDon't delete snapshots or resync" {shape: rectangle}
off: "Is the copy you're leaving stopped, or fully\ncut off from users and storage?" {shape: diamond}
data: "Is the final copy confirmed, or has the data owner\naccepted in writing what will be lost?" {shape: diamond}
help: "Don't switch sites\nGet help from the incident lead and vendor" {shape: rectangle}
go: "Follow the approved guide\nHave the owners check the data" {shape: rectangle}
keep: "Don't resync until you know which data it will\nreplace, and the data owner has approved it" {shape: rectangle}

start -> guide -> protect -> off
off -> help: "No or not sure"
off -> data: "Yes"
data -> help: "No or not sure"
data -> go: "Yes"
help -> off: "Check again with their help"
go -> keep
```

*This is a general safety rule, not a vendor procedure.*

These commands only show the replication status:

```bash
snapmirror show -destination-path svm_dr:* -fields state,status,healthy,lag-time,last-transfer-error
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/snapmirror-show.html
```

A short lag or a status of `Idle` **doesn't prove** that the latest changes were copied. Check that the final update **succeeded**.

- [ ] Two people have checked the exact recovery plan, sites, VMs and volumes
- [ ] The copy you're leaving is stopped, or fully cut off from users and storage
- [ ] The final update succeeded, or the data owner has accepted in writing what will be lost
- [ ] Data and snapshots at both sites are protected
- [ ] The incident lead has approved the plan, and the vendor can be reached

## Failover and Failback Steps

- **SRM:** [planned migration](../../virtualization/vmware/products/srm/operations/procedures.md#planned-migration), [disaster recovery](../../virtualization/vmware/products/srm/operations/procedures.md#run-a-disaster-recovery-protected-site-down), [reprotect](../../virtualization/vmware/products/srm/operations/procedures.md#reprotect), [failback](../../virtualization/vmware/products/srm/operations/procedures.md#failback) and [failed steps](../../virtualization/vmware/products/srm/operations/procedures.md#resolve-a-failed-recovery-plan-step). If SRM manages the storage, don't run the replication commands yourself unless support tells you to.
- **SnapMirror:** [failover](../products/netapp/snapmirror/operations/procedures.md#failover-procedure) and [failback](../products/netapp/snapmirror/operations/procedures.md#failback). [SVM disaster recovery](../products/netapp/snapmirror/operations/procedures.md#svm-disaster-recovery) uses a **different order**.
- **SRDF:** [read the safety steps first](../products/dell/srdf-a/operations/procedures.md#before-any-srdf-change).
- **Anything else:** use the vendor's guide for your exact version, or contact the vendor.

## If Something Fails

!!! danger "If something has already gone wrong, stop"
    Don't run another break, resync, restore, reprotect or cleanup. Don't cancel a running recovery plan without help from support. Keep the data and snapshots at **both** sites. Record what has switched, then contact the storage team, data owners and vendor. This is a general safety rule, not a vendor procedure.

---

## Escalation Contacts Template

```text
ESCALATION MATRIX — fill in before DR exercise:

Level 1 (Operations):
  On-call engineer: ________________________  Mobile: ________________
  Storage SME:      ________________________  Mobile: ________________
  VMware SME:       ________________________  Mobile: ________________

Level 2 (Management):
  IT Manager:       ________________________  Mobile: ________________
  CTO/VP Infra:     ________________________  Mobile: ________________

Vendor Support:
  NetApp Support:   1-888-4-NETAPP  (Case: __________________)
  VMware Support:   1-877-4-VMWARE  (SR: _____________________)
  Veeam Support:    +1-800-691-1991 (Case: __________________)

Application Owners:
  App-1 owner:      ________________________  Mobile: ________________
  DB owner:         ________________________  Mobile: ________________

INCIDENT BRIDGE: +XX-XXXX-XXXXXX  |  Slack: #dr-bridge
CHANGE TICKET:   __________________
```

---

## See Also

- [VMware SRM Operations](/virtualization/vmware/products/srm/operations/)
- [VMware SRM Architecture](/virtualization/vmware/products/srm/architecture/)
- [VMware SRM Deploy](/virtualization/vmware/products/srm/deploy/)
- [SnapMirror Operations](/storage/products/netapp/snapmirror/operations/)
- [SnapMirror Architecture](/storage/products/netapp/snapmirror/architecture/)
- [SnapMirror Deploy](/storage/products/netapp/snapmirror/deploy/)
- [ONTAP Operations](/storage/products/netapp/ontap/operations/)
- [vSAN Architecture](/virtualization/vmware/products/vsan/architecture/)
- [Storage Runbooks Index](/storage/runbooks/)
