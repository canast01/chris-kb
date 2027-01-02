---
tags:
  - linux
  - troubleshooting
search:
  boost: 1.5
description: "How to get help for MySQL and MariaDB: what not to touch when InnoDB is damaged, what to collect, and how to open a case."
---
# MySQL / MariaDB — Escalation

<div class="kb-summary">
What to leave alone, what to collect, and where to get help for MySQL and MariaDB.

*Applies to: MySQL 8.x · MariaDB 10.6 / 10.11 / 11.x on RHEL / Ubuntu LTS*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
s: "1. Stop changing things"
c: "2. Collect logs\nand write the story"
o: "3. Open the case"
p: "Production down?\nAlso call"
s -> c -> o -> p
```

## Before you begin

- **Rights:** `root` in the database, and `sudo` on Linux
- **A support contract** with Oracle, MariaDB or Percona, and a login that works
- **Find your last good backup now**

!!! danger "Logs can contain secrets"
    Logs and query lists can hold passwords, keys and customer data. Ask your security team what you may send. Use only the upload of the case, never email or chat. Was a password sent by mistake? Tell the security team at once, and change it.

## 1. Don't Make It Worse

| Don't | Do |
|---|---|
| Start it again and again, when it always crashes | Stop it, and **copy the whole data folder**. Then look for the cause |
| Delete `.ibd`, `ibdata1` or redo log files | This is your data |
| Delete binary logs (`PURGE`) | You need them to go back to a point in time |
| **Skip** a replication error, such as 1062 or 1032 | The replica is different from the source. Skipping hides it. Find out why, or build the replica again |
| Use `innodb_force_recovery` with **4 or more** | Read the next part |

### InnoDB Doesn't Start

`innodb_force_recovery` starts a damaged server, so that you can **save the data**. It's not a repair.

1. Copy the data folder, while the server is off.
2. Set it to **1** in the configuration, and start. If that fails, try 2, then 3.
3. Save everything with `mysqldump`.
4. Build a new, empty server, and load the data there. Remove the setting.

| Value | Risk |
|---|---|
| 1 to 3 | Quite safe. Only data on damaged pages is lost |
| **4 to 6** | **Can damage the data for ever.** Only on a copy, and with an expert |

Sources: [MySQL](https://dev.mysql.com/doc/refman/8.4/en/forcing-innodb-recovery.html), [MariaDB](https://mariadb.com/docs/server/server-usage/storage-engines/innodb/innodb-troubleshooting/innodb-recovery-modes).

## 2. Collect

These commands only read. They ask for the password each time:

```bash
mkdir -p /tmp/case && chmod 700 /tmp/case && cd /tmp/case
mysql -u root -p -e "SELECT VERSION(); SHOW GLOBAL VARIABLES;" > settings.txt
mysql -u root -p -e "SHOW ENGINE INNODB STATUS\G" > innodb.txt
mysql -u root -p -e "SHOW FULL PROCESSLIST;" > sessions.txt
# On a replica. MariaDB before 10.5: SHOW SLAVE STATUS
mysql -u root -p -e "SHOW REPLICA STATUS\G" > replica.txt
# Where is the error log?
mysql -u root -p -e "SHOW VARIABLES LIKE 'log_error';"
# Did Linux stop it, because the memory was full?
sudo dmesg -T | grep -i "out of memory" > memory.txt
df -h > disk.txt
```

**Who blocks whom?**

=== "MySQL 8"

    ```sql
    SELECT wait_age, waiting_pid, waiting_query, blocking_pid, blocking_query
    FROM sys.innodb_lock_waits;
    ```

=== "MariaDB"

    ```sql
    SELECT r.trx_mysql_thread_id AS waiting_pid, r.trx_query AS waiting_query,
           b.trx_mysql_thread_id AS blocking_pid, b.trx_started AS blocker_started
    FROM information_schema.INNODB_LOCK_WAITS w
    JOIN information_schema.INNODB_TRX r ON r.trx_id = w.requesting_trx_id
    JOIN information_schema.INNODB_TRX b ON b.trx_id = w.blocking_trx_id;
    ```

Add the error log from the time of the problem.

**Write down the story.** This saves the most time:

```text
Product and exact version:
Problem, in one sentence:
Started at (with time zone):
Last time it worked:
What changed in the 24 hours before:
What we tried, and what happened:
Who and what is affected:
```

## 3. Open the Case

| Company | Where | First answer, when production is down |
|---|---|---|
| Oracle (MySQL) | [support.oracle.com](https://support.oracle.com/) | About 1 hour |
| MariaDB | [support.mariadb.com](https://support.mariadb.com/) | 15 or 30 minutes |
| Percona | [my.percona.com](https://my.percona.com/) | In your contract |

1. Title: what is broken, and for how many. Example: *MySQL 8.4: server does not start after a disk error, shop is down*
2. Choose the severity, and paste your story. Upload the files.
3. **Production is down?** Choose severity 1, and also call. Somebody on your side must be reachable all the time.

Sources: [Oracle](https://www.oracle.com/a/ocom/docs/support-process-guide-hardware-software-120319.pdf), [MariaDB](https://mariadb.com/wp-content/uploads/2026/10/MariaDB_Support_Policy_2026-11-03.pdf). The times are for the first answer, not for the repair.

## Verify resolution

- [ ] The server runs for an hour without a restart
- [ ] `innodb_force_recovery` is **gone** from the configuration
- [ ] On each replica, both threads say `Yes`, and the delay is near 0
- [ ] The disk has more than 20% free
- [ ] A **new backup** exists, and the program works
- [ ] The cause is written down, and who prevents it next time

## See also

- [MySQL — Diagnostics](diagnostics.md)
- [MySQL — Common Issues](common-issues.md)
