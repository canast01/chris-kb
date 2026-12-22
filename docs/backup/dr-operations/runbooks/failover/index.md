---
tags:
  - dr
description: "What to check before failing over to the DR site, when to stop, and which steps to follow."
---
# DR Failover Procedure

<div class="kb-summary">
What to check before failing over to the DR site, when to stop, and which steps to follow.

*Applies to: all products with DR replication*
</div>

!!! danger "Don't use SRDF commands from this page"
    **This page still needs a full safety review.** Commands in its text or tables could
    overwrite the newest data. Follow the [SRDF safety steps](../../../../storage/products/dell/srdf-a/operations/procedures.md#before-any-srdf-change) and Dell's guide for
    your version.

!!! danger "VM start steps removed: both copies could run at once"
    They started the DR VM without checking that the primary VM was off. If both run, their data can drift apart. If you can't reach the primary site, that **doesn't prove** its VM is off. Make sure it's stopped, or fully cut off from users and storage. This is a general safety rule, not a vendor procedure.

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

- **SRM:** [planned migration](../../../../virtualization/vmware/products/srm/operations/procedures.md#planned-migration), [disaster recovery](../../../../virtualization/vmware/products/srm/operations/procedures.md#run-a-disaster-recovery-protected-site-down), [reprotect](../../../../virtualization/vmware/products/srm/operations/procedures.md#reprotect), [failback](../../../../virtualization/vmware/products/srm/operations/procedures.md#failback) and [failed steps](../../../../virtualization/vmware/products/srm/operations/procedures.md#resolve-a-failed-recovery-plan-step). If SRM manages the storage, don't run the replication commands yourself unless support tells you to.
- **SnapMirror:** [failover](../../../../storage/products/netapp/snapmirror/operations/procedures.md#failover-procedure) and [failback](../../../../storage/products/netapp/snapmirror/operations/procedures.md#failback). [SVM disaster recovery](../../../../storage/products/netapp/snapmirror/operations/procedures.md#svm-disaster-recovery) uses a **different order**.
- **SRDF:** [read the safety steps first](../../../../storage/products/dell/srdf-a/operations/procedures.md#before-any-srdf-change).
- **Anything else:** use the vendor's guide for your exact version, or contact the vendor.

!!! danger "If something has already gone wrong, stop"
    Don't run another break, resync, restore, reprotect or cleanup. Don't cancel a running recovery plan without help from support. Keep the data and snapshots at **both** sites. Record what has switched, then contact the storage team, data owners and vendor. This is a general safety rule, not a vendor procedure.

After an approved failover, check the storage and application. If the storage checks fail, don't start the application:

```bash
# Confirm storage volumes visible to DR hosts
multipath -ll
lsblk

# Confirm filesystems mounted
df -h | grep <expected-mount>

# Start application services
systemctl start <service>
systemctl status <service>
```

```bash
CA=/path/to/dr-app-url-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# HTTP health check
curl -v --cacert "$CA" https://<dr-app-url>/health

# DB connectivity
psql -h <dr-db-host> -U <user> -c "SELECT 1;"
```
```powershell
# Confirm services started
Get-Service | Where-Object { $_.Status -ne 'Running' -and $_.StartType -eq 'Automatic' }

# Test connectivity
Test-NetConnection -ComputerName <dr-app-server> -Port 443
```

## See also

- [DR Runbooks](../index.md)
- [Failback](../failback/index.md)
- [Full DR Runbook](../dr-runbook/index.md)
- [DR Design](../../dr-design/index.md)
- [Health Checks](../../health-checks/index.md)
