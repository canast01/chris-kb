---
tags:
  - commvault
  - troubleshooting
  - known-issues
description: "Known limits and traps in Commvault 11.40 to 11.46: old clients, AVX, releases of MediaAgents, empty VM groups, locks and tokens."
---
# Commvault — Known Issues

<div class="kb-summary">
Traps that Commvault itself describes, and how to avoid them.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: right
u: "Before an\nupgrade"
d: "In daily\nwork"
l: "With locked\ncopies"
r: "In an\nemergency"
u -> d -> l -> r
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.


These come from Commvault's own guides. For errors in single releases, look at the notes of each maintenance release, on [Commvault's release page](https://documentation.commvault.com/11.46/software/commvault_software_releases_release_types_and_release_tracks.html).

## Upgrades

| What happens | Since | What to do |
|---|---|---|
| Clients on 11.24 or older lose the connection to the CommServe | 11.40 | [Upgrade them first](../operations/install-upgrade/index.md#before-the-upgrade) |
| The CommServe doesn't work on a processor without AVX | 11.40 | Change the CPU setting of the virtual machine |
| The CommServe restarts in the middle of the upgrade, even if you said no | All | Plan it. Don't run other things on this server |
| The installer has no new CommServe for Windows | 11.40 | Use Linux |
| A failover cluster needs SQL Server 2022 CU11 | See [the guide](https://documentation.commvault.com/11.44/commcell-console/upgrading_commserve_computer.html) | Upgrade SQL Server on all nodes first |
| Backups fail, because MediaAgents of one deduplication database have different releases | All | Upgrade them together |
| Installing on Linux from the CommServe doesn't work | See [the guide](https://documentation.commvault.com/11.44/software/enable_push_install_feature_for_linux_and_unix_servers.html) | It's off, because it needs weak SSH ciphers. Install locally |

## Daily Work

| What happens | What to do |
|---|---|
| A job is *Completed*, but saved no machine | **Allow empty content** is on in the **first** VM group of each hypervisor. Watch the number of machines |
| Two-factor is on, but people with single sign-on don't need a code | Turn it on in the identity provider |
| Old backups stay longer than you set | [Cycles count too](../architecture/how-it-works/index.md#when-data-disappears) |
| Commvault shows no size for S3 storage | S3 doesn't tell it. Watch the cost at the provider |
| All tokens of a script are gone | An old token pair was used again. Make a new one |
| Unity and PowerScale snapshots can't be reverted | Restore from a backup copy |

## Locked Copies

| What happens | What to do |
|---|---|
| The storage needs much more space than before | It's normal. Test the size first |
| Backups stop, because the deduplication database was offline for more than 5 days | With *Flex lock*, repair it within 5 days |
| Jobs fail, because the lock time is above the limit of the storage | Allow at least 20 days more than the retention |
| Errors when backups of the deduplication database or the index are deleted | Don't put them on a locked copy |

More: [Storage lock](https://documentation.commvault.com/11.44/software/configuring_storage_lock.html).

## In an Emergency

| What happens | What to do |
|---|---|
| Data is missing after going back to a VM snapshot of the CommServe | Never do this. Use the [DR backup](../operations/backup-restore/index.md#recover-the-commserve) |
| Services don't start after a DR restore | The new server had an **older** release. Install the same one, or a newer one |
| Job numbers jump up after a DR restore | This is on purpose |
| Backups wait after a DR restore | The deduplication databases are being compared. Wait |
| The passphrase is lost | The data can't be restored. [Keep it in two places](../security/encryption/index.md#dont-lose-the-keys) |

## See also

- [Common Issues](common-issues/index.md)
- [Install and Upgrade](../operations/install-upgrade/index.md)
- [Release Notes](../release-notes.md)
