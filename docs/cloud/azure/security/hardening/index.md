---
tags:
  - azure
  - security
description: "Azure hardening applies the principle of least privilege, reduces the attack surface, and enforces security configuration standards across subscriptions..."
---
# Azure — Hardening

<div class="kb-summary">
Azure hardening applies the principle of least privilege, reduces the attack surface, and enforces security configuration standards across subscriptions, resource groups, and individual resources.

*Applies to: Azure*
</div>

---

```d2
direction: down

microsoft_defender_for_cloud: "Microsoft Defender for Cloud" {shape: rectangle}
network_security_groups: "Network Security Groups" {shape: rectangle}
justintime_vm_access: "Just-In-Time VM Access" {shape: rectangle}
azure_policy_for_security: "Azure Policy for Security" {shape: rectangle}
resource_locks: "Resource Locks" {shape: rectangle}
defender_for_servers_hardening: "Defender for Servers — Hardening" {shape: rectangle}

microsoft_defender_for_cloud -> network_security_groups: hardens
network_security_groups -> justintime_vm_access: hardens
justintime_vm_access -> azure_policy_for_security: hardens
azure_policy_for_security -> resource_locks: hardens
resource_locks -> defender_for_servers_hardening: hardens
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Microsoft Defender for Cloud

Defender for Cloud is the primary security posture dashboard. It aggregates recommendations, assigns a Secure Score, and provides threat detection.

```bash
# Enable Defender plans (paid) for specific resource types
az security pricing create --name VirtualMachines --tier Standard
az security pricing create --name StorageAccounts --tier Standard
az security pricing create --name SqlServers --tier Standard
az security pricing create --name AppServices --tier Standard
az security pricing create --name Containers --tier Standard

# List all Defender plan states
az security pricing list --output table

# Get current Secure Score
az security secure-scores list --output table
```

### Unhealthy Recommendations

```bash
# List all unhealthy security recommendations
az security assessment list \
  --query "[?status.code=='Unhealthy']" \
  --output table

# Get details on a specific recommendation
az security assessment show \
  --name <assessment-name> \
  --assessed-resource-id <resource-id>

# Export all recommendations to JSON for remediation tracking
az security assessment list --output json > security-assessments-$(date +%Y%m%d).json
```

---

## Network Security Groups

NSGs filter traffic at the subnet or NIC level. Apply NSGs to subnets (preferred) rather than individual NICs.

```bash
# Create an NSG
az network nsg create \
  --name nsg-appsubnet \
  --resource-group <rg-name> \
  --location <region>

# Add a rule — allow HTTPS inbound from a specific CIDR
az network nsg rule create \
  --nsg-name nsg-appsubnet \
  --resource-group <rg-name> \
  --name Allow-HTTPS-Inbound \
  --priority 100 \
  --direction Inbound \
  --access Allow \
  --protocol Tcp \
  --source-address-prefixes 10.0.0.0/8 \
  --destination-port-ranges 443

# Deny all other inbound (explicit deny — NSGs have implicit deny but make it explicit for auditing)
az network nsg rule create \
  --nsg-name nsg-appsubnet \
  --resource-group <rg-name> \
  --name Deny-All-Inbound \
  --priority 4000 \
  --direction Inbound \
  --access Deny \
  --protocol '*' \
  --source-address-prefixes '*' \
  --destination-port-ranges '*'

# Associate NSG with a subnet
az network vnet subnet update \
  --vnet-name <vnet-name> \
  --name <subnet-name> \
  --resource-group <rg-name> \
  --network-security-group nsg-appsubnet

# List effective NSG rules on a NIC (what actually applies including inheritance)
az network nic list-effective-nsg \
  --name <nic-name> \
  --resource-group <rg-name>
```

### Virtual Network Flow Logs

NSG flow logs retire on September 30, 2027, and new ones can no longer be created. Use virtual network flow logs. See the [NSG flow logs overview](https://learn.microsoft.com/en-us/azure/network-watcher/nsg-flow-logs-overview).

Enable flow logs for all production virtual networks. Required for security investigations and network anomaly detection.

```bash
# Create a storage account for flow logs
az storage account create \
  --name <sa-nsgflowlogs> \
  --resource-group <rg-name> \
  --sku Standard_LRS

# Enable virtual network flow logs with traffic analytics
az network watcher flow-log create \
  --location <region> \
  --name flowlog-vnet-app \
  --resource-group <rg-name> \
  --vnet <vnet-resource-id> \
  --storage-account <sa-resource-id> \
  --enabled true \
  --format JSON \
  --log-version 2 \
  --retention 90 \
  --traffic-analytics true \
  --workspace <log-analytics-workspace-id>
```


```text title="Expected output"
Output varies. See: https://learn.microsoft.com/en-us/cli/azure/network/watcher/flow-log
```
---

## Just-In-Time VM Access

JIT VM access blocks management ports (RDP/SSH) by default and opens them only for approved requests with time limits.

```powershell
# Enable JIT on a VM (Az.Security PowerShell module)
# "*" here lets the requester choose the source IP; a port opens only after a request
$JitPolicy = (@{
    id="/subscriptions/<sub-id>/resourceGroups/<rg>/providers/Microsoft.Compute/virtualMachines/<vm-name>";
    ports=(@{
        number=22;
        protocol="*";
        allowedSourceAddressPrefix=@("*");
        maxRequestAccessDuration="PT3H"},
        @{
        number=3389;
        protocol="*";
        allowedSourceAddressPrefix=@("*");
        maxRequestAccessDuration="PT3H"})})
Set-AzJitNetworkAccessPolicy -Kind "Basic" -Location "<region>" -Name "default" -ResourceGroupName "<rg>" -VirtualMachine @($JitPolicy)

# Request JIT access to port 22 from one IP address
$JitRequest = (@{
    id="/subscriptions/<sub-id>/resourceGroups/<rg>/providers/Microsoft.Compute/virtualMachines/<vm-name>";
    ports=(@{
        number=22;
        endTimeUtc="<end-time-utc>";
        allowedSourceAddressPrefix=@("<your-ip>")})})
Start-AzJitNetworkAccessPolicy -ResourceId "/subscriptions/<sub-id>/resourceGroups/<rg>/providers/Microsoft.Security/locations/<region>/jitNetworkAccessPolicies/default" -VirtualMachine @($JitRequest)
```


```text title="Expected output"
Output varies. See: https://learn.microsoft.com/en-us/azure/defender-for-cloud/enable-just-in-time-access
```

---

## Azure Policy for Security

Azure Policy enforces configuration standards automatically and audits for drift.

```bash
# List all built-in security policies
az policy definition list \
  --query "[?policyType=='BuiltIn' && contains(displayName, 'Security')]" \
  --output table

# Assign a built-in policy: require TLS 1.2 on storage accounts
az policy assignment create \
  --name "require-tls12-storage" \
  --display-name "Require TLS 1.2 on Storage Accounts" \
  --policy "fe83a0eb-a853-422d-aac2-1bffd182c5d0" \
  --scope "/subscriptions/<sub-id>" \
  --enforcement-mode Default

# Assign CIS Microsoft Azure Foundations Benchmark initiative
az policy assignment create \
  --name "cis-azure-benchmark" \
  --display-name "CIS Microsoft Azure Foundations Benchmark" \
  --policy-set-definition "612b5213-9160-4969-8578-1518bd2a000c" \
  --scope "/subscriptions/<sub-id>"

# Get policy compliance state
az policy state summarize \
  --subscription <sub-id> \
  --output table

# Get non-compliant resources for a specific assignment
az policy state list \
  --policy-assignment <assignment-id> \
  --filter "complianceState eq 'NonCompliant'" \
  --output table
```

---

## Resource Locks

Resource locks prevent accidental deletion or modification of critical resources.


!!! danger "Commands that changed locks removed"
    The old block added two locks, then **tried to remove the one that prevented deletion**. **If someone used it, check every lock with the resource owner and security team straight away.** Compare them with the approved record, check the activity log, and make sure nothing was changed or deleted. Don't guess at the old settings. Read-only locks can also stop normal work, so get approval before adding one. Keep the logs. If data was lost or people have lost access, treat it as an emergency. This is general safety guidance.

```bash
# List locks only
az lock list --output table
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**Before anyone changes a lock:** check why it's there, what it covers and who owns it. Get approval and a second person's check. **Never remove one just to clear an error or finish a delete.**

Apply `CanNotDelete` locks to all production resource groups, key vaults, virtual networks, and storage accounts that hold critical data.

---

## Defender for Servers — Hardening

When Defender for Servers (Plan 2) is enabled, it provides:
- Microsoft Defender Vulnerability Management (MDVM) for OS and application CVE scanning
- File Integrity Monitoring (FIM) — alerts on changes to critical system files
- OS security baseline assessment (CIS benchmarks)

```bash
# List SQL vulnerability assessment scans for an Azure SQL database
az security va sql scans list \
  --resource-id /subscriptions/<sub-id>/resourceGroups/<rg-name>/providers/Microsoft.Sql/servers/<server>/databases/<db>

# Get endpoint protection status on VMs
az security assessment list \
  --query "[?contains(displayName, 'endpoint protection')]" \
  --output table
```


```text title="Expected output"
Output varies. See: https://learn.microsoft.com/en-us/cli/azure/security/va/sql/scans
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `No assessments found matching the query.` | Check that Defender for Cloud is enabled on your subscription with `az security pricing list`. |

---

## Security Baseline Hardening Checklist

| Control | Azure Implementation | Status Check |
|---|---|---|
| MFA enforced for all users | Conditional Access policy | `az rest --url graph.microsoft.com/v1.0/identity/conditionalAccess/policies` |
| Legacy auth blocked | Conditional Access → block legacy clients | Same as above |
| No standing Owner assignments | PIM eligible assignments only | `az role assignment list --all --query "[?roleDefinitionName=='Owner']"` |
| JIT VM access | Defender for Cloud → JIT | `az security jit-policy list` |
| Virtual network flow logs | All production VNets | `az network watcher flow-log list --location <region>` |
| Key Vault purge protection | Enabled on all vaults | `az keyvault list --query "[?properties.enablePurgeProtection!=true]"` |
| Storage HTTPS only | All storage accounts | `az storage account list --query "[?enableHttpsTrafficOnly!=true]"` |
| Storage TLS 1.2+ | All storage accounts | `az storage account list --query "[?minimumTlsVersion!='TLS1_2']"` |
| Defender for Cloud enabled | All subscriptions | `az security pricing list` |
| Diagnostic settings | All critical resources | `az monitor diagnostic-settings list` |
| No public storage blobs | All storage accounts | `az storage account list --query "[?allowBlobPublicAccess==true]"` |

```bash
# Quick hardening audit — find storage accounts with HTTP allowed or public access
az storage account list --output json | python3 -c "
import json, sys
accounts = json.load(sys.stdin)
for a in accounts:
    issues = []
    if not a.get('enableHttpsTrafficOnly'): issues.append('HTTP allowed')
    if a.get('allowBlobPublicAccess'): issues.append('public blob access')
    if a.get('minimumTlsVersion','') != 'TLS1_2': issues.append('TLS < 1.2')
    if issues:
        print(f'{a[\"name\"]}: {\", \".join(issues)}')
"
```

---

## See also

- [Azure — Authentication](../authentication/)
- [Azure — Access Control](../access-control/)
- [Azure — Encryption](../encryption/)
