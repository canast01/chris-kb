---
tags:
  - dr
  - troubleshooting
  - backup
search:
  boost: 1.5
description: "Find out why a backup failed: first questions, VMware snapshots and changed block tracking, Windows VSS, repository space and network, plus NetBackup and Commvault commands."
---
# Backup Failures

<div class="kb-summary">
Find the cause of a failed backup, whichever product you use. Start with the first error in the job log. Later errors are often only consequences.

*Applies to: Veeam Backup & Replication 12 and 13 · NetBackup 10 and 11 · Commvault 11.x · vSphere 8 and 9*
</div>

## Before you begin

- **Access:** the backup console, and the affected server or vCenter
- **Collect:** the job name, start time, the **first** error, and the last good backup
- **Ask:** is it one system, one server or everything? What changed?
- **Remember:** a system without a fresh backup is at risk. Tell its owner if it takes more than a day

!!! danger "Many failures at once can be an attack"
    Jobs or restore points that someone deleted, retention that suddenly changed, or encrypted files on the repository: **don't try to repair it**. Disconnect the backup storage, stop the pruning, and call the security team.

---

## Where to start

```d2
direction: down

j: "Read the first error in the job log"
w: "How many systems fail?" {shape: diamond}
all: "Repository full or offline?\nBackup server, network, password"
one: "Which step failed?" {shape: diamond}
sn: "Snapshot\nsee VMware or VSS"
co: "Connection\nname, port, password"
rd: "Reading or writing\ndisk or storage errors"

j -> w
w -> all: "All"
w -> one: "One"
one -> sn
one -> co
one -> rd
```

---

## VMware: snapshots

**"Unable to create snapshot" or "consolidation needed":**

1. In the vSphere Client, open the VM and its **Snapshots** tab.
2. Check the free space of the datastore. Without space, neither snapshots nor consolidation work.
3. Make sure no backup of this VM is running. A backup server can hold a lock on the disk files.
4. If it says that consolidation is needed, click **Consolidate**. A large snapshot takes long and makes the VM slower, so choose a quiet time.

Don't delete snapshot files in the datastore yourself. That can destroy the VM's data.

**Changed block tracking (CBT)** tells the backup which blocks are new. If it's unreliable, the backup reads everything and takes much longer. A single warning isn't a problem. If it keeps coming back, reset CBT with [Broadcom's steps](https://knowledge.broadcom.com/external/article/339974/resetting-changed-block-tracking-for-vmw.html). They need a VM without snapshots. The next backup reads all disks.

---

## Windows: VSS

VSS makes databases and applications consistent for the backup. Each application has a **writer**.

```cmd
rem Every writer should say: State: [1] Stable, Last error: No error
vssadmin list writers

rem How much space do shadow copies have?
vssadmin list shadowstorage
```

1. Look in the **Application** log for events from `VSS`, and from the application itself, at the time of the backup.
2. Run the backup again when the server is less busy. Many errors are timeouts.
3. Still failed? Restart the **service that owns the writer**, or the server.

!!! warning "Restarting a writer's service stops the application"
    For the SQL Server writer, restart only **SQL Server VSS Writer** (`SQLWriter`). It doesn't stop the databases. The Exchange writer runs inside Exchange, so its restart interrupts mail. Plan that with the owner. Never restart a list of services blindly.

---

## Repository and network

```bash
# Linux repository: space, inodes, errors, and is it still writable?
df -h <mount>
df -i <mount>
dmesg -T | grep -iE 'error|read-only' | tail
```

```powershell
# From the backup server: 6162 is the Veeam Data Mover, 6160 the installer service.
# The backup data itself uses ports from 2500 to 3300
Test-NetConnection <repository> -Port 6162
Test-NetConnection <windows-server> -Port 6160
```

- **Full:** find out why it grew first. New systems? A full backup outside the plan? Longer retention? Then extend it, or change retention with the owner's approval. **Don't delete backup files by hand.** You can break the whole chain.
- **Slow:** test the network with `iperf3` between both ends, then compare with the speed of the storage.
- Ports 2500 to 3300 only answer while a job is running, so a failed test there doesn't mean much.

---

## NetBackup

The commands are in `/usr/openv/netbackup/bin/admincmd/` on the primary server.

```bash
# What does this status mean, and what does the vendor recommend?
bperror -S <status> -r

# Failed jobs and problems of the last 24 hours
bperror -U -problems -hoursago 24
bperror -U -backstat -by_statcode -hoursago 24

# One job
bpdbjobs -report -jobid <job-id>

# Can the server reach the client?
bptestbpcd -client <client> -verbose
```

| Status | Meaning | Look at |
|---|---|---|
| 1 | Partially successful | Files that were open or skipped. Is anything important among them? |
| 13 | File read failed | Network, disk errors on the client, snapshot |
| 23, 24, 40 | Socket read or write failed, connection broken | Network, firewall, client process |
| 41 | Network connection timed out | Slow client, idle timeout of a firewall |
| 58 | **Can't connect to client** | Name resolution, firewall (port 1556), client service |
| 59 | Access to the client was not allowed | The server list on the client |
| 83, 84 | Media open or write error | Disk pool, tape, drive |
| 96 | No media available | New or expired tapes |
| 99 | NDMP backup failure | The NAS and its NDMP sign-in |
| 129 | Disk storage unit is full | Space, retention, cleanup |
| 156 | Snapshot error | VSS or VMware snapshot |
| 196 | The backup window closed before it started | Too many jobs, or the window is too short |

---

## Commvault

```bash
# Sign in first: qlogin

# Active jobs that wait or hang
qlist job -js Pending
qlist job -js Waiting

# One job, with the reason for its failure
qlist job -j <job-id> -co r

# Failed backups of one subclient
qlist jobhistory -c <client> -a <agent> -i <instance> -b <backupset> -s <subclient> -js Failed
```

- In the **Job Controller**, show the column **Error Code**. A click on the code opens the matching articles on the support website.
- Right-click a job, then **View Logs**, to see the log lines for that job only.
- Commvault uses ports **8400** and **8403** between its servers and clients.

---

## When to call the vendor

- An important system has missed two backups in a row
- Restore points or parts of the catalog are missing or damaged
- A restore fails, even if the backup was fine
- The same error comes back after you removed its cause

Have ready: the version, job log, time of the first failure, what changed, and what you've tried.

---

## Verify resolution

- [ ] Run the job again, and check that it ends **without warnings**
- [ ] Check that the new restore point is there, with a plausible size
- [ ] Restore one file from it
- [ ] Check the next scheduled run too
- [ ] Were other systems affected? Is an alert missing?

---

## Sources

- Microsoft: [VSS writer errors](https://learn.microsoft.com/windows/win32/vss/writer-errors-and-vetoes)
- Broadcom: [consolidating snapshots](https://knowledge.broadcom.com/external/article/316575)
- Veeam: [ports](https://helpcenter.veeam.com/docs/vbr/userguide/used_ports.html)
- NetBackup: [status codes](https://docs.cohesity.com/docs/pdf/44037985-172150393-1) and [commands](https://docs.cohesity.com/docs/pdf/15263389-170177412-1)
- Commvault: [qlist job](https://documentation.commvault.com/11.44/commcell-console/qlist_job.html), [job information](https://docs.commvault.com/11.46/commcell-console/viewing_additional_job_information_in_job_controller.html) and [ports](https://documentation.commvault.com/11.40/software/port_requirements_for_commvault.html)

## See also

- [Backup Validation](../../backup-validation/index.md)
- [Failover Problems](../known-issues.md)
- [Veeam — Known Issues](../../../products/veeam/troubleshooting/known-issues.md)
