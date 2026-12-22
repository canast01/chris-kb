---
tags:
  - azure
  - operations
description: "Day-to-day operational tasks across compute, storage, and networking."
---
# Azure — Procedures

<div class="kb-summary">
Day-to-day operational tasks across compute, storage, and networking.

*Applies to: Azure*
</div>

---

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Azure Operations Change Flow

```d2
direction: down

problem: "A change, upgrade or system has failed" {shape: rectangle}
stop: "Stop making changes\nRecord the errors and what's affected" {shape: rectangle}
protect: "Protect the current data, including anything\nnewer than the last backup or snapshot" {shape: rectangle}
sure: "Is the current data protected,\nand is the copy tested?" {shape: diamond}
help: "Don't roll back, restore or fail over\nGet help from the data owner and vendor" {shape: rectangle}
agree: "Have the incident lead, data owner and vendor\napproved a plan and a way to undo it?" {shape: diamond}
follow: "Follow the approved plan" {shape: rectangle}
check: "Check the app and its data with their owners\nKeep all copies until they agree" {shape: rectangle}

problem -> stop -> protect -> sure
sure -> help: "No or not sure"
help -> protect: "With their help"
sure -> agree: "Yes"
agree -> help: "No"
agree -> follow: "Yes"
follow -> check
```

*This is a general safety rule, not a vendor procedure. Use this flow if a change fails. The old diagram led straight to restoring a snapshot, which can erase newer data.*

## Runbook Templates

A standard structure for Azure operational runbooks. Copy this template for any planned change, maintenance window, or incident response procedure.

---

### Runbook Metadata

Fill in this section before every runbook is executed.

| Field | Value |
|---|---|
| **Runbook Title** | |
| **Owner** | |
| **Secondary Contact** | |
| **Date / Change Window** | |
| **Change Request ID** | |
| **Risk Level** | Low / Medium / High |
| **Estimated Duration** | |
| **Rollback Possible?** | Yes / No |
| **Approval Sign-off** | |

```bash
# Confirm current subscription before starting
az account show --query "{Subscription:name, ID:id}" --output table

# Confirm operator identity
az ad signed-in-user show --query "userPrincipalName" --output tsv
```

---

### Pre-Checks

Validate the environment is in the expected state before making any changes.

```bash
# Verify resource group exists
az group show --name <rg-name> --query "properties.provisioningState" --output tsv

# Check current VM power state
az vm show \
  --resource-group <rg-name> \
  --name <vm-name> \
  --show-details \
  --query "powerState" --output tsv

# Verify disk is not currently attached to another VM
az disk show \
  --resource-group <rg-name> \
  --name <disk-name> \
  --query "diskState" --output tsv

# Check resource locks that might block the operation
az lock list --resource-group <rg-name> --output table

# Take a snapshot before destructive operations
az snapshot create \
  --resource-group <rg-name> \
  --name <snapshot-name> \
  --source <disk-id>
```

Pre-check checklist:

| Check | Expected Result | Actual Result | Pass/Fail |
|---|---|---|---|
| Subscription active | Enabled | | |
| Target resource exists | Present | | |
| No conflicting resource locks | None | | |
| Snapshot/backup taken | Completed | | |
| Downstream dependencies notified | Confirmed | | |

---

### Step-by-Step Procedure

Number each step. Record the actual command run and its output.

#### Step 1 — Stop the workload (if required)

```bash
az vm deallocate \
  --resource-group <rg-name> \
  --name <vm-name> \
  --no-wait

# Wait for deallocated state
az vm wait \
  --resource-group <rg-name> \
  --name <vm-name> \
  --custom "instanceView.statuses[?code=='PowerState/deallocated']"
```

#### Step 2 — Apply the change

```bash
# Example: resize a VM
az vm resize \
  --resource-group <rg-name> \
  --name <vm-name> \
  --size Standard_D4s_v3

# Example: update a tag
az resource update \
  --ids <resource-id> \
  --set tags.env=prod

# Example: attach a new managed disk
az vm disk attach \
  --resource-group <rg-name> \
  --vm-name <vm-name> \
  --name <disk-name>
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ManagedDiskAlreadyAttached: Managed disk '<disk-name>' is already attached to another VM.` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

#### Step 3 — Restart and verify

```bash
az vm start \
  --resource-group <rg-name> \
  --name <vm-name>

az vm show \
  --resource-group <rg-name> \
  --name <vm-name> \
  --show-details \
  --query "powerState" --output tsv
```

---

### Rollback Procedure

Document the exact reversal steps. If rollback is not possible, state the reason.


!!! danger "Rollback commands that changed and deleted resources removed"
    These examples were meant to be used separately. If someone ran the whole block, it could resize a VM, create a disk and then **delete a resource without asking**. **If someone used it, check all three with the app, cloud and backup teams straight away.** Don't resize, replace or delete anything else. If something is missing, contact Microsoft support immediately. Keep the logs. If data was lost or people have lost access, treat it as an emergency. This is general safety guidance.

```bash
# View only
az vm show --resource-group <rg-name> --name <vm-name> --query "hardwareProfile.vmSize" --output tsv
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**Write and test a rollback plan before each change.** Include the exact resources, owners, recovery steps, decision points and vendor support contacts. Test a restore in a safe, separate place, and don't restore over live data. **Don't delete something just because it's new.**

Rollback decision criteria:

| Condition | Action |
|---|---|
| VM fails to start after resize | Revert to original SKU |
| Application health check fails | **Don't restore straight away.** It could overwrite newer data. Keep the logs, and follow the tested rollback plan with the app and backup teams |
| Performance degradation > 20% | Rollback and escalate |
| Change window exceeded | Stop, rollback, reschedule |

---

### Validation

Run these checks after the procedure to confirm success.

```bash
# Confirm new VM size
az vm show \
  --resource-group <rg-name> \
  --name <vm-name> \
  --query "hardwareProfile.vmSize" --output tsv

# Confirm VM is running
az vm get-instance-view \
  --resource-group <rg-name> \
  --name <vm-name> \
  --query "instanceView.statuses[1].displayStatus" --output tsv

# Check activity log for errors in the last hour
az monitor activity-log list \
  --resource-group <rg-name> \
  --start-time $(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%SZ) \
  --query "[?level=='Error'].{Time:eventTimestamp, Op:operationName.value, Status:status.value}" \
  --output table
```

---

### Sign-Off Checklist

| Item | Confirmed By | Time |
|---|---|---|
| Change applied successfully | | |
| Validation checks passed | | |
| Monitoring confirms no alerts | | |
| Snapshot/backup cleaned up (if temp) | | |
| Change request closed | | |
| Stakeholders notified | | |

---

## Azure Automation

Azure Automation — runbook automation, update management, configuration management (DSC), and change tracking.

### Key Capabilities

| Capability | Description |
|---|---|
| Runbooks | PowerShell, Python, or Graphical workflows |
| Change Tracking | Track software, file, registry, and service changes |
| DSC (State Config) | Desired State Configuration for VM compliance (retires September 30, 2027; move to Azure Machine Configuration) |
| Shared resources | Credentials, variables, schedules, connections, modules |

### Common Azure CLI Commands

```bash
# List automation accounts
az automation account list \
  --query '[*].{Name:name,RG:resourceGroup,Location:location,State:state}' -o table

# List runbooks
az automation runbook list -g <rg> --automation-account-name <aa-name> \
  --query '[*].{Name:name,Type:runbookType,State:state,Modified:lastModifiedTime}' -o table

# Start a runbook job
az automation runbook start -g <rg> --automation-account-name <aa-name> \
  --name <runbook-name>

# List recent jobs for a runbook
az automation job list -g <rg> --automation-account-name <aa-name> \
  --query '[?runbook.name==`<runbook-name>`].{ID:jobId,Status:status,Start:startTime,End:endTime}' -o table

# Get job output
az rest --method get \
  --url "https://management.azure.com/subscriptions/<sub-id>/resourceGroups/<rg>/providers/Microsoft.Automation/automationAccounts/<aa-name>/jobs/<job-name>/output?api-version=2024-10-23"

# List schedules
az automation schedule list -g <rg> --automation-account-name <aa-name> \
  --query '[*].{Name:name,Enabled:isEnabled,Frequency:frequency,NextRun:nextRun}' -o table
```


```text title="Expected output"
Output varies. See: https://learn.microsoft.com/en-us/cli/azure/automation
```

### Update Management (retired)

Automation Update Management retired on August 31, 2024. Use Azure Update Manager. See the [migration overview](https://learn.microsoft.com/en-us/azure/update-manager/migration-overview).

### Runbook Example — Restart Azure VM

```powershell
param(
    [string]$ResourceGroupName,
    [string]$VMName
)

# Use system-assigned managed identity (no stored credentials needed)
Connect-AzAccount -Identity

$vm = Get-AzVM -ResourceGroupName $ResourceGroupName -Name $VMName
if ($vm.PowerState -eq "VM running") {
    Restart-AzVM -ResourceGroupName $ResourceGroupName -Name $VMName
    Write-Output "Restarted VM: $VMName"
} else {
    Write-Output "VM $VMName is not in running state: $($vm.PowerState)"
}
```

### Hybrid Runbook Worker

For running runbooks against on-premises systems:
```bash
# List hybrid worker groups
az automation hrwg list -g <rg> --automation-account-name <aa-name> \
  --query '[*].{Name:name,Type:groupType}' -o table
```

### Troubleshooting

| Symptom | Check | Action |
|---|---|---|
| Runbook job failing | Job output / exception | Get the job output (see the command above) and check error details |
| Authentication failure in runbook | Managed identity assigned? | Assign automation account managed identity a role on the target resource |
| Scheduled job not running | Schedule enabled? | Verify schedule `isEnabled=true`; check next run time |
| VM updates not assessed | Automation Update Management (retired) | Move the VM to Azure Update Manager |
| Hybrid Runbook Worker offline | Worker process | Restart `HybridRunbookWorkerService` on the on-premises host |

---

## Create a Virtual Machine (Azure CLI)

```bash
# Set common variables
RG=my-resource-group
LOCATION=uksouth
VM=my-vm-01

# Create the resource group if it does not exist
az group create --name $RG --location $LOCATION

# Create the VM
az vm create \
  --resource-group $RG \
  --name $VM \
  --image Ubuntu2204 \
  --size Standard_D2s_v3 \
  --admin-username azureuser \
  --ssh-key-values ~/.ssh/id_rsa.pub \
  --vnet-name my-vnet \
  --subnet my-subnet \
  --nsg my-nsg \
  --public-ip-sku Standard \
  --tags Env=prod Owner=ops

# Verify the VM is running
az vm show -g $RG -n $VM \
  --show-details \
  --query '{Name:name,State:powerState,IP:publicIps,PrivateIP:privateIps}' \
  -o table
```

Common `--size` options:

| Series | Use case |
|---|---|
| Standard_B2s | Dev/test, burstable |
| Standard_D2s_v3 | General purpose |
| Standard_F4s_v2 | CPU-intensive |
| Standard_E4s_v3 | Memory-intensive |

---

## Resize a Virtual Machine

```bash
RG=my-resource-group
VM=my-vm-01

# --- Step 1: Check available sizes in the VM's current region/zone ---
az vm list-vm-resize-options \
  --resource-group $RG \
  --name $VM \
  --query '[].name' -o table

# --- Step 2: Deallocate (stop + release compute) ---
az vm deallocate \
  --resource-group $RG \
  --name $VM

# Wait for deallocated state
az vm wait \
  --resource-group $RG \
  --name $VM \
  --custom "instanceView.statuses[?code=='PowerState/deallocated']"

# --- Step 3: Resize ---
az vm resize \
  --resource-group $RG \
  --name $VM \
  --size Standard_D4s_v3

# --- Step 4: Start ---
az vm start \
  --resource-group $RG \
  --name $VM

# Confirm new size
az vm show \
  --resource-group $RG \
  --name $VM \
  --query "hardwareProfile.vmSize" -o tsv
```

> If the target size is unavailable in the current cluster, Azure may move the VM to a new host during resize. Confirm the application restarts cleanly after the resize.

---

## Create and Attach a Managed Disk

```bash
RG=my-resource-group
VM=my-vm-01
DISK=data-disk-01

# Get the AZ of the target VM (disk must match)
AZ=$(az vm show -g $RG -n $VM --query 'zones[0]' -o tsv)

# Create a Premium SSD managed disk
az disk create \
  --resource-group $RG \
  --name $DISK \
  --size-gb 256 \
  --sku Premium_LRS \
  --zone $AZ \
  --tags Purpose=data Owner=ops

# Attach to the VM
az vm disk attach \
  --resource-group $RG \
  --vm-name $VM \
  --name $DISK

# --- In-guest: extend partition (SSH into the VM) ---
# List block devices
lsblk

# Partition and format the new disk (example: /dev/sdc)
sudo parted /dev/sdc --script mklabel gpt mkpart primary xfs 0% 100%
sudo mkfs.xfs /dev/sdc1

# Mount
sudo mkdir -p /data
sudo mount /dev/sdc1 /data

# Persist across reboots
echo '/dev/sdc1 /data xfs defaults,nofail 0 2' | sudo tee -a /etc/fstab

# Verify disk is visible on the VM
az vm show -g $RG -n $VM \
  --query 'storageProfile.dataDisks[].{Name:name,LUN:lun,SizeGB:diskSizeGb,SKU:managedDisk.storageAccountType}' \
  -o table
```

---

## Create a Network Security Group Rule

```bash
RG=my-resource-group
NSG=my-nsg

# Inbound rule — allow HTTPS from anywhere
az network nsg rule create \
  --resource-group $RG \
  --nsg-name $NSG \
  --name Allow-HTTPS-Inbound \
  --priority 100 \
  --direction Inbound \
  --access Allow \
  --protocol Tcp \
  --source-address-prefixes '*' \
  --source-port-ranges '*' \
  --destination-address-prefixes '*' \
  --destination-port-ranges 443

# Inbound rule — allow SSH from a specific IP range
az network nsg rule create \
  --resource-group $RG \
  --nsg-name $NSG \
  --name Allow-SSH-CorpNet \
  --priority 110 \
  --direction Inbound \
  --access Allow \
  --protocol Tcp \
  --source-address-prefixes 10.0.0.0/8 \
  --destination-port-ranges 22

# Outbound rule — deny internet egress for sensitive VMs
az network nsg rule create \
  --resource-group $RG \
  --nsg-name $NSG \
  --name Deny-Internet-Outbound \
  --priority 4000 \
  --direction Outbound \
  --access Deny \
  --protocol '*' \
  --source-address-prefixes 'VirtualNetwork' \
  --destination-address-prefixes Internet \
  --destination-port-ranges '*'

# Verify current rules
az network nsg rule list \
  --resource-group $RG \
  --nsg-name $NSG \
  --query '[].{Name:name,Priority:priority,Dir:direction,Access:access,Protocol:protocol,DestPort:destinationPortRange}' \
  -o table
```

Priority rules: lower number = higher priority. Range is 100–4096. Azure evaluates rules in priority order and stops at the first match.

---

## Configure Azure Backup for a VM

```bash
VAULT=my-recovery-vault
RG=my-resource-group
VM=my-vm-01
POLICY=DefaultPolicy

# Create Recovery Services vault (if not existing)
az backup vault create \
  --resource-group $RG \
  --name $VAULT \
  --location uksouth

# List available backup policies
az backup policy list \
  --resource-group $RG \
  --vault-name $VAULT \
  --query '[].name' -o table

# Enable backup protection for the VM
az backup protection enable-for-vm \
  --resource-group $RG \
  --vault-name $VAULT \
  --vm $VM \
  --policy-name $POLICY

# Verify protection status
az backup item show \
  --resource-group $RG \
  --vault-name $VAULT \
  --container-name "iaasvmcontainerv2;$RG;$VM" \
  --name "vm;iaasvmcontainerv2;$RG;$VM" \
  --backup-management-type AzureIaasVM \
  --query '{VM:properties.friendlyName,Status:properties.protectionStatus,LastBackup:properties.lastBackupTime}' \
  -o table

# Trigger an on-demand backup
az backup protection backup-now \
  --resource-group $RG \
  --vault-name $VAULT \
  --container-name "iaasvmcontainerv2;$RG;$VM" \
  --item-name "vm;iaasvmcontainerv2;$RG;$VM" \
  --backup-management-type AzureIaasVM \
  --retain-until 2025-12-31
```

---

## Set Up Azure Monitor Alert

```bash
RG=my-resource-group
VM=my-vm-01

# Get the VM resource ID
VM_ID=$(az vm show -g $RG -n $VM --query id -o tsv)

# Create an action group (email notification target)
az monitor action-group create \
  --resource-group $RG \
  --name ops-email-group \
  --short-name opsalerts \
  --action email ops-lead ops-lead@example.com

# Get action group resource ID
AG_ID=$(az monitor action-group show -g $RG -n ops-email-group --query id -o tsv)

# Create a metrics alert — CPU > 80% for 5 minutes
az monitor metrics alert create \
  --name "High-CPU-$VM" \
  --resource-group $RG \
  --scopes $VM_ID \
  --condition "avg Percentage CPU > 80" \
  --window-size 5m \
  --evaluation-frequency 1m \
  --severity 2 \
  --description "CPU utilisation exceeded 80% for 5 minutes" \
  --action $AG_ID

# Create a metrics alert — Available Memory < 1 GB
az monitor metrics alert create \
  --name "Low-Memory-$VM" \
  --resource-group $RG \
  --scopes $VM_ID \
  --condition "avg Available Memory Bytes < 1073741824" \
  --window-size 5m \
  --evaluation-frequency 1m \
  --severity 2 \
  --action $AG_ID

# Verify alerts
az monitor metrics alert list \
  --resource-group $RG \
  --query '[].{Name:name,Severity:severity,Enabled:enabled,Condition:criteria.allOf[0].metricName}' \
  -o table
```

Severity levels: 0 (Critical) → 1 (Error) → 2 (Warning) → 3 (Informational) → 4 (Verbose).

---

## Create a Storage Account and Container

```bash
RG=my-resource-group
SA=mystorageacct$RANDOM   # must be globally unique, 3-24 lowercase alphanumeric
CONTAINER=app-data

# Create storage account
az storage account create \
  --resource-group $RG \
  --name $SA \
  --location uksouth \
  --kind StorageV2 \
  --sku Standard_LRS \
  --access-tier Hot \
  --min-tls-version TLS1_2 \
  --allow-blob-public-access false \
  --https-only true

# Get the storage account key
SA_KEY=$(az storage account keys list -g $RG -n $SA --query '[0].value' -o tsv)

# Create a private blob container
az storage container create \
  --name $CONTAINER \
  --account-name $SA \
  --account-key $SA_KEY \
  --public-access off

# Enable blob versioning
az storage account blob-service-properties update \
  --resource-group $RG \
  --account-name $SA \
  --enable-versioning true

# Verify
az storage account show \
  --resource-group $RG \
  --name $SA \
  --query '{Name:name,SKU:sku.name,Kind:kind,AccessTier:accessTier,HTTPS:supportsHttpsTrafficOnly}' \
  -o table

az storage container list \
  --account-name $SA \
  --account-key $SA_KEY \
  --query '[].{Name:name,LeaseState:properties.leaseState,PublicAccess:properties.publicAccess}' \
  -o table
```

| SKU | Replication | Use case |
|---|---|---|
| Standard_LRS | 3x within one datacenter | Dev/test, low cost |
| Standard_ZRS | 3x across availability zones | Zone-resilient |
| Standard_GRS | LRS + async copy to paired region | Regional DR |
| Premium_LRS | SSD-backed, low latency | High-throughput workloads |

---

## Configure Entra ID (Azure AD) Group and Role Assignment

```bash
RG=my-resource-group

# --- Step 1: Create a security group in Entra ID ---
az ad group create \
  --display-name "Platform-Ops-Team" \
  --mail-nickname "platform-ops-team" \
  --description "Azure platform operations team — prod subscription access"

# Get the group object ID
GROUP_ID=$(az ad group show --group "Platform-Ops-Team" --query id -o tsv)

# --- Step 2: Add members to the group ---
USER_ID=$(az ad user show --id user@example.com --query id -o tsv)
az ad group member add --group "Platform-Ops-Team" --member-id $USER_ID

# --- Step 3: Assign a built-in RBAC role at subscription scope ---
SUB_ID=$(az account show --query id -o tsv)

az role assignment create \
  --assignee-object-id $GROUP_ID \
  --assignee-principal-type Group \
  --role "Contributor" \
  --scope "/subscriptions/$SUB_ID"

# --- Step 4: Assign a role at resource group scope (more restrictive) ---
az role assignment create \
  --assignee-object-id $GROUP_ID \
  --assignee-principal-type Group \
  --role "Virtual Machine Contributor" \
  --scope "/subscriptions/$SUB_ID/resourceGroups/$RG"

# Verify role assignments for the group
az role assignment list \
  --assignee $GROUP_ID \
  --query '[].{Role:roleDefinitionName,Scope:scope}' \
  -o table
```

Common built-in roles:

| Role | Scope of access |
|---|---|
| Owner | Full access including role assignments |
| Contributor | Full CRUD except role assignments |
| Reader | Read-only |
| Virtual Machine Contributor | Create/manage VMs, not the VNet or Storage |
| Storage Blob Data Contributor | Read/write blob data (not account management) |

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Azure — Health Checks](../health-checks/)
- [Azure — CLI Reference](../cli-reference/)
- [Azure — Common Issues](../../troubleshooting/common-issues/)
