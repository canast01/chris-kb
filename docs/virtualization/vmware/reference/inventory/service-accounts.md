---
tags:
  - inventory
  - vmware
  - reference
description: "Manage service accounts for VMware: a register, a small custom role with PowerCLI, a safe way to create them, and reviews."
---
# VMware — Service Accounts

<div class="kb-summary">
Know which programs sign in to vCenter, with which rights, and who looks after them.

*Applies to: vSphere 8 and 9*
</div>

!!! note "The rows are examples"
    All names, addresses and numbers in the tables are invented. Copy the table and fill in your own. **Don't put real addresses, account names or gaps in your protection on a public page.**

| Account | Used by | Signs in to | Rights | Owner | Password change | Last review |
|---|---|---|---|---|---|---|
| `svc-vc-monitor` | Monitoring | vCenter | Read-only | Monitoring team | Automatic | YYYY-MM-DD |
| `svc-vc-backup` | Backup | vCenter | Role from the backup vendor's guide | Backup team | Automatic | YYYY-MM-DD |

## Rules

- **One account for each product.** With a shared one, you can't see who did what, or turn one off
- Give the rights from the **product vendor's list**, and not Administrator "because it works"
- Nobody signs in with these accounts by hand
- Keep the password in a vault, for example [CyberArk](../../../../security/products/cyberark/index.md), and never in a script

## Create one in Active Directory

This asks for the password. **Don't write it into the command,** because it would stay in the history and the logs:

```powershell
New-ADUser -Name 'svc-vc-monitor' -SamAccountName 'svc-vc-monitor' `
  -UserPrincipalName 'svc-vc-monitor@example.com' `
  -Path 'OU=ServiceAccounts,DC=example,DC=com' `
  -Description 'Monitoring reads vCenter. Owner: monitoring team' `
  -AccountPassword (Read-Host 'Password' -AsSecureString) -Enabled $true
```

Then let your password vault change it, so that nobody knows it.

## Give it rights in vCenter

Example with the role *Read-only*, on the whole inventory:

```powershell
$root = Get-Folder -NoRecursion
New-VIPermission -Entity $root -Principal 'EXAMPLE\svc-vc-monitor' -Role 'ReadOnly' -Propagate $true
```

If a product needs more, make a role with only the privileges from its guide:

```powershell
$ids = Get-Content ./privileges-from-vendor.txt      # one privilege ID on each line
New-VIRole -Name 'Backup product' -Privilege (Get-VIPrivilege -Id $ids)
```

## Review, every three months

```powershell
Get-VIPermission | Select-Object Principal, Role, Entity, Propagate |
  Sort-Object Principal | Export-Csv ./permissions.csv -NoTypeInformation
```

- [ ] Every account is in your list, and its product is still in use
- [ ] No service account has the role `Admin` without a written reason
- [ ] Each one has an owner who still works there
- [ ] The passwords were changed as planned

**Before you delete an account, turn it off and wait** for at least one full cycle of backups and reports.

`Get-VIPermission` shows permissions on objects in the inventory. Also look at the **global permissions** and the groups in vCenter Single Sign-On, such as *Administrators*.

## Verify

Sign in as the account in a test: it can do its job, and **can't** do more, for example turn off a VM.

Nothing here was run on a production system.
