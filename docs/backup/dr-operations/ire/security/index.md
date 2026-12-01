---
tags:
  - dr
  - security
description: "IRE security controls: enforce two-person integrity for all vault access, use IRE-exclusive credentials that expire after each recovery event, enable full..."
---
# IRE Security

<div class="kb-summary">
IRE security controls: enforce two-person integrity for all vault access, use IRE-exclusive credentials that expire after each recovery event, enable full audit logging of all sessions in the IRE, and verify that backup retention copies in the vault are immutable and cannot be modified by compromised accounts.

*Applies to: IRE (Isolated Recovery Environment)*
</div>

```powershell
# Verify IRE local admin accounts are not shared with production
$prodAdmins = (Invoke-Command -ComputerName prod-dc01 { Get-ADGroupMember Administrators }).Name
$ireAdmins  = (Invoke-Command -ComputerName ire-dc01  { Get-ADGroupMember Administrators }).Name
Compare-Object $prodAdmins $ireAdmins -IncludeEqual | Where-Object {$_.SideIndicator -eq "=="}
# Should return empty — no overlapping accounts
```

```bash
# Syslog forwarding to isolated log server (IRE-internal only)
# /etc/rsyslog.d/ire-audit.conf
*.* @@10.200.254.10:514   # IRE syslog server — no route to production

# Azure: route IRE activity logs to separate Log Analytics workspace
az monitor diagnostic-settings create \
  --resource /subscriptions/<ire-sub-id>/resourceGroups/ire-rg \
  --name "ire-audit" \
  --workspace <ire-log-analytics-workspace-id> \
  --logs '[{"category":"Administrative","enabled":true},{"category":"Security","enabled":true}]'
```

```text title="Expected output"
{
  "id": "/subscriptions/a7c3f2e1-9d4b-4c2a-8f5e-1b6d9c3a2e4f/resourceGroups/ire-rg/providers/Microsoft.Insights/diagnosticSettings/ire-audit",
  "name": "ire-audit",
  "type": "Microsoft.Insights/diagnosticSettings",
  "properties": {
    "workspaceId": "/subscriptions/a7c3f2e1-9d4b-4c2a-8f5e-1b6d9c3a2e4f/resourcegroups/ire-rg/providers/microsoft.operationalinsights/workspaces/ire-law-prod",
    "logs": [
      {
        "category": "Administrative",
        "enabled": true,
        "retentionPolicy": {
          "enabled": false,
          "days": 0
        }
      },
      {
        "category": "Security",
        "enabled": true,
        "retentionPolicy": {
          "enabled": false,
          "days": 0
        }
      }
    ],
    "metrics": []
  }
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ResourceNotFound: The resource '/subscriptions/<ire-sub-id>/resourceGroups/ire-rg' could not be found.` | Replace `<ire-sub-id>` with the actual subscription ID and verify the resource group exists with `az group show -n ire-rg`. |
    | `InvalidWorkspaceId: The workspace ID provided is invalid or the workspace does not exist in the specified resource group.` | Confirm the Log Analytics workspace ID is correct and in the same subscription by running `az monitor log-analytics workspace show --resource-group ire-rg --workspace-name <workspace-name>`. |

!!! danger "VM delete and emergency password reset removed"
    The old block could start deleting a recovery VM **without asking or waiting**. The VM could hold evidence or the only clean copy of your data. It also tried to reset the emergency account to a random password that was **never shown or saved**. **If someone used it, contact the security and recovery teams straight away.** Keep any PowerShell session that ran it open, along with any other admin sessions. **Don't reset the account again, and don't show, copy or share the password.** Let the security team lead on regaining access and keeping evidence. If a VM delete was started, contact Microsoft support immediately. Don't delete or recreate anything else. Keep the logs. If data was lost or people have lost access, treat it as an emergency. This is general safety guidance.

```bash
# List recovery VMs only. This doesn't show whether one is safe to delete
az vm list --resource-group ire-rg --output table
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**Treat emergency access and VM removal as separate tasks:**

1. **Emergency access:** have the security team manage the password with approved tools. Keep another tested admin sign-in open. Store the new password securely, then test it from a **separate** session **before you close anything**.
2. **Evidence:** before any VM is removed, have the security, legal and recovery teams confirm in writing that evidence is safe and nothing needs the VM. Check its disks, snapshots and backups too.
3. **Recovery:** have the app and backup teams confirm that the recovered systems work. Test a restore from another clean copy.
4. **VM removal:** check the exact VM with a second person, get approval, and follow Microsoft's current guide. **Keep it if you aren't sure.**


```d2
direction: down

external: External / Untrusted {shape: rectangle}
perimeter_controls: "Perimeter Controls" {shape: rectangle}
identity_access: "Identity & Access" {shape: rectangle}
audit_logging: "Audit & Logging" {shape: rectangle}
core: "DR Operations Core" {shape: hexagon}

external -> perimeter_controls: traffic in
perimeter_controls -> identity_access
identity_access -> audit_logging
audit_logging -> core: secured path
```

## Before you begin

- **Access:** Backup admin role on backup server; target system credentials
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

