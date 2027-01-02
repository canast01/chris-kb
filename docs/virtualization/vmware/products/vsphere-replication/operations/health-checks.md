---
tags:
  - operations
  - vmware
  - vsphere-replication
description: "How to check sites, replications, RPOs, storage, alerts and recovery readiness."
---
# vSphere Replication — Health Checks

<div class="kb-summary">
How to check sites, replications, RPOs, storage, alerts and recovery readiness.

*Applies to: vSphere Replication 9.0.x*
</div>

```d2
direction: down

check_both_sites: "Check both sites" {shape: rectangle}
check_every_expected_vm: "Check every expected VM" {shape: rectangle}
check_rpo_and_errors: "Check RPO and errors" {shape: rectangle}
check_target_storage: "Check target storage" {shape: rectangle}
test_with_a_recovery_plan: "Test with a recovery plan" {shape: rectangle}

check_both_sites -> check_every_expected_vm
check_every_expected_vm -> check_rpo_and_errors
check_rpo_and_errors -> check_target_storage
check_target_storage -> test_with_a_recovery_plan
```

## Before you begin

- **Version:** these steps were checked against the **9.0** guide. In 9.1, the separate
  vSphere Replication appliance is **deprecated**, so check
  [Release Notes](../release-notes.md) before you install or upgrade
- **Site Recovery:** safe recovery tests use a **recovery plan**, not vSphere
  Replication's **Recover** button
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and check **both sites** before you change anything
- **Testing:** these steps follow Broadcom's docs, but **weren't run on real systems**

!!! danger "Recover isn't a test"
    vSphere Replication's **Recover** wizard offers two kinds of **real recovery**, and
    neither is a test. Don't use it for a drill. Use the
    [safe recovery test](procedures.md#safe-recovery-test) instead.

## Run This Routine

Compare the results with an approved list of VMs. **A missing VM is a problem, and no
results doesn't mean everything's healthy.**

1. In **Site Recovery**, check that both sites and all required replication servers are
   connected.
2. Check every expected VM in **Outgoing** at the source and **Incoming** at the target.
3. Review **Site Pair → Issues**, RPO violations, paused replications and recent errors.
4. Check that the last replication meets the approved RPO. A copy can be **too old** even
   if replication is running.
5. Check target datastore access, free space, snapshots and alerts.
6. Check certificates, time, DNS and network errors at both sites.
7. Check recent app backups. **Replication isn't a backup.**
8. Check the last **recovery plan test** and cleanup. Use the
   [safe test steps](procedures.md#safe-recovery-test).

If you can't check something, record it as **UNKNOWN**, not healthy. Don't start a recovery
to find out whether replication works.

## Site and Appliance Status

Use the Site Recovery screen and the appliance management page
(`https://<appliance>:5480`). Check both sites. Don't use `curl -k`, put a password in a
command or rely on service names copied from another version.

## Replication Status

| Result | What it means |
|---|---|
| Expected VM missing | **Problem or UNKNOWN.** Find out whether replication is configured |
| Paused, Not Active or Error | **Problem.** Find and fix the cause |
| RPO Violation | The available copy is older than the target allows |
| Healthy, with a recent copy | These checks passed, but the app might still not recover |

For details, see [monitoring a replication](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/monitoring-and-managing-replication-in-vsphere-replication/monitor-replication-for-virtual-machines.html).

## Target Storage

Use the vSphere Client to check every target datastore. Create alerts before it fills up.
Don't judge replication by file names, and **don't delete replica or snapshot files by
hand**.

## Certificate Expiry

This checks one appliance certificate from your computer. Replace the name with the one
users connect to, and use your company's CA file:

```bash
openssl s_client -connect <appliance-name>:5480 -servername <appliance-name> -CAfile <company-ca.pem> -verify_return_error </dev/null | openssl x509 -noout -subject -issuer -enddate
```

Official help: [Broadcom, generate vsphere replication support bundle](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/vsphere-replication/9-0/vr-help-plug-in-9-0/troubleshooting-vsphere-replication/generate-vsphere-replication-support-bundle.html).

If it can't verify the certificate, don't ignore the error. This checks only **one**
certificate. Check the other site and other components too.

## Recovery Test

Use **Test**, followed by **Cleanup**, on a Site Recovery plan. Follow the
[safe test steps](procedures.md#safe-recovery-test). Record the plan, recovery point, network checks, app results
and cleanup result.

## Verify

- Every expected VM is accounted for, with a recent replica
- There are no unreviewed errors, full datastores or certificate warnings
- `UNKNOWN` results have an owner and a date to check them again
- The latest test and cleanup worked

---

## See also

- [vSphere Replication — Common Issues](../../troubleshooting/common-issues/)
- [vSphere Replication — Procedures](../procedures/)
- [vSphere Replication — CLI Reference](../cli-reference/)
