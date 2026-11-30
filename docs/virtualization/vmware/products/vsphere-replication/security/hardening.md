---
tags:
  - security
  - vmware
  - vsphere-replication
description: "How to secure vSphere Replication without blocking replication or recovery."
---
# vSphere Replication — Hardening

<div class="kb-summary">
How to secure vSphere Replication without blocking replication or recovery.

*Applies to: vSphere Replication 9.0.x*
</div>

```d2
direction: down

limit_admin_access: "Limit admin access" {shape: rectangle}
allow_only_needed_ports: "Allow only needed ports" {shape: rectangle}
keep_encryption_on: "Keep encryption on" {shape: rectangle}
review_alerts_and_logs: "Review alerts and logs" {shape: rectangle}
test_recovery_safely: "Test recovery safely" {shape: rectangle}

limit_admin_access -> allow_only_needed_ports
allow_only_needed_ports -> keep_encryption_on
keep_encryption_on -> review_alerts_and_logs
review_alerts_and_logs -> test_recovery_safely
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
    [safe recovery test](../operations/procedures.md#safe-recovery-test) instead.

## Don't Change Appliance System Files

!!! danger "The old firewall commands can stop replication"
    They allow **one example network**, then block everything else. This can stop access
    from **vCenter, the other site or source hosts**. Remove them only with a safe recovery
    plan and support if needed. Check every connection afterwards.

Use your network firewall and product settings to limit access. Follow
[the port guide](../architecture/ports.md), including host-to-host Enhanced replication and
the return paths Site Recovery needs. Don't change nginx, SSH, packages, certificates or
logs on the appliance unless Broadcom's guide or Support tells you to.

## Access

- Give each person only the replication, testing, recovery or diagnostics access they need
- Limit the management page to approved computers. Keep SSH off unless it's needed
- Keep passwords and API sessions out of scripts and logs
- Review changes to site pairs, replications and recovery roles

## Encryption

Check [network encryption and key access](encryption.md). Encryption at the target also needs
a separate storage check. Test recovery **without relying on the source site's key provider
or sign-in services**.

## Monitor and Recover

- Alert on RPO violations, missing VMs, errors, low storage and expiring certificates
- Send logs to another system. Protect support bundles, because they may contain private
  data
- Keep separate backups. Replication can copy ransomware and other bad changes
- Run regular [recovery plan tests](../operations/procedures.md#safe-recovery-test), followed by Cleanup. **Don't use Recover as
  a test**

## Verify

- Approved admins, sites and hosts can connect, and unapproved networks can't
- Every expected VM is replicating and meets its RPO
- A read-only or test user can't run Recover
- Certificate, storage, missing-VM and RPO alerts reach someone
- The latest safe test and cleanup worked

---

## See also

- [vSphere Replication — Access Control](../access-control/)
- [vSphere Replication — Authentication](../authentication/)
- [vSphere Replication — Health Checks](../../operations/health-checks/)
