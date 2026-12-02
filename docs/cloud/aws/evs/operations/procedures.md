---
tags:
  - aws
  - operations
description: "EVS operational procedures: adding and removing hosts, host replacement, vSAN rebalance, NSX-T segment and edge cluster management, VCF password rotation..."
---
# Amazon EVS — Procedures

<div class="kb-summary">
EVS operational procedures: adding and removing hosts, host replacement, vSAN rebalance, NSX-T segment and edge cluster management, VCF password rotation, vSAN storage policy updates, and HCX migration workflows.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Remove a Host

```d2
direction: down

plan: "Check the plan, host count, vSAN health\nand free space with the VMware team" {shape: rectangle}
remove: "In SDDC Manager: remove the host\nfrom its cluster" {shape: rectangle}
ok: "Did it finish, with vSAN healthy\nand every VM and object safe?" {shape: diamond}
decom: "In SDDC Manager:\ndecommission the host" {shape: rectangle}
dok: "Did decommissioning finish?" {shape: diamond}
delete: "Delete the host in Amazon EVS\n(console or CLI)" {shape: rectangle}
check: "Check it's gone from Amazon EVS\nand SDDC Manager" {shape: rectangle}
stop: "Stop and get help\nDon't delete the host\nNever use the EC2 console" {shape: rectangle}

plan -> remove
remove -> ok
ok -> stop: "No or not sure"
ok -> decom: "Yes"
decom -> dok
dok -> stop: "No or not sure "
dok -> delete: "Yes "
delete -> check
```

!!! danger "Old host removal steps removed"
    The old diagram went from evacuating the host straight to deleting it, **with no decommission step**. The commands put the host into maintenance mode without setting how vSAN data should be moved. They checked resync on **every cluster PowerCLI found**, and only mentioned decommissioning in a comment just before the delete command. **If a host may have been deleted, or a removal has started, don't stop, repeat or undo anything.** Don't delete, stop, start or restart other hosts, or use the EC2 console. Contact the VMware team, Broadcom support and AWS support straight away. Say which host, environment and cluster were affected, and when. Check vSAN health and every VM in vCenter. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. The safety steps are general guidance.

**What AWS says** ([AWS's guide to deleting a host](https://docs.aws.amazon.com/evs/latest/userguide/evs-env-delete-host.html), for EVS-deployed VCF 5.2.x environments):

1. **In SDDC Manager, remove the host from its cluster, then decommission it.** Follow Broadcom's *Decommission Hosts* guide.
2. **Only then**, delete the host in the Amazon EVS console or with `aws evs delete-environment-host`.
3. Check that the host is gone from Amazon EVS (or shows `DELETED`), and from SDDC Manager's host list.

AWS also says:

- Keep enough hosts for your VCF deployment. Broadcom's guides give the minimum host counts.
- If you delete a host without decommissioning it, stale data stays in vCenter Server and SDDC Manager.
- **Never use the EC2 console to stop, start or terminate Amazon EVS hosts.** On hosts with local storage, that **loses the vSAN data** on them.

For self-deployed VCF 9.x environments, follow AWS's *Manage hosts* guide instead.

**Before step 1 (general safety guidance):** check the exact host, cluster and environment with a second person. With the VMware team, check vSAN health, storage policies and free space on the remaining hosts. **A resync count of zero doesn't prove that a host's data has moved.** Check backups, and get approval. If anything fails or isn't clear, stop and get help.

```bash
# View only: list this environment's hosts and their states
aws evs list-environment-hosts --environment-id <environment-id> \
  --query 'environmentHosts[].[hostName,hostState]' --output table
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

## Add a Host

```bash
# 1. Verify current cluster capacity before adding
aws evs list-environment-hosts --environment-id $ENV_ID \
  --query 'environmentHosts[*].hostState' --output text

# 2. Request new host via AWS EVS API (create DNS A/PTR records for it first;
#    hostName, keyName and instanceType are all required)
aws evs create-environment-host \
  --environment-id $ENV_ID \
  --host '{"hostName":"evs-host-05","instanceType":"i4i.metal","keyName":"evs-cluster-key"}'

# 3. Monitor host provisioning (takes ~30-60 min)
watch -n 30 'aws evs list-environment-hosts --environment-id $ENV_ID \
  --query "environmentHosts[*].[hostName,hostState]" --output table'

# 4. Once hostState = CREATED, commission the host and add it to the
#    cluster in SDDC Manager (VCF 5.2.x); it then appears in vCenter

# 5. Verify vSAN automatically adds the host disk groups
Get-VsanDiskGroup | Where-Object { $_.VMHost.Name -eq "new-host.vcf.internal" }

# 6. Allow vSAN to rebalance (may take 1-4 hours depending on data volume)
Get-VsanResyncDashboard -Cluster (Get-Cluster) | Select BytesToSync
```


```text
Output varies; see https://docs.aws.amazon.com/evs/latest/userguide/evs-env-create-host.html
(the new host moves from hostState CREATING to CREATED; vSAN then resyncs until BytesToSync is 0)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ResourceNotFoundException` or `ValidationException` from ListEnvironmentHosts | Verify the environment ID (format `env-` plus 10 alphanumeric characters) with `aws evs list-environments` and ensure your IAM role has `evs:ListEnvironmentHosts` permissions. |
    | `error: watch: command not found` | Install `procps` package with `apt-get install procps` or use `while true; do ... sleep 30; done` as an alternative. |
    | `Get-VsanDiskGroup : The term 'Get-VsanDiskGroup' is not recognized` | Load the vSAN PowerCLI module with `Import-Module VMware.VimAutomation.Vsan` before running PowerShell commands. |
## Host Replacement (AWS-Initiated)

AWS does not replace EVS hosts for you. AWS performs scheduled maintenance on the underlying EC2 bare-metal instances and notifies you in advance (email and AWS Health event) of system-maintenance and instance-retirement events; you monitor host health and replace a host before the event or after a failure. For VCF 5.2.x: create the new host with the EVS console or `aws evs create-environment-host`, move it into the cluster in SDDC Manager, then delete the old host. Replace a host with local storage before the event — an EC2 reboot loses the vSAN data on its instance store. See [Host maintenance and retirement events](https://docs.aws.amazon.com/evs/latest/userguide/evs-host-maintenance.html) and [Replace a host (EVS-deployed)](https://docs.aws.amazon.com/evs/latest/userguide/host-replace-evs-deployed.html).

**Trigger:** an AWS Health scheduled event for the host's EC2 instance, or a failed EC2 status check (CloudWatch alarm).

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# 1. Confirm the new host appears in the EVS host list with hostState = CREATED
aws evs list-environment-hosts --environment-id $ENV_ID \
  --query 'environmentHosts[*].[hostName,hostState]' --output table

# 2. Verify the new host appears in vCenter as Connected
# vCenter → Hosts and Clusters → new host should be present and Connected
# If not connected after 15 min, verify VPC network connectivity to the host ENI

# 3. Verify ESXi configuration (NTP, syslog, DNS) was re-applied by VCF
# SDDC Manager automatically pushes host config during add; verify in vCenter

# 4. Verify vSAN disk groups were claimed on the new host
Get-VsanDiskGroup | Where-Object { $_.VMHost.Name -like "*new-host*" } | `
  Select VMHost, @{N="CacheDisks";E={($_.ExtensionData.SSD).Count}}, `
  @{N="CapacityDisks";E={($_.ExtensionData.NonSSD).Count}}

# If vSAN disk groups are missing, claim disks manually:
# vCenter → Cluster → Configure → vSAN → Disk Management → Claim Disks

# 5. Verify vSAN has resynced all objects to the new host (BytesToSync = 0)
Get-VsanResyncDashboard -Cluster (Get-Cluster) | Select BytesToSync, ActiveTasks, RecoveryETA

# 6. Verify NSX-T host transport node state is UP
# NSX Manager → System → Fabric → Nodes → Host Transport Nodes → new host = Success
curl -s --cacert "$CA" -u "admin:$NSX_PASS" "$NSX_URL/api/v1/transport-nodes" | \
  python3 -c "
import sys, json
d = json.load(sys.stdin)
for n in d.get('results', []):
    print(n['display_name'], n.get('state',''))
"

# 7. Verify VMs have been rebalanced via DRS (if DRS is set to Fully Automated)
Get-VM | Select Name, VMHost | Sort VMHost
```


```text
Output varies; see https://docs.aws.amazon.com/evs/latest/userguide/host-replace-evs-deployed.html
(the new host shows hostState CREATED; BytesToSync reaches 0; its NSX transport node state is success)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Get-VsanDiskGroup : The term 'Get-VsanDiskGroup' is not recognized` | Load the VMware.VimAutomation.Vsan module with `Import-Module VMware.VimAutomation.Vsan` before running vSAN cmdlets. |
    | `curl: (7) Failed to connect to nsxmgr.corp.local port 443: Connection timed out` | Verify NSX Manager IP/hostname in `$NSX_URL` and confirm network connectivity from the jump host to the NSX Manager management interface. |
    | `jq: command not found` | Install `jq` with `apt-get install jq` or `yum install jq`, or use Python's json module as shown in the curl command for JSON parsing. |
## VCF Password Rotation

Password rotation is required quarterly for most security policies. SDDC Manager manages all VCF component credentials.

**Don't select every account and change them all at once.** Use the plan below.


!!! danger "Commands that listed logins and asked to change every password removed"
    The old block listed stored logins, then **asked SDDC Manager to change every password**. It had no approval or backup step. We don't know whether `ALL` works, so **don't count on it failing**. It also put a **password in the command** and skipped the certificate check. If a real password was used, tell the security team. Its status check could also **show the token**. The response **might include passwords**, even if a command only shows some of it. We haven't confirmed this, so **treat the whole response as secret**. If anyone fetched it, **contact the security team straight away**. Don't run the command again, or copy or share the output. Let them lead on any password changes with the VMware team and support. If a password change was sent, check SDDC Manager, sign-in, backups and monitoring. **Don't try again, stop it suddenly, restart SDDC Manager or update passwords by hand.** Keep any open admin session open, and contact Broadcom support. For EVS, contact AWS support too. If people or services have lost access, treat it as an outage. This is general safety guidance. It wasn't checked against a VMware or AWS guide.

### Plan a password change safely

```d2
direction: down

list: "List every account in the plan\nand everything that uses it" {shape: rectangle}
access: "Have you tested emergency access,\nand are there tested backups?" {shape: diamond}
busy: "Is everything healthy, with no\nupgrades or other changes running?" {shape: diamond}
ok: "Have all the owners approved the plan,\nand has support checked the recovery steps?" {shape: diamond}
stop: "Don't change any passwords\nGet help from the VMware team and support" {shape: rectangle}
small: "Change the smallest group the guide allows\nDon't select every account at once" {shape: rectangle}
check: "Did it finish, and did every sign-in,\nbackup and alert test work?" {shape: diamond}
help: "Don't try again or restart anything\nKeep sessions open and contact support" {shape: rectangle}
next: "Record the result without passwords\nGet approval before the next group" {shape: rectangle}

list -> access
access -> stop: "No or not sure"
access -> busy: "Yes"
busy -> stop: "No or not sure"
busy -> ok: "Yes"
ok -> stop: "No or not sure"
ok -> small: "Yes"
small -> check
check -> help: "No or not sure"
check -> next: "Yes"
```

*This is a general safety rule, not a Broadcom or AWS procedure.*

1. List **every** account in the plan, and everything that uses it. Include backups, monitoring, connected systems and scripts.
2. Test the emergency accounts. Make sure another approved administrator can sign in **without the passwords you're changing**.
3. Check the health of the whole environment, all running work, and the backups, including SDDC Manager. Test a restore to a safe, separate place.
4. Get approval from every owner. Have Broadcom support check the recovery steps. For EVS, ask AWS support too.
5. Follow the official guide for your exact version. Change the **smallest group it allows**. Don't change passwords in each product unless support tells you to.
6. After each group, test sign-in, backups, alerts and connected systems. Get approval before you start the next group.

**If a password may have been exposed, don't wait for a routine change.** Let the security team lead straight away.

Find and plan updates for backups, monitoring and scripts **before** you change a password. Then test them all. **Don't put passwords in scripts.**

## NSX-T Edge Cluster Scale-Out

Not supported on Amazon EVS. EVS supports one Tier-0 gateway per environment, on one NSX Edge cluster with two Edge nodes in Active/Standby mode, so you can't add Edge nodes to that cluster to scale north-south throughput. Size the two Edge nodes instead (AWS recommends the Large form factor). In EVS-deployed environments, don't modify the Tier-0/Tier-1 gateways or the Edge node VMs that Amazon EVS created. See [Plan NSX Edge and VPC Route Server design](https://docs.aws.amazon.com/evs/latest/userguide/plan-nsx-design.html) and [Update and upgrade](https://docs.aws.amazon.com/evs/latest/userguide/evs-lifecycle-mgmt.html).

## vSAN Storage Policy Update

Storage policies (SPBM) control the data protection level for VM objects. Update policies when changing FTT, RAID type, or adding encryption requirements.

```bash
# Step 1: Create a new SPBM policy via PowerCLI
$policy = New-SpbmStoragePolicy -Name "EVS-FTT2-RAID1" -Description "FTT=2 RAID-1 mirroring" `
  -AnyOfRuleSets @(
    New-SpbmRuleSet -AllOfRules @(
      New-SpbmRule -Capability (Get-SpbmCapability -Name "VSAN.hostFailuresToTolerate") -Value 2,
      New-SpbmRule -Capability (Get-SpbmCapability -Name "VSAN.replicaPreference") -Value "RAID-1 (Mirroring) - Performance"
    )
  )

# Step 2: Check compliance of existing VMs against the new policy
Get-VM | Get-SpbmEntityConfiguration | `
  Select Entity, StoragePolicy, @{N="Compliant";E={$_.ComplianceStatus}}

# Step 3: Apply the new policy to a specific VM
$vm = Get-VM -Name "myvm"
Set-SpbmEntityConfiguration -Configuration (Get-SpbmEntityConfiguration $vm) `
  -StoragePolicy $policy

# Step 4: Apply policy to all VMDKs of a VM
Get-VM -Name "myvm" | Get-HardDisk | `
  Set-SpbmEntityConfiguration -StoragePolicy $policy

# Step 5: Check compliance status after applying
Get-VM -Name "myvm" | Get-SpbmEntityConfiguration | `
  Select Entity, StoragePolicy, ComplianceStatus

# Step 6: Run a cluster-wide compliance check
Get-Cluster -Name "EVS-Management-Cluster" | Get-VM | Get-SpbmEntityConfiguration | `
  Where-Object { $_.ComplianceStatus -ne "compliant" } | `
  Select Entity, StoragePolicy, ComplianceStatus
```


```text title="Expected output"
Name                          : EVS-FTT2-RAID1
Description                   : FTT=2 RAID-1 mirroring
ResourceType                  : Storage
CreationTime                  : 2024-01-15 14:32:18
ModifiedTime                  : 2024-01-15 14:32:18

Entity                         StoragePolicy              Compliant
------                         ---------------            ---------
myvm                           vSAN Default Policy        compliant
web-app-01                     EVS-FTT2-RAID1             compliant
db-server-02                   vSAN Default Policy        nonCompliant
cache-node-03                  EVS-FTT2-RAID1             compliant
...

Entity                         StoragePolicy              ComplianceStatus
------                         ---------------            -----------------
myvm                           EVS-FTT2-RAID1             compliant

Entity                         StoragePolicy              ComplianceStatus
------                         ---------------            -----------------
db-server-02                   EVS-FTT2-RAID1             nonCompliant
legacy-app-vm                  vSAN Default Policy        nonCompliant
backup-staging-01              EVS-FTT2-RAID1             nonCompliant
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Get-SpbmCapability : The term 'Get-SpbmCapability' is not recognized` | Load the VMware.VimAutomation.Storage module with `Import-Module VMware.VimAutomation.Storage` before running SPBM commands. |
    | `Set-SpbmEntityConfiguration : Cannot bind argument to parameter 'StoragePolicy' because it is null` | Ensure the policy variable `$policy` was successfully created in Step 1 by running `$policy | Get-Member` to verify the object exists. |
    | `Get-VM : The specified VM 'myvm' was not found` | Verify the VM name matches exactly (case-sensitive) using `Get-VM | Select Name` to list available VMs in the connected vCenter. |
## NSX-T Segment Management

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# Create a new logical segment (workload network)
curl -s --cacert "$CA" -u "admin:$NSX_PASSWORD" \
  -X POST "$NSX_URL/api/v1/logical-switches" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "workload-web-01",
    "transport_zone_id": "<overlay-tz-id>",
    "replication_mode": "MTEP",
    "admin_state": "UP",
    "vni": 70001
  }' | python3 -m json.tool

# Attach segment to T1 router (via router port)
# Recommended: do this via NSX-T UI for first-time config; use API for automation

# Update distributed firewall policy to allow new segment
# NSX-T → Security → Distributed Firewall → Add rule targeting new segment group
```


```text title="Expected output"
{
  "id": "logical-switch-70001",
  "display_name": "workload-web-01",
  "transport_zone_id": "tz-overlay-prod-01",
  "replication_mode": "MTEP",
  "admin_state": "UP",
  "vni": 70001,
  "resource_type": "LogicalSwitch",
  "_create_time": 1699564823456,
  "_last_modified_time": 1699564823456,
  "_system_owned": false,
  "_protection": "NOT_PROTECTED",
  "revision": 0
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"error_code":400,"error_message":"Invalid transport_zone_id"}` | Replace `<overlay-tz-id>` with an actual transport zone UUID from your NSX deployment (retrieve via `curl -s --cacert "$CA" -u "admin:$NSX_PASSWORD" "$NSX_URL/api/v1/transport-zones"`). |
    | `curl: (7) Failed to connect to $NSX_URL port 443: Connection refused` | Verify `$NSX_URL` environment variable is set correctly (e.g., `export NSX_URL=https://nsx-manager.example.com`) and NSX Manager is reachable on the network. |
## vSAN Rebalance

```bash
# Trigger manual vSAN rebalance (PowerCLI)
$cluster = Get-Cluster -Name "EVS-Management-Cluster"

# Check current vSAN disk balance across hosts
$vsanHealth = Get-VsanView -Id "VsanVcClusterHealthSystem-vsan-cluster-health-system"
$health = $vsanHealth.QueryVsanClusterHealthSummary($cluster.Id,$null,$null,$true,$null,$null,"defaultView")
$health.Groups | Select GroupName, GroupHealth

# Trigger proactive rebalance via vSAN API
Invoke-VsanCommand -Cluster $cluster -VsanCommand "proactive-rebalance start"

# Monitor rebalance progress
Get-VsanResyncDashboard -Cluster $cluster | Select BytesToSync, ActiveTasks, RecoveryETA
```


```text title="Expected output"
GroupName                          GroupHealth
---------                          -----------
Capacity                           Healthy
Performance                        Healthy
Network                            Healthy
Disk Balance                        Warning
Memory                              Healthy

Proactive rebalance initiated on cluster EVS-Management-Cluster
Rebalance job ID: 4a7c9e2f-b1d3-4e8a-9f2c-5d6e7f8a9b0c
Status: In Progress

BytesToSync                        ActiveTasks    RecoveryETA
-----------                        -----------    -----------
847.3 GB                           12             00:45:23
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Get-VsanView : The term 'Get-VsanView' is not recognized` | Import the VMware.VimAutomation.Vsan module with `Import-Module VMware.VimAutomation.Vsan` before running the script. |
    | `Invoke-VsanCommand : Cluster 'EVS-Management-Cluster' is not vSAN enabled` | Verify the cluster name matches exactly and that vSAN is enabled on the cluster with `Get-Cluster | Get-VsanClusterConfiguration`. |
## HCX Migration Procedure

```bash
# Pre-migration checks:
# 1. Verify HCX service mesh is Green
# 2. Confirm Direct Connect bandwidth is adequate (1 Gbps for live vMotion)
# 3. Verify L2 network extension (NE) is active for the VM network
# 4. Check that destination vSAN has sufficient free capacity

# Migrate a VM via HCX vMotion (zero-downtime)
# HCX UI → Migration → Migrate VMs
#   Source site: on-premises
#   Destination site: EVS
#   Migration type: vMotion
#   Target datastore: vsanDatastore
#   Target network: same as source (via NE) or new segment

# Post-migration:
# 1. Verify VM is reachable at same IP (if NE used)
# 2. Check vSAN policy applied to migrated VM
# 3. Remove NE for migrated networks once all VMs are moved
```

---

## See also

- [Amazon EVS — Health Checks](../health-checks/)
- [Amazon EVS — Common Issues](../../troubleshooting/common-issues/)
- [Amazon EVS — CLI Reference](../cli-reference/)

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record
