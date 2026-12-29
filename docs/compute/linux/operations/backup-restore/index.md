---
tags:
  - linux
  - operations
description: "Back up Linux files and settings with rsync, tar or Veeam Agent, restore them safely, and test that the backups work."
---
# Linux — Backup & Restore

<div class="kb-summary">
Back up files and settings, get them back, and prove that the backup works.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: down
q: "What do you need back?" {shape: diamond}
a: "Copy the files back"
b: "Use the database's own restore"
c: "Boot the recovery media"
q -> a: "Files or settings"
q -> b: "A database"
q -> c: "The whole server"
```

!!! note "What was checked"
    The facts come from the [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9) and [Ubuntu Server](https://documentation.ubuntu.com/server/) documentation. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`
- **Changes:** a restore can replace newer data. Restore to a new folder first
- **Names:** replace anything in `<angle_brackets>` with your own value

## Which tool?

| You want to protect | Use |
|---|---|
| Files and settings | `rsync` or `tar`, or your backup product |
| A database | Its own backup tool. A plain copy of a running database usually can't be restored. See [PostgreSQL](../../postgresql/operations/backup-restore.md) and [MySQL](../../mysql/operations/backup-restore.md) |
| The whole server | A backup product that can rebuild the machine, such as Veeam Agent, or your hypervisor's backup |

A virtual machine snapshot isn't a backup. It usually sits on the same storage as the server.

## Copy Files with rsync

Try it first. `-n` only shows what would be copied:

```bash
rsync -aHAXn --itemize-changes <source_folder>/ <backup_server>:<backup_folder>/
```

If the list is right, run it without `-n`:

```bash
rsync -aHAX <source_folder>/ <backup_server>:<backup_folder>/
echo $?
```

The last line should be `0`. `-A` and `-X` keep access lists and SELinux labels.

!!! danger "A mirror isn't a backup"
    With `--delete`, rsync also removes files from the copy when they're gone from the server. A file deleted by mistake is then lost in both places. Keep dated copies as well.

### Keep dated copies

`--link-dest` makes a new folder each day. Files that didn't change share space with the last copy. Run this **on the backup server**:

```bash
today=<backup_folder>/$(date +%F)
rsync -aHAX --link-dest=<backup_folder>/latest <server>:<source_folder>/ "$today"/ \
  && ln -sfn "$today" <backup_folder>/latest
```

`latest` only moves if the copy worked.

## Save the Settings

```bash
umask 077
tar --acls --xattrs --selinux -czf <backup_folder>/etc-$(hostname -s)-$(date +%F).tar.gz /etc
```

This file holds password hashes and private keys. Encrypt it, and limit who can read it.

Save the list of packages too:

```bash
rpm -qa | sort > <backup_folder>/packages.txt          # RHEL and Rocky
dpkg --get-selections > <backup_folder>/packages.txt   # Ubuntu
```

## Restore Files

1. Unpack to a **new** folder:

    ```bash
    mkdir <restore_folder>
    tar --acls --xattrs --selinux -xzf <backup_file> -C <restore_folder>
    ```

2. Compare the restored file with the live one:

    ```bash
    diff <restore_folder>/etc/<file> /etc/<file>
    ```

3. Keep a copy of the live file, then put the restored file in its place.
4. On RHEL and Rocky, set the SELinux label:

    ```bash
    restorecon -v /etc/<file>
    ```

5. Check the settings and restart the service.

## Veeam Agent for Linux

These commands are for a standalone agent. If a Veeam server manages the agent, use the Veeam console.

```bash
veeamconfig job list
veeamconfig job start --name <job_name>
veeamconfig session list
veeamconfig session info --id <session_id>
```

`State` should end as `Success`. If it doesn't, read the log:

```bash
veeamconfig session log --id <session_id>
```

### Get files back

1. Find the backup:

    ```bash
    veeamconfig backup list --all
    ```

2. Mount it in an empty folder:

    ```bash
    mkdir -p /mnt/backup
    veeamconfig backup mount --id <backup_id> --mountdir /mnt/backup
    ```

3. Copy the files you need to a new folder.
4. Unmount it. Use the session ID that the mount command showed:

    ```bash
    veeamconfig session stop --id <session_id>
    ```

To go back to an older day, [mount a restore point](https://helpcenter.veeam.com/docs/agentforlinux/userguide/files_restore_cmd_point.html) instead.

### Rebuild a whole server

You need the Veeam recovery media, so make it **before** you need it. If the server has special drivers, [make your own](https://helpcenter.veeam.com/docs/agentforlinux/userguide/recovery_media_create_cmd.html).

An older version of this page used commands that Veeam doesn't document, such as `recoverypoints`. Don't use old copies.

## Test the Backup

A backup that was never restored is only a hope. At least every three months:

1. Restore to a test server that can't reach production.
2. Start the application, and ask its owner to check it.
3. Write down how long it took.

## Verify

- The last backup finished without errors, and its date is right
- There's a copy in another place that the server can't change or delete
- The last restore test worked

## See also

- [Install and upgrade](../install-upgrade/index.md)
- [Procedures](../procedures/index.md)
- [Encryption](../../security/encryption/index.md)
