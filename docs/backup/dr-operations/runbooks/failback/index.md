---
tags:
  - dr
description: "What to check before moving back from the DR site, when to stop, and which steps to follow."
---
# DR Failback Procedure

<div class="kb-summary">
What to check before moving back from the DR site, when to stop, and which steps to follow.

*Applies to: all products with DR replication*
</div>

## Before a Failback

!!! danger "The old steps were removed: they could lose data"
    They broke replication **before** stopping the DR VM, so its latest changes weren't copied back. They later resynced onto the DR copy without comparing the data, which could erase the only copy of those changes. **Don't use saved or printed copies.** This is a general safety rule, not a vendor procedure.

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

## Check the Primary Site

These checks **don't prove** that it's safe to move back.

```bash
# Check the primary storage arrays
# ONTAP
system health status show
storage disk show -broken

# Pure FlashArray
purecli array get
purecli drive list | grep -v healthy

# Confirm primary SAN fabric healthy
show interface fc brief           # Cisco MDS
switchshow                        # Brocade
```


```text title="Expected output"
ONTAP Health Status:
Status: ok

Broken Disks:
(no broken disks)

Pure FlashArray Status:
Name                          Revision  Serial                Mode
flasharray-prod-01            6.4.2     5b8c3e2f-a1b2-4c5d   optimal

Pure Drive List (non-healthy):
(no unhealthy drives detected)

Cisco MDS FC Interface Status:
Interface            Status       Speed      State
fc1/1                up           16 Gbps    trunking
fc1/2                up           16 Gbps    trunking
fc1/3                down         unknown    notConnected
fc1/4                up           16 Gbps    trunking

Brocade Switch Status:
Switch Index: [0]
Switch State: Online
Fabric State: Stable
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `system health status show: command not found` | Verify you are connected to the ONTAP cluster management IP and have appropriate SSH credentials configured. |
    | `purecli: command not found` | Install the Pure Storage CLI package or ensure the FlashArray management network is reachable and purecli is in your PATH. |
    | `show interface fc brief: command not found` | Confirm you are in the correct CLI context (Cisco MDS switch) and not in a different device shell. |
## Failback Steps

Stop **all** access to the DR copy before the final update, and keep it stopped. Wait for the update to **succeed**, then follow the rest of the steps for your tool in order:

- **SRM:** [planned migration](../../../../virtualization/vmware/products/srm/operations/procedures.md#planned-migration), [disaster recovery](../../../../virtualization/vmware/products/srm/operations/procedures.md#run-a-disaster-recovery-protected-site-down), [reprotect](../../../../virtualization/vmware/products/srm/operations/procedures.md#reprotect), [failback](../../../../virtualization/vmware/products/srm/operations/procedures.md#failback) and [failed steps](../../../../virtualization/vmware/products/srm/operations/procedures.md#resolve-a-failed-recovery-plan-step). If SRM manages the storage, don't run the replication commands yourself unless support tells you to.
- **SnapMirror:** [failover](../../../../storage/products/netapp/snapmirror/operations/procedures.md#failover-procedure) and [failback](../../../../storage/products/netapp/snapmirror/operations/procedures.md#failback). [SVM disaster recovery](../../../../storage/products/netapp/snapmirror/operations/procedures.md#svm-disaster-recovery) uses a **different order**.
- **SRDF:** [read the safety steps first](../../../../storage/products/dell/srdf-a/operations/procedures.md#before-any-srdf-change).
- **Anything else:** use the vendor's guide for your exact version, or contact the vendor.

!!! danger "If something has already gone wrong, stop"
    Don't run another break, resync, restore, reprotect or cleanup. Don't cancel a running recovery plan without help from support. Keep the data and snapshots at **both** sites. Record what has switched, then contact the storage team, data owners and vendor. This is a general safety rule, not a vendor procedure.

## See also

- [DR Runbooks](../index.md)
- [Failover](../failover/index.md)
- [Full DR Runbook](../dr-runbook/index.md)
- [DR Design](../../dr-design/index.md)
- [Recovery Testing](../../recovery-testing/index.md)
