---
tags:
  - linux
  - operations
description: "Upgrade PostgreSQL: minor updates, major upgrades with pg_upgrade, checksum and extension checks, statistics, and how to go back."
---
# PostgreSQL — Install & Upgrade

<div class="kb-summary">
Install a minor update, or move to a new major version with `pg_upgrade` and a way back.

*Applies to: PostgreSQL 15 to 19 on RHEL and Ubuntu LTS*
</div>

```d2
direction: down
q: "Is the first number changing?" {shape: diamond}
a: "Minor update: install and restart"
b: "Major upgrade: test it on a copy"
c: "Back up and run the check"
d: "Stop, upgrade, start"
e: "Update the statistics"
f: "Check the apps"
q -> a: "No"
q -> b: "Yes"
b -> c
c -> d
d -> e
e -> f
a -> f
```

!!! note "What was checked"
    The facts come from the [PostgreSQL 19 documentation](https://www.postgresql.org/docs/current/) and the pgBackRest guides. Nothing here was run on a production server. Try commands on a test server first.

## Before you begin

- **Access:** root on the server and the `postgres` account
- **Changes:** get approval, agree on a time, and check that you have a tested backup
- **Names:** replace anything in `<angle brackets>` with your own value

## Which Versions You Can Move Between

- **Minor**, such as 18.6 to 18.7: the data files stay the same
- **Major**, such as 16 to 19: needs `pg_upgrade`, a dump and restore, or logical replication

**You can skip major versions.** `pg_upgrade` goes from 9.2 or later straight to the current one. Read the release notes for every version you skip. See [Version history](../release-notes.md) for support dates.

## Install a Minor Update

This is for the PostgreSQL project's packages on RHEL. Replace `16` with your version.

```bash
sudo dnf upgrade 'postgresql16*'
sudo systemctl restart postgresql-16
sudo -u postgres psql -c "SELECT version();"
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

The restart disconnects everyone. Update the replicas first, then the primary. Some minor releases need an extra step, so read the release notes.

## Get Ready for a Major Upgrade

1. Practice the whole upgrade on a copy of the server, and time it
2. Check that your apps, drivers and tools support the new version
3. Install the new version **and the same extensions** built for it
4. Check that the disk can hold a second copy of the data
5. Check whether the old server uses data checksums:

    ```bash
    sudo -u postgres psql -c "SHOW data_checksums;"
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

Both servers must match. From version 18, new servers have checksums **on**. If the old one says `off`, create the new one with them off:

```bash
sudo PGSETUP_INITDB_OPTIONS="--no-data-checksums" /usr/pgsql-19/bin/postgresql-19-setup initdb
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

If it says `on`, leave that option out when you go to 18 or later. For 17 or earlier, use `--data-checksums`.

**Don't copy the old `postgresql.conf` over the new one.** Some settings no longer exist. Move your own settings across one by one, and do the same for `pg_hba.conf`.

## Run the Check

This changes nothing, and the old server can stay up:

```bash
cd /var/lib/pgsql
sudo -u postgres /usr/pgsql-19/bin/pg_upgrade --check \
  --old-datadir /var/lib/pgsql/16/data \
  --new-datadir /var/lib/pgsql/19/data \
  --old-bindir /usr/pgsql-16/bin \
  --new-bindir /usr/pgsql-19/bin
```

```text title="Expected output"
*Clusters are compatible*
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

Always run the **new** version's `pg_upgrade`. Fix everything it reports, then check again.

## Upgrade

1. Stop the apps, and take a final backup
2. Stop both servers:

    ```bash
    sudo systemctl stop postgresql-16 postgresql-19
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

3. Run the command from the check again, but without `--check`. Add `--jobs` and the number of CPU cores
4. Start the new server, and stop the old one from starting by itself:

    ```bash
    sudo systemctl disable postgresql-16
    sudo systemctl enable --now postgresql-19
    ```

    ```text title="Expected output"
    Output varies by version. A blank result isn't a pass.
    ```

5. Run any scripts that `pg_upgrade` told you to run

Replicas need their own steps. Rebuild them from the new primary, or follow PostgreSQL's guide.

## Update the Statistics

Queries can be very slow until you do this. For version 18 and later:

```bash
sudo -u postgres /usr/pgsql-19/bin/vacuumdb --all --analyze-in-stages --missing-stats-only
sudo -u postgres /usr/pgsql-19/bin/vacuumdb --all --analyze-only
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

For version 17 and earlier, run `vacuumdb --all --analyze-in-stages`.

## Go Back

| How you upgraded | Can you start the old server again? |
|---|---|
| Copy (the default) | Yes. You lose anything written after the upgrade |
| `--link` | **Not once the new server has started.** Restore from backup |
| `--swap` | **Not after it says the old one isn't safe to start.** Restore from backup |

Keep the old data folder until the owner agrees that the new server is good.

## Verify

- `SELECT version();` shows the new version
- Every database opens, and the apps work
- Replicas are connected, and a new full backup finished

## See also

- [PostgreSQL — Backup and restore](backup-restore.md)
- [PostgreSQL — Deploy](../deploy/index.md)
- [pg_upgrade (postgresql.org)](https://www.postgresql.org/docs/current/pgupgrade.html)
