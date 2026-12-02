---
tags:
  - aws
  - operations
description: "Operational scripts for EVS: daily health check, host add/remove workflow, vSAN capacity report, HCX migration status tracker, safe host removal, VCF..."
---
# Amazon EVS — Scripts

<div class="kb-summary">
Operational scripts for EVS: daily health check, host add/remove workflow, vSAN capacity report, HCX migration status tracker, safe host removal, VCF password rotation, and capacity reporting.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>
![Amazon EVS — Scripts](../../../../assets/cloud-aws-evs-operations-scripts.svg)

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## health-check.sh

!!! danger "Don't use the old health check"
    In a test with fake **healthy** results, it crashed before it finished its checks. It
    also skipped certificate checks for NSX and put the password in the command. If the
    password may have been exposed, have it replaced. The script has been removed, and
    **there's no tested replacement yet**.

Sign in with approved read-only access, check the AWS account and Region, then run:

```text
aws evs get-environment --environment-id <environment-id>
aws evs list-environment-hosts --environment-id <environment-id>
```

1. Check that both commands worked, and that you're looking at the **right environment**.
2. Compare **every host** with your approved list. **An error, empty list or missing host
   doesn't mean healthy.** Check that nothing was cut short.
3. Check vCenter, vSAN and NSX with the guides for your versions. **AWS status alone
   doesn't prove they're healthy.**
4. Keep certificate checks on. Don't put passwords in commands.
5. If you can't check something, **don't approve the change**.

## vsan-capacity.ps1

```powershell
param(
    [string]$VCenter = $env:VCENTER_HOST,
    [string]$User    = "administrator@vsphere.local",
    [string]$Pass    = $env:VCENTER_PASSWORD
)

Connect-VIServer -Server $VCenter -User $User -Password $Pass -WarningAction SilentlyContinue | Out-Null

Get-Datastore -Name *vsan* | ForEach-Object {
    $ds = $_
    $usedGB = [math]::Round($ds.CapacityGB - $ds.FreeSpaceGB, 1)
    $usedPct = [math]::Round($usedGB / $ds.CapacityGB * 100, 1)
    $status = if ($usedPct -gt 80) { "WARN" } elseif ($usedPct -gt 70) { "INFO" } else { "OK" }
    [PSCustomObject]@{
        Datastore   = $ds.Name
        CapacityGB  = [math]::Round($ds.CapacityGB, 1)
        UsedGB      = $usedGB
        FreeGB      = [math]::Round($ds.FreeSpaceGB, 1)
        UsedPct     = "$usedPct%"
        Status      = $status
    }
} | Format-Table -AutoSize

Disconnect-VIServer -Confirm:$false | Out-Null
```

## hcx-status.sh

```bash
CA=/path/to/hcx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
#!/bin/bash
HCX_IP="${HCX_MANAGER_IP:?Set HCX_MANAGER_IP}"
HCX_PASS="${HCX_PASSWORD:?Set HCX_PASSWORD}"

echo "=== HCX Service Mesh Status ==="
curl -s --cacert "$CA" -u "admin:$HCX_PASS" \
  "https://$HCX_IP/hybridity/api/interconnect/links" | \
  python3 -c "
import sys, json
data = json.load(sys.stdin)
for link in data.get('items', []):
    status = link.get('status', 'UNKNOWN')
    label = link.get('label', 'unknown')
    icon = '[OK]' if status == 'UP' else '[FAIL]'
    print(f'  {icon}  {label}: {status}')
"

echo ""
echo "=== HCX Version ==="
curl -s --cacert "$CA" -u "admin:$HCX_PASS" \
  "https://$HCX_IP/hybridity/api/about" | \
  python3 -c "import sys,json; d=json.load(sys.stdin); print(f\"  Version: {d.get('version','unknown')}\")"
```


```text title="Expected output"
=== HCX Service Mesh Status ===
  [OK]  Site-A-to-AWS-Link: UP
  [OK]  AWS-to-Site-B-Link: UP
  [FAIL]  DR-Failover-Link: DOWN
  [OK]  Replication-Channel-01: UP

=== HCX Version ===
  Version: 4.8.2.1234567
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `bash: HCX_MANAGER_IP: parameter null or not set` | Export the environment variables before running the script: `export HCX_MANAGER_IP=<ip> HCX_PASSWORD=<password>`. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1` | Verify HCX API is responding by testing `curl -s --cacert "$CA" -u "admin:$HCX_PASS" "https://$HCX_IP/hybridity/api/about"` directly; the endpoint may be unavailable or authentication may have failed. |
## host-remove.sh

!!! danger "Host removal script removed"
    The old script put a host into maintenance mode, then **deleted it through the Amazon EVS API**. A comment said to decommission it in SDDC Manager first, **but the script didn't check that**. It also treated a resync count of zero as proof that data had moved off the host. **That can be true before any data starts moving**, so it could delete a host that still held vSAN data. If the maintenance mode step failed, the script could still carry on. We worked this out by reading the code, not running it. **If a host may have been deleted, or a removal has started, don't stop, repeat or undo anything.** Don't delete, stop, start or restart other hosts, or use the EC2 console. Contact the VMware team, Broadcom support and AWS support straight away. Say which host, environment and cluster were affected, and when. Check vSAN health and every VM in vCenter. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. The safety steps are general guidance.

**Don't automate host removal.** Follow the steps on the [procedures page](procedures.md#remove-a-host), which come from AWS's guide.

## vcf-password-rotate.sh

**Don't use saved copies of the old script.**


!!! danger "Script that asked to change every password removed"
    The old script listed stored logins, then **asked SDDC Manager to change every password without checking with you first**. It would then list the logins again if the change finished. Stop automation that uses it **before its next run**. If it's already running, **don't stop it suddenly**. It also put a **password in the command** and skipped the certificate check. If a real password was used, tell the security team. The response **might include passwords**, even if a command only shows some of it. We haven't confirmed this, so **treat the whole response as secret**. If anyone fetched it, **contact the security team straight away**. Don't run the command again, or copy or share the output. Let them lead on any password changes with the VMware team and support. If a password change was sent, check SDDC Manager, sign-in, backups and monitoring. **Don't try again, stop it suddenly, restart SDDC Manager or update passwords by hand.** Keep any open admin session open, and contact Broadcom support. For EVS, contact AWS support too. If people or services have lost access, treat it as an outage. Follow the [safe password change plan](procedures.md#plan-a-password-change-safely). This is general safety guidance. It wasn't checked against a VMware or AWS guide.

## evs-capacity-report.sh

Generates a consolidated capacity report covering AWS host inventory, vSAN storage, and VM density.

```bash
#!/bin/bash
set -euo pipefail

ENV_ID="${EVS_ENV_ID:?Set EVS_ENV_ID}"
VCENTER="${VCENTER_HOST:?Set VCENTER_HOST}"
VCENTER_USER="${VCENTER_USER:-administrator@vsphere.local}"
VCENTER_PASS="${VCENTER_PASSWORD:?Set VCENTER_PASSWORD}"
CLUSTER_NAME="${CLUSTER_NAME:-EVS-Management-Cluster}"
WARN_THRESHOLD=80
REPORT_DATE=$(date +%F)

print_section() {
  echo ""
  echo "================================================================"
  echo "  $1"
  echo "================================================================"
}

get_aws_hosts() {
  aws evs list-environment-hosts --environment-id "$ENV_ID" \
    --query 'environmentHosts[*].[hostName,instanceType,hostState]' \
    --output table
}

get_vsan_capacity() {
  pwsh -NonInteractive -Command "
    Connect-VIServer -Server '${VCENTER}' -User '${VCENTER_USER}' -Password '${VCENTER_PASS}' -WarningAction SilentlyContinue | Out-Null
    Get-Datastore -Name '*vsan*' | ForEach-Object {
      \$ds = \$_
      \$usedGB = [math]::Round(\$ds.CapacityGB - \$ds.FreeSpaceGB, 1)
      \$usedPct = [math]::Round(\$usedGB / \$ds.CapacityGB * 100, 1)
      \$freeGB = [math]::Round(\$ds.FreeSpaceGB, 1)
      \$headroomGB = [math]::Round(\$ds.CapacityGB * (1 - ${WARN_THRESHOLD}/100), 1)
      \$status = if (\$usedPct -gt ${WARN_THRESHOLD}) { 'WARN' } elseif (\$usedPct -gt 70) { 'INFO' } else { 'OK' }
      Write-Output \"  Datastore : \$(\$ds.Name)\"
      Write-Output \"  Capacity  : \$([math]::Round(\$ds.CapacityGB,1)) GB\"
      Write-Output \"  Used      : \${usedGB} GB (\${usedPct}%)\"
      Write-Output \"  Free      : \${freeGB} GB\"
      Write-Output \"  Headroom  : \${headroomGB} GB at ${WARN_THRESHOLD}% threshold\"
      Write-Output \"  Status    : \${status}\"
    }
    Disconnect-VIServer -Confirm:\$false | Out-Null
  " 2>/dev/null
}

get_vm_count_per_host() {
  pwsh -NonInteractive -Command "
    Connect-VIServer -Server '${VCENTER}' -User '${VCENTER_USER}' -Password '${VCENTER_PASS}' -WarningAction SilentlyContinue | Out-Null
    Get-Cluster -Name '${CLUSTER_NAME}' | Get-VMHost | ForEach-Object {
      \$h = \$_
      \$vmCount = (Get-VM -Location \$h).Count
      \$cpuPct = [math]::Round(\$h.ExtensionData.Summary.QuickStats.OverallCpuUsage / (\$h.NumCpu * 1000) * 100, 1)
      \$memPct = [math]::Round(\$h.MemoryUsageGB / \$h.MemoryTotalGB * 100, 1)
      Write-Output \"  \$(\$h.Name)  VMs=\${vmCount}  CPU=\${cpuPct}%  MEM=\${memPct}%\"
    }
    Disconnect-VIServer -Confirm:\$false | Out-Null
  " 2>/dev/null
}

echo "=== EVS Capacity Report — ${REPORT_DATE} ==="
echo "  Environment: ${ENV_ID}"
echo "  vCenter: ${VCENTER}"

print_section "AWS Host Inventory"
get_aws_hosts

print_section "vSAN Storage Capacity"
get_vsan_capacity

print_section "VM Count and Resource Usage per Host"
get_vm_count_per_host

print_section "Report Complete"
echo "  Generated: $(date)"
```


```text title="Expected output"
=== EVS Capacity Report — 2024-01-15 ===
  Environment: evs-prod-us-east-1
  vCenter: vcenter.corp.internal

================================================================
  AWS Host Inventory
================================================================

(host inventory output varies: one row per host with a bare-metal instanceType such as
 i4i.metal and hostState CREATED; see https://docs.aws.amazon.com/cli/latest/reference/evs/list-environment-hosts.html)

================================================================
  vSAN Storage Capacity
================================================================

  Datastore : vsanDatastore
  Capacity  : 2048.5 GB
  Used      : 1638.4 GB (80.0%)
  Free      : 410.1 GB
  Headroom  : 409.6 GB at 80% threshold
  Status    : WARN

================================================================
  VM Count and Resource Usage per Host
================================================================

  evs-host-01.aws.local  VMs=12  CPU=64.3%  MEM=78.2%
  evs-host-02.aws.local  VMs=11  CPU=58.9%  MEM=71.5%
  evs-host-03.aws.local  VMs=13  CPU=72.1%  MEM=82.6%

================================================================
  Report Complete
================================================================

  Generated: Mon Jan 15 14:32:47 UTC 2024
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unable to locate credentials. You can configure credentials by running "aws configure".` | Ensure AWS credentials are configured via `aws configure` or set `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` environment variables. |
    | `Connect-VIServer : Cannot find an overload for "Connect-VIServer" and the argument count: "6".` | Verify PowerShell Core (pwsh) is installed; if using Windows PowerShell, replace `pwsh` with `powershell` in the script. |
    | `The term 'pwsh' is not recognized as the name of a cmdlet, function, script file, or operable program.` | Install PowerShell Core with `apt-get install -y powershell` (Linux) or download from Microsoft's GitHub releases. |
---

## See also

- [Amazon EVS — CLI Reference](../cli-reference/)
- [Amazon EVS — Procedures](../procedures/)

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record
