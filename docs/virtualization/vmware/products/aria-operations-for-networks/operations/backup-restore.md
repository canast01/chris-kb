---
description: "Aria Operations for Networks 6.14 backup and restore: scope, targets, CLI and API methods, and restore rules, from Broadcom's documentation."
tags:
  - aria-networks
  - operations
  - vmware
---
# Aria Operations for Networks — Backup and Restore

<div class="kb-summary">
Backing up Aria Operations for Networks 6.14 following Broadcom's guide: configuration-only backups to local storage (last five), SSH or FTP servers, started with the backup-restore CLI command or the settings/backup API; restores go to a fresh deployment of the same version.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Before you begin

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system.

- Backups cover **configuration only**, not flows or application data.
- Only Admin (API) and Console (CLI) users can configure backup and restore; Auditors can only see that it exists.
- Restore needs the **same version** and a **fresh deployment**; snapshot the VMs first.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Config file\non platform node"
n_b: "backup-restore backup\n--action add"
n_c: "Local, SSH\nor FTP"
n_a -> n_b
n_b -> n_c
```

## Targets

| Target | Detail |
|---|---|
| Local | Default directory `/var/lib/backup-restore`; keeps the five latest backups |
| SSH or FTP server | Configured in the backup configuration file |

## Run a Backup

1. Create a backup configuration file (JSON, for example `{"backup_file_server_type":"LOCAL"}`) on a platform node,
   as the guide describes.
2. As `consoleuser` on the same node: `backup-restore backup --action add --path <config-file-path>`.
3. Check it with `backup-restore backup --action status`; `get`, `update` and `delete` manage the configuration.
4. Or use the API's `settings/backup` endpoint with the configuration as the JSON body.

## Failures

Backup failures show on the Infrastructure page's Overall Health; you can also set a Platform Health alert for them.

## Verify

- A backup appears on the target and the status shows success

---

## See also

- [AON Operational Procedures](../procedures/)
- [vRNI Common Issues](../../troubleshooting/common-issues/)
- [vRNI Health Checks](../health-checks/)
