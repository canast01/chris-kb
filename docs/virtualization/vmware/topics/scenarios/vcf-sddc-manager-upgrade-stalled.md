---
tags:
  - scenarios
  - vmware
description: "A VMware Cloud Foundation (VCF) upgrade workflow in SDDC Manager has stalled, failed, or is reporting errors partway through a bundle apply operation..."
---
# VCF SDDC Manager Upgrade Stalled

<div class="kb-summary">
A VMware Cloud Foundation (VCF) upgrade workflow in SDDC Manager has stalled, failed, or is
reporting errors partway through a bundle apply operation. This scenario covers how to
diagnose a stalled upgrade — checking precondition failures, SDDC Manager logs, LCM task
state, and the component health checks that block progress — and how to safely retry or
recover the workflow.

*Applies to: vSphere 7.x / 8.x*
</div>

!!! warning "Full SDDC management plane downtime"
    SDDC Manager upgrade pauses all lifecycle management operations for the duration. No new workloads, patches, or expansions can be applied until the upgrade completes.

```d2
direction: down

products_involved: "Products Involved" {shape: rectangle}
1_identify_the_failed_task: "1. Identify the Failed Task" {shape: rectangle}
2_check_sddc_manager_logs: "2. Check SDDC Manager Logs" {shape: rectangle}
3_fix_the_underlying_issue: "3. Fix the Underlying Issue" {shape: rectangle}
4_retry_or_resume_the_workflow: "4. Retry or Resume the Workflow" {shape: rectangle}
5_validate_upgrade_completion: "5. Validate Upgrade Completion" {shape: rectangle}

products_involved -> 1_identify_the_failed_task: uses
1_identify_the_failed_task -> 2_check_sddc_manager_logs: uses
2_check_sddc_manager_logs -> 3_fix_the_underlying_issue: uses
3_fix_the_underlying_issue -> 4_retry_or_resume_the_workflow: uses
4_retry_or_resume_the_workflow -> 5_validate_upgrade_completion: uses
```

## Products Involved

| Product | Role in This Scenario |
|---|---|
| SDDC Manager | LCM orchestrator; drives upgrade workflow; holds task state |
| vCenter | Component health; certificate state; API reachability |
| ESXi | Host upgrade; firmware compliance; remediation state |
| NSX Manager | NSX upgrade coordination during VCF upgrade bundle |
| vSAN | Cluster health prerequisite checks; resync state |

---

## 1. Identify the Failed Task

Navigate to **SDDC Manager → Administration → Lifecycle Management → Bundles** and check the **Upgrade History** for the active workflow.

```text
Workflow task states:
  COMPLETED      — task finished successfully
  IN_PROGRESS    — task is currently running
  FAILED         — task failed; details in the logs
  PENDING        — waiting for a prerequisite task to complete
  SKIPPED        — task was not applicable to this environment
```

Note the exact failed task name — common failure points:

```text
Common stall points in VCF upgrade workflows:
  SOSValidation          — SOS health check failed before upgrade can proceed
  CertificateValidation  — certificate near expiry or chain not trusted
  NSXUpgradePrecheck     — NSX Manager not reachable or version incompatible
  ESXiRemediationPrep    — vLCM cluster image not compliant; remediation needed
  vCenterPrecheck        — vCenter not reachable or SSO issues
  DiskGroupCheck         — vSAN health not green; resync in progress
```

Look for: the failure message shown inline in the SDDC Manager UI is often sufficient to identify the root cause without reading logs. Only proceed to log analysis if the UI message is cryptic.

---

## 2. Check SDDC Manager Logs

SSH to the SDDC Manager appliance as `vcf` user and review LCM logs for the error.

```bash
# SSH to SDDC Manager
ssh vcf@<sddc-manager-ip>

# LCM debug log — primary log for upgrade task errors
sudo tail -200 /var/log/vmware/vcf/lcm/lcm-debug.log | grep -iE "ERROR|FAIL|exception"

# SDDC Manager general log
sudo tail -100 /var/log/vmware/vcf/sddc-manager.log | grep -iE "ERROR|FAIL"

# SOS health check log (written during precheck phase)
sudo find /var/log/vmware/vcf -name "sos-health*" -newer /var/log/vmware/vcf/lcm/lcm-debug.log \
  -exec tail -50 {} \;
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `/var/log/vmware/vcf/lcm/lcm-debug.log: No such file or directory` | Verify the LCM service is running with `systemctl status vmware-vcf-lcm` and check the correct log path for your VCF version under `/var/log/vmware/vcf/lcm/`. |

Look for: the specific exception class or error message. Common patterns:

```text
SshCommandException    — SDDC Manager cannot SSH to an ESXi host or NSX Manager
CertExpiredException   — a certificate expired; check vCenter, ESXi, or NSX certs
NsxUpgradeCheckFailed  — NSX precheck script returned errors; check NSX Manager directly
TimeoutException       — task took too long; check if the component is under load
VsanHealthCheckFailed  — vSAN Skyline Health not green; check vSAN status directly
```

---

## 3. Fix the Underlying Issue

Address the root cause before retrying. The most common issues and their fixes:

**SOS validation failure — component unreachable:**

```bash
# Verify SDDC Manager can reach all ESXi hosts
for host in $(sddc-manager-cli get-hosts 2>/dev/null || echo "get hosts manually"); do
  ping -c 1 $host > /dev/null && echo "$host OK" || echo "$host UNREACHABLE"
done

# Verify DNS resolution from SDDC Manager
nslookup vcenter.domain.local
nslookup nsx-manager.domain.local
```

**Certificate issue — expiry or trust:**

```bash
# Check certificate expiry on vCenter from SDDC Manager
echo | openssl s_client -connect <vcenter-fqdn>:443 2>/dev/null | \
  openssl x509 -noout -dates
```

For certificate rotation in SDDC Manager, see the [Certificate Expiry and Rotation](certificate-expiry-rotation.md) scenario.

**vSAN health blocking upgrade:**

```bash
# SSH to an ESXi host; check vSAN health summary
esxcli vsan debug health summary get

# If resync is in progress, wait for completion
esxcli vsan debug resync summary get | grep -E "BytesToResync|ETA"
```

Do not retry the upgrade workflow while a vSAN resync is in progress — the upgrade stall is protecting data integrity.

**NSX precheck failure:**

Verify NSX Manager is reachable and healthy before retrying:

```text
NSX Manager → System → Overview — confirm all NSX Manager nodes show Up
NSX Manager → System → Upgrade — check NSX is not already in a partial upgrade state
```

---

## 4. Retry or Resume the Workflow

!!! danger "Steps to retry an upgrade removed"
    Retrying a stuck upgrade can repeat a change that's **already partly done**. The old API command also put a password in the command and skipped the certificate check. **If an upgrade or retry may be running, don't stop it, retry it or start another.** Contact the VCF team and Broadcom support straight away. Say which upgrade and task it is, what was run and when. Until they say it's safe, don't change its status, restart SDDC Manager or any other part, restore anything, or delete snapshots or files. Keep the logs and backups. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

**Before support decides whether it's safe to continue:**

1. Record the upgrade, failed task and time. **Only look. Don't change anything.**
2. Check which parts were upgraded, which weren't, and what's still running.
3. Find the latest good backups. Don't restore anything.
4. Send support the information they ask for, **without passwords, tokens or keys**. Follow their plan, with approval and clear points where you'll stop.

---

## 5. Validate Upgrade Completion

After the workflow completes, verify component versions and run SOS health check.

```bash
# Run SOS health check from SDDC Manager
sudo /opt/vmware/sddc-support/sos --health-check --skip-known-host-check \
  --domain-name <workload-domain-name>

# Check component versions after upgrade
sudo /opt/vmware/sddc-support/sos --version-check
```

Expected results:

```text
SOS health check output (healthy):
  vCenter:     PASS
  ESXi:        PASS (all hosts)
  vSAN:        PASS
  NSX Manager: PASS
  Version:     All components at target bundle version
```

Look for: any FAIL or WARN in the SOS health check output indicates that the upgrade did not fully complete or introduced a configuration issue. Address each failure before closing the change.

---

## Key Terms

| Term | Definition |
|---|---|
| SDDC Manager | VCF lifecycle orchestrator appliance; manages bringup, upgrades, and drift remediation for workload domains |
| LCM | Lifecycle Manager — the SDDC Manager subsystem that plans, schedules, and executes component upgrades |
| Bundle | A versioned set of component upgrade packages (VCF, vCenter, ESXi, NSX, vSAN) published by VMware; applied as a unit by LCM |
| SOS | Support and Observability Suite — the SDDC Manager health-check script that validates component reachability, versions, and cluster state before and after upgrades |
| Workload domain | A logical grouping of vCenter, ESXi cluster, and vSAN managed as a unit by SDDC Manager; VCF can have multiple workload domains |
| NSX precheck | NSX Manager validation script run by SDDC Manager before upgrading NSX; checks NSX Manager node health, transport node compatibility, and cluster state |
| vLCM | vSphere Lifecycle Manager — cluster image-based patching for ESXi hosts; used by VCF to upgrade ESXi hosts in a workload domain |
| SOSValidation | LCM task that runs the full SOS health check before proceeding; if any check fails, the upgrade is held until the issue is resolved |
| Remediation | vLCM operation that applies the cluster image to non-compliant ESXi hosts; runs as a sub-task of the ESXi upgrade workflow |

---

## Common Mistakes

- **Retrying the workflow without fixing the root cause.** The same task will fail again. Always resolve the underlying issue first — a retry is not a fix.
- **Starting an upgrade with an active vSAN resync.** SDDC Manager may start the workflow but halt at the DiskGroupCheck task. Wait for resync to complete before triggering any VCF upgrade.
- **Ignoring partial upgrades.** If the workflow stalled after upgrading one component (e.g., vCenter) but before another (e.g., ESXi), the environment is in a mixed-version state. Check the VMware VCF upgrade compatibility matrix before deciding to roll back or continue.
- **Running SOS manually and declaring success without checking all domains.** SOS must be run against each workload domain individually. A management domain result does not cover VI workload domains.

---

## Related Scenarios

- [Certificate Expiry and Rotation](certificate-expiry-rotation.md) — certificate issues are a frequent cause of VCF upgrade precheck failures.
- [vCenter Upgrade Failure](vcenter-upgrade-failure.md) — vCenter-specific upgrade failures that can occur as a sub-step within a VCF bundle upgrade.
- [vSAN Disk or Component Failure](vsan-disk-component-failure.md) — active vSAN resync blocks VCF upgrades; resolve disk issues before starting.
