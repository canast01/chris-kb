---
tags:
  - azure
  - security
description: "Microsoft Defender for Cloud (formerly Security Center / Azure Defender) is a cloud security posture management (CSPM) and cloud workload protection..."
---
# Defender for Cloud

<div class="kb-summary">
Microsoft Defender for Cloud (formerly Security Center / Azure Defender) is a cloud security posture management (CSPM) and cloud workload protection platform (CWPP).

*Applies to: Azure*
</div>

 It provides security recommendations, threat protection, regulatory compliance assessment, and attack path analysis.

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Defender for Cloud Coverage

![Defender for Cloud Coverage](../../../../assets/cloud-azure-security-defender-for-cloud-mermaid-svg.svg)

## Security Posture Overview

```bash
# List Defender plans for a subscription
az security pricing list \
  --output table

# List all security assessments (recommendations) for a subscription
az security assessment list \
  --output table

# List assessments with unhealthy state only
az security assessment list \
  --query "[?status.code=='Unhealthy']" \
  --output table
```


```text title="Expected output"
Output varies. See: https://learn.microsoft.com/en-us/cli/azure/security
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ERROR: (AuthorizationFailed) The client 'user@contoso.com' with object id 'a1b2c3d4-e5f6-7890-abcd-ef1234567890' does not have authorization to perform action 'Microsoft.Security/autoProvisioningSettings/read' over scope '/subscriptions/a1b2c3d4-e5f6-7890-abcd-ef1234567890'.` | Ensure your user account has the Security Admin (or Security Reader for read-only) role on the subscription, then sign in again to refresh the token. |

## Defender Plans

Defender for Cloud has free (CSPM) and paid (Defender) plans per resource type. Enabling a plan activates threat detection, just-in-time VM access, file integrity monitoring, and other protections.

```bash
# Enable Defender for Servers (Plan 2)
az security pricing create \
  --name VirtualMachines \
  --tier Standard

# Enable Defender for Storage
az security pricing create \
  --name StorageAccounts \
  --tier Standard

# Enable Defender for Key Vault
az security pricing create \
  --name KeyVaults \
  --tier Standard

# List current pricing tiers (shows which plans are enabled)
az security pricing list \
  --output table
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `The pricing resource 'VirtualMachines' already exists` | The plan is already enabled; use `az security pricing create` instead to change tiers. |

## Defender Plans by Resource Type

| Plan Name               | Protects                                      |
|-------------------------|-----------------------------------------------|
| VirtualMachines         | VMs (Linux/Windows), JIT, FIM                 |
| SqlServers              | Azure SQL, SQL on VMs                         |
| AppServices             | App Service plans                             |
| StorageAccounts         | Blob, File, ADLS Gen2                         |
| KeyVaults               | Key Vault access anomalies                    |
| KubernetesService       | AKS clusters                                  |
| ContainerRegistry       | ACR image vulnerability scanning             |
| Dns                     | Azure DNS query anomalies                     |
| Arm                     | ARM subscription-level attack detection       |

## Recommendations and Remediation

```bash
# Show details of a specific recommendation
az security assessment show \
  --name <assessment-name> \
  --assessed-resource-id /subscriptions/<sub-id>/resourceGroups/myRG/providers/Microsoft.Compute/virtualMachines/myVM \
  --output json

# List security contacts
az security contact list \
  --output table

# Set a security contact email
az security contact create \
  --name default \
  --emails security@example.com \
  --phone "+1-555-0100" \
  --notifications-by-role '{"state":"On","roles":["Owner"]}'
```


```text title="Expected output"
Output varies. See: https://learn.microsoft.com/en-us/cli/azure/security
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `The provided subscription does not have an active Microsoft Defender for Cloud plan.` | Enable Defender for Cloud on the subscription via the Azure Portal or `az security pricing create` before managing security contacts. |

## Regulatory Compliance

Defender for Cloud maps recommendations to compliance frameworks (e.g., ISO 27001, PCI DSS, NIST SP 800-53, CIS Azure Benchmark).

```bash
# List available regulatory compliance standards
az security regulatory-compliance-standards list \
  --output table

# List controls for a specific standard
az security regulatory-compliance-controls list \
  --standard-name "Azure-CIS-1.1.0" \
  --output table

# List assessments under a specific control
az security regulatory-compliance-assessments list \
  --standard-name "Azure-CIS-1.1.0" \
  --control-name "1" \
  --output table
```

## Alerts and Threat Detection

```bash
# List active security alerts
az security alert list \
  --output table

# Show a specific alert
az security alert show \
  --resource-group myRG \
  --location eastus \
  --name <alert-name> \
  --output json

# Dismiss an alert
az security alert update \
  --resource-group myRG \
  --location eastus \
  --name <alert-name> \
  --status Dismissed
```

## Just-in-Time VM Access

JIT access reduces exposure by opening RDP/SSH ports only when requested, for a defined duration, to specific source IPs.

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
