---
description: "Horizon 8 backup and restore: scheduled backups, vdmexport options, decrypting with vdmimport -d and importing with vdmimport -f, from Omnissa's documentation."
tags:
  - horizon
  - operations
  - vmware

---
# Horizon — Backup and Restore

<div class="kb-summary">
Backing up and restoring Omnissa Horizon 8 configuration: scheduled or Backup Now backups in Horizon Console, vdmexport for manual exports, and vdmimport to restore after decrypting the encrypted backup with the data recovery password.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Before you begin

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system. Earlier versions of this page restored backups without decrypting them and used `vdmimport` options that
don't exist; they've been corrected.

- Keep the **data recovery password** safe; encrypted backups can't be restored without it.
- Backups cover the Horizon LDAP configuration only, not the event database.
- Replicated Connection Servers aren't a backup: a loss in one can spread to all.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Scheduled backup\nor vdmexport"
n_b: "Encrypted LDIF"
n_c: "vdmimport -d\n(decrypt)"
n_d: "vdmimport -f\n(import)"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Back Up

- **Settings > Servers**, select a Connection Server, **Backup** tab: set the frequency (hourly to every 2 weeks), the
  maximum number of backups and the folder. **Backup Now** runs one immediately.
- Or run `vdmexport -f mylocalexport.LDF` in `C:\Program Files\Omnissa\Horizon\Server\tools\bin`. Options: `-v` plain
  text, `-c` plain text without sensitive values (not usable for restore), `-g` the Cloud Pod Architecture global LDAP.
- One Connection Server is enough; all replicas hold the same data.

## Restore

1. Decrypt the backup; `-p ""` prompts for the data recovery password:
   `vdmimport -d -p "" -f MyEncryptedexport.LDF > MyDecryptedexport.LDF`
2. Import it as a user with the Administrators role: `vdmimport -f MyDecryptedexport.LDF`
3. To rebuild a single failed Connection Server, follow Omnissa's "Reinstall Horizon Connection Server with a Backup
   Configuration": install new, import, uninstall Connection Server keeping the `OmnissaHzeDS` instance, then reinstall
   and accept the existing LDAP.

## Verify

- Backups appear in the backup folder on schedule, and a test restore has been practised

---

## See also

- [Horizon — Procedures](../procedures/)
- [VMware Horizon — Common Issues](../../troubleshooting/common-issues/)
- [VMware Horizon — Health Checks](../health-checks/)
