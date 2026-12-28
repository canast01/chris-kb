---
tags:
  - operations
  - troubleshooting
search:
  boost: 1.5
description: "Common vSphere problems with their usual cause, the safe fix, and the old fixes that you should not use."
---
# Known Issues and Fix Patterns

<div class="kb-summary">
Common problems, their usual cause and the safe fix. Includes old fixes that you should **not** use.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: right

a: "Symptom"
b: "Read the log\nand the events"
c: "Smallest fix\nthat can work"
d: "Fixed?" {shape: diamond}
e: "Write down\nthe cause"
f: "Collect logs.\nSupport case"

a -> b -> c -> d
d -> e: yes
d -> f: no
```

## Before you begin

- **Access:** vCenter, and `root` on the vCenter appliance or host
- **Backup:** have a new vCenter backup before you change anything on vCenter
- **Impact:** restarting vCenter services stops logins, backups and automation for some minutes. VMs keep running

## Find your problem

| Symptom | Usual cause | Fix |
|---|---|---|
| Host *Not responding* | Network, DNS, port 902 or an agent | [Host Disconnected](host-disconnected.md) |
| Purple screen | Driver, firmware or hardware | [PSOD](../../topics/scenarios/psod-esxi-kernel-panic.md) |
| vSAN is almost full | Growth, snapshots or a rebuild | [vSAN is almost full](#vsan-is-almost-full) |
| vSAN object inaccessible | Too many hosts or disks are missing | [vSAN Degraded Objects](../runbooks/vsan-degraded-objects.md) |
| *503* or *no healthy upstream* | Certificate, full disk or a stopped service | [vCenter services](#vcenter-services-dont-run) |
| Nobody can log in | Time or STS certificate | [Login and Access](login-access-issue.md) |
| Port 5480 doesn't open | Service `applmgmt` is stopped | [Management page](#the-management-page-doesnt-open) |
| *Consolidation needed* | A backup left a snapshot behind | [Snapshot consolidation](../../topics/scenarios/vm-snapshot-consolidation-required.md) |

## vCenter services don't run

Look first:

```bash
service-control --status --all
df -h
```

**Not every service has to run.** These are normally stopped if you don't use them: `vmcam`, `vmware-imagebuilder`, `vmware-netdumper`, `vmware-rbd-watchdog`, `vmware-vcha` ([KB 328009](https://knowledge.broadcom.com/external/article/328009)).

1. **A disk is full?** Fix that first: [step 2 of the runbook](../runbooks/vcenter-outage.md#step-2-is-a-disk-full).
2. **A certificate has expired?** Services can't start then: [Certificate Issues](certificate-issue.md).
3. **One service has stopped?** Read its log, then start it:

    ```bash
    service-control --start <service>
    ```

4. **Still broken?** Restart all services. Expect some minutes without vCenter:

    ```bash
    service-control --stop --all && service-control --start --all
    ```

To restart one service, use `--stop` and then `--start`. Broadcom says that there is no `--restart` ([KB 328099](https://knowledge.broadcom.com/external/article/328099)).

## The management page doesn't open

The page on port 5480 needs the service `applmgmt` ([KB 378577](https://knowledge.broadcom.com/external/article/378577)):

```bash
service-control --status applmgmt
service-control --start applmgmt
```

If it doesn't start, check the certificates.

## The vCenter database doesn't start

Read the log:

```bash
tail -50 /var/log/vmware/vpostgres/postgresql.log
```

!!! danger "Don't run `pg_resetwal` as a normal fix"
    It throws away transaction logs and **can lose data**. Broadcom describes it only for damaged logs, after a **powered-off snapshot** of vCenter ([KB 313592](https://knowledge.broadcom.com/external/article/313592)).

    The same error, *could not locate a valid checkpoint record*, can have another cause: vCenter 8 may have mounted an old copy of the database disk ([KB 452866](https://knowledge.broadcom.com/external/article/452866)). A reset would be the wrong fix there.

    Open a support case first. The other way back is [your vCenter backup](../../products/vcenter/operations/backup-restore.md).

## vSAN is almost full

1. Check the thresholds: [vSAN Capacity Review](../runbooks/vsan-capacity-check.md).
2. See if a resync is running. It needs extra space for a while:

    ```bash
    esxcli vsan debug resync summary get
    ```

3. Look for old snapshots, and remove them **one at a time**, after asking the owner: [Snapshot Cleanup](../runbooks/snapshot-cleanup.md).
4. Add disks or a host.

!!! warning "Don't change RAID-5/6 to RAID-1 to save space"
    It's the other way round. RAID-1 keeps full copies and needs **more** space. The change also needs free space while it runs.

## Old fixes you shouldn't use

| Old advice | Why not |
|---|---|
| Delete all snapshots older than 3 days | A backup or a person may need them |
| `certificate-manager` *option 6 fixes all certificates* | Option 6 only replaces **solution user** certificates ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf)) |
| `dir-cli` to unlock the administrator | It's not an unlock. See [Login and Access](login-access-issue.md#the-account-is-locked) |
| Empty `vpxd.log` to free space | You lose the evidence, and the disk fills up again |
| Remove the host from vCenter and add it again | You lose its settings and history |

## Verify

- [ ] The symptom is gone, and the user confirms it
- [ ] No new alarms
- [ ] Backups run again
- [ ] The cause is written down: [RCA template](../runbooks/rca-template.md)

## See also

- [vCenter Outage Runbook](../runbooks/vcenter-outage.md)
- [vCenter troubleshooting](../../products/vcenter/troubleshooting/index.md)
- [Virtualization Troubleshooting](index.md)
