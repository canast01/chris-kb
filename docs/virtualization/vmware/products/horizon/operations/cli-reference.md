---
description: "Horizon 8 commands: vdmadmin options and authentication, vdmexport, vdmimport and support tool, from Omnissa's documentation."
tags:
  - horizon
  - operations
  - vmware

---
# Horizon — CLI Reference

<div class="kb-summary">
Command-line tools Omnissa documents for Horizon 8 Connection Servers: vdmadmin options, vdmexport and vdmimport for configuration backups, and the support tool for log bundles.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Before you begin

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system. Tools are in `C:\Program Files\Omnissa\Horizon\Server\tools\bin`. `vdmadmin` and `vdmimport` need the
Administrators role on the root access group. Earlier versions of this page used PowerShell cmdlets and options that
aren't in Omnissa's documents; they've been removed.

```mermaid
flowchart LR
    V["vdmadmin"] --> H["Health, reports,<br/>machines, users"]
    E["vdmexport"] --> B["Backups"]
    I["vdmimport"] --> R["Restores"]
```

## vdmadmin

Syntax: `vdmadmin command_option [additional_option argument] ...`. To run as another administrator, add
`-b user@domain *`; the `*` makes it prompt for the password so it isn't left in the command history.

| Option | Use |
|---|---|
| `-A` | Horizon Agent logging; override an agent's reported IP address |
| `-F` | Update foreign security principals in Active Directory |
| `-H` | Health monitors (`-H -list -xml`) |
| `-I` | Reports, and event logs in syslog format |
| `-L` | Assign or remove dedicated machine assignments |
| `-M` | Information about a machine |
| `-N` | Domain filters shown to clients |
| `-O`, `-P` | Machines and policies of unentitled users |
| `-Q` | Kiosk-mode clients |
| `-R` | First user of a machine |
| `-S` | Remove a Connection Server entry from the configuration |
| `-T` | Secondary credentials for administrators |
| `-U` | A user's entitlements and roles |
| `-V` | Lock or unlock machines |
| `-X` | Resolve LDAP entry and schema collisions (for example `-X -seizeSchemaMaster`) |

## vdmexport and vdmimport

| Command | Use |
|---|---|
| `vdmexport -f file.LDF` | Encrypted export (`-v` plain text, `-c` without sensitive values, `-g` global LDAP) |
| `vdmimport -d -p "" -f enc.LDF > dec.LDF` | Decrypt a backup, prompting for the data recovery password |
| `vdmimport -f dec.LDF` | Import a decrypted file (`-i` shows file information, `-g` for Cloud Pod Architecture) |

## Support Tool

Start menu, **Horizon > Generate View Connection Server Log Bundle** writes a `vdm-sdct` folder on the desktop.

---

## See also

- [Horizon — Procedures](../procedures/)
- [Horizon — Scripts](../scripts/)
- [VMware Horizon — Health Checks](../health-checks/)
