---
tags:
  - dr
  - security
description: "Secure an isolated recovery environment: separate accounts, two-person approval, logs that attackers can't change, evidence, and closing it down safely."
---
# IRE — Security

<div class="kb-summary">
Who may enter the recovery environment, how two people control the risky steps, and how to keep logs and evidence safe.

*Applies to: any isolated recovery environment. The commands are for Windows Server and Azure*
</div>

## Before you begin

- **Access:** use the recovery environment's own accounts, never production accounts
- **Approval:** two people for every step that opens the isolation or deletes something
- **Rollback:** write down the current settings before you change them
- **Testing:** try changes in a recovery test, not for the first time in an incident

---

## How access works

```d2
direction: right

u: "Named person\nclean workstation"
m: "Multifactor sign-in\nIRE account"
a: "Second person\napproves"
j: "Jump host\nsession is recorded"
s: "Systems in the IRE"
l: "Separate log server\nentries can't be changed" {shape: cylinder}

u -> m -> a -> j -> s
j -> l
s -> l
```

| Rule | Why |
|---|---|
| Separate accounts, in a separate directory | Stolen production passwords don't work here |
| One account for each person | The log shows who did what |
| Accounts are off, and turned on when needed | A forgotten account can't be misused |
| Backup administrators can't shorten or delete protected copies | One stolen account can't destroy them |
| Emergency account in a sealed envelope or offline safe, tested twice a year | It must work when nothing else does |

---

## Check for shared accounts

Different names don't prove different passwords, but the same name is a warning sign. Export the list in **each** environment, and compare the two files on a clean computer. Don't connect the environments for this.

```powershell
# Run in each environment, with another file name
Get-ADGroupMember -Identity 'Administrators' -Recursive |
    Select-Object -ExpandProperty SamAccountName | Sort-Object -Unique |
    Set-Content .\admins-<environment>.txt

# Names that exist in both. The built-in Administrator is always there
Compare-Object (Get-Content .\admins-prod.txt) (Get-Content .\admins-ire.txt) -IncludeEqual -ExcludeDifferent
```

---

## Keep the logs elsewhere

```bash
# Linux: /etc/rsyslog.d/ire-audit.conf sends everything to the IRE's own log server over TCP
*.*  action(type="omfwd" target="<ire-log-server>" port="514" protocol="tcp")
```

Plain TCP isn't encrypted. Use TLS if the log server is in another network.

```bash
# Azure: send the activity log of the recovery subscription to its own workspace
az monitor diagnostic-settings subscription create \
  --name ire-audit \
  --subscription <ire-subscription-id> \
  --location <region> \
  --workspace <workspace-resource-id> \
  --logs '[{"category":"Administrative","enabled":true},{"category":"Security","enabled":true},{"category":"Policy","enabled":true}]'
```

---

## Close it down safely

!!! danger "Don't delete recovery systems in a hurry"
    A recovery VM can hold evidence or the only clean copy of your data. An older version of this page had commands that deleted VMs and reset the emergency account. **If you used them, contact the security team before you do anything else.**

```bash
# List the recovery VMs. This doesn't show whether one is safe to delete
az vm list --resource-group <ire-resource-group> --output table
```

**Treat emergency access and VM removal as separate tasks:**

1. **Emergency access:** have the security team manage the password with approved tools. Keep another tested admin sign-in open. Store the new password securely, then test it from a **separate** session **before you close anything**.
2. **Evidence:** before any VM is removed, have the security, legal and recovery teams confirm in writing that evidence is safe and nothing needs the VM. Check its disks, snapshots and backups too.
3. **Recovery:** have the app and backup teams confirm that the recovered systems work. Test a restore from another clean copy.
4. **VM removal:** check the exact VM with a second person, get approval, and follow Microsoft's current guide. **Keep it if you aren't sure.**

---

## Sources

- [NCSC: ransomware-resistant backups](https://www.ncsc.gov.uk/collection/ransomware-resistant-backups/principles-for-ransomware-resistant-on-premises-backups)
- [Microsoft: ransomware-resilient backup architecture](https://learn.microsoft.com/azure/architecture/security/ransomware-resilient-backup-architecture)
- [Azure CLI: subscription diagnostic settings](https://learn.microsoft.com/cli/azure/monitor/diagnostic-settings/subscription)

## See also

- [IRE — Isolation](../isolation/index.md)
- [IRE — Validation](../validation/index.md)
