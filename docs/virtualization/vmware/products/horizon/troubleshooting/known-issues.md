---
description: "Horizon 8 known issues: schema master errors, encrypted LDIF imports, memory warnings and renamed vSphere objects, from Omnissa's documentation."
tags:
  - troubleshooting
  - horizon
  - vmware
  - known-issues

---
# Horizon — Known Issues

<div class="kb-summary">
Documented Omnissa Horizon 8 issues and fixes: install or upgrade blocked by a missing LDAP schema master, encrypted backups that vdmimport won't import, low-memory warnings, and renamed vSphere objects breaking pools.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Issues

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system. Check Omnissa's release notes for issues in your exact version.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_e: "Error"
n_t: "Find in table"
n_f: "Apply fix"
n_v: "Verify health"
n_e -> n_t
n_t -> n_f
n_f -> n_v
```

| Issue | Cause | Fix |
|---|---|---|
| Install or upgrade blocked by an LDAP error | The schema master node is down or was removed | Bring up all LDAP nodes; if it was removed, run `vdmadmin -X -seizeSchemaMaster` on an upgraded node (add `-global` for Cloud Pod Architecture), or use `dsmgmt` if no node is upgraded yet |
| Still blocked after moving the schema master | Locks left from a failed transfer | `vdmadmin -X -deleteSchemaMasterLocks` |
| `vdmimport` won't import a backup | Scheduled backups are encrypted | Decrypt first with `vdmimport -d -p "" -f file`, then import the output |
| Memory warning every 12 hours | Less than 10 GB of memory | Add memory and restart the Connection Server service |
| Pools or farms fail after vSphere changes | vSphere objects used by them were renamed | Don't rename vSphere objects in use; revert the name |

---

## See also

- [VMware Horizon — Common Issues](../common-issues/)
- [VMware vCenter — Known Issues](../../vcenter/troubleshooting/known-issues.md)
