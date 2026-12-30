---
tags:
  - netbackup
  - operations
description: "Upgrade to NetBackup 11.3 in the right order: Snapshot Manager, primary, media servers, clients. With checks before and after."
---
# NetBackup — Install and Upgrade

<div class="kb-summary">
How to upgrade without losing backups.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: right
s: "Snapshot\nManager"
p: "Primary\nserver"
m: "Media\nservers"
c: "Clients"
s -> p -> m -> c
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** root or a Windows administrator on each server, and a Cohesity account
- **Changes:** **an upgrade stops all backups and restores.** Agree on a change window
- **Names:** replace anything in `<angle_brackets>`, and `primary.example.com`, with your own values
- **Paths:** commands are for Linux. On Windows, `/usr/openv/netbackup/bin/` is `install_path\NetBackup\bin\`

For a new installation, see [Deploy](../../deploy/index.md).

## The Order

**Snapshot Manager, then the primary server, then media servers, then clients.** Never a client or media server before the primary.

You don't have to do all in one night. Older media servers and clients work with a newer primary. Check your versions in [the compatibility table](https://docs.cohesity.com/docs/netbackup/11.3/125240132-173933763-0/v13831909-173933763).

## Two Things That Stop the Upgrade

| Check | Why |
|---|---|
| Is **NBAC** set up? | 11.3 doesn't support it. **The upgrade fails.** Move to [roles](../../security/access-control/index.md) first |
| Do you still use the **Java Administration Console**? | It's gone. Learn the web UI before the upgrade, and remove the old console after it |

## Weeks Before

- [ ] Read the [release notes](https://docs.cohesity.com/docs/netbackup/11.3/103228346-174078045-0) and the [upgrade guide](https://docs.cohesity.com/docs/netbackup/11.3/125240132-173933763-0). If you come from an old version, read the notes of each release between
- [ ] Make a checklist for your platform on [SORT](https://sort.veritas.com/netbackup)
- [ ] Check operating systems, databases and vSphere in the [compatibility lists](https://support.cohesity.com/s/article/article-100040093)
- [ ] List your hotfixes. Is each one part of 11.3?
- [ ] Get the license file and the software. Compare the checksum
- [ ] Run the [database check](https://support.cohesity.com/s/article/article-100055151)
- [ ] On Linux: the database must not be on `btrfs`
- [ ] Free disk space: **twice the size** of the folder `/usr/openv/db/data`
- [ ] A [service user](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v149824635-174078201) that isn't root. The change to it can take long
- [ ] Do the whole upgrade once on a test system

## On the Day

**Primary server:**

1. Run a catalog backup. **It must end with status 0.** Copy its recovery files to a safe place, and check the passphrase
2. Stop new jobs: deactivate the policies. Wait for running jobs
3. Pause antivirus, or exclude the NetBackup folders
4. Close all NetBackup windows
5. Stop NetBackup:

    ```bash
    /usr/openv/netbackup/bin/bp.kill_all
    /usr/openv/netbackup/bin/bpps -x
    ```

6. In the folder with the new software, run `./install`. On Windows, start the installer. It first checks the server. **Stop if it reports a problem**
7. Look for a [maintenance release](https://sort.veritas.com/netbackup) of 11.3, and install it too
8. Start NetBackup if it isn't running: `bp.start_all`
9. Do the [checks](#check-it) below
10. Run a new catalog backup
11. Activate the policies

More: [before](https://docs.cohesity.com/docs/netbackup/11.3/125240132-173933763-0/v125240272-173933763), [Linux](https://docs.cohesity.com/docs/netbackup/11.3/125240132-173933763-0/v85637145-173933763), [after](https://docs.cohesity.com/docs/netbackup/11.3/125240132-173933763-0/v125240219-173933763).

!!! warning "Catalog backup during a mixed time"
    While media servers have different versions, send the catalog backup to a media server **with the version of the primary**. Don't choose *Any Available*.

**Each media server:** deactivate it, wait for its jobs, stop NetBackup, run `./install`, start, activate. One after the other. See [Upgrade media servers](https://docs.cohesity.com/docs/netbackup/11.3/125240132-173933763-0/v87445559-173933763).

**Clients:** use [VxUpdate](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v132503706-173916263), your software distribution, or `./install`. Start with ten that aren't important. Talk to the owners of databases first. See [About client upgrades](https://docs.cohesity.com/docs/netbackup/11.3/125240132-173933763-0/v137339349-173933763).

## Check It

```bash
cat /usr/openv/netbackup/bin/version
/usr/openv/netbackup/bin/bpps -x
/usr/openv/db/bin/nbdb_ping
/usr/openv/netbackup/bin/admincmd/nbdevquery -listdv -stype PureDisk -U
```

- [ ] The web UI opens, and people can sign in
- [ ] One backup of each kind works
- [ ] One restore works
- [ ] One copy to the second site works
- [ ] Scripts with the REST API still work

## Going Back

**There's no button to go back.** You install the old version again, and recover the catalog from the backup of step 1. Backups that were made after the upgrade are then missing from the catalog. So decide early: if the checks fail and support can't help within your time window, go back **before** new backups run.

A snapshot of a virtual primary server helps only if it was made while NetBackup was **stopped**. Delete it soon.

## See also

- [Release Notes](../../release-notes.md)
- [Recover the catalog](../backup-restore/index.md#recover-the-catalog)
- [Known Issues](../../troubleshooting/known-issues.md)
