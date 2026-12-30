---
tags:
  - commvault
  - troubleshooting
description: "Fix common Commvault problems: servers that can't be reached, waiting jobs, MediaAgents offline, full storage, deduplication database, copies and VMware."
---
# Commvault — Common Issues

<div class="kb-summary">
The most common problems, what they mean, and what to do.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: down
j: "Job isn't good"
r: "Read its reason"
n: "Can't connect"
w: "Waiting,\npending"
s: "Storage"
v: "VMware"
j -> r
r -> n
r -> w
r -> s
r -> v
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a Commvault role that sees jobs and storage. Root or administrator on the server with the problem
- **Changes:** the commands here only read, unless a warning says something else
- **Names:** replace anything in `<angle_brackets>`, and `commandcenter.example.com`, with your own values
- **Menus:** paths such as **Manage > Plans** are in the Command Center, the web interface. Your menus can differ a little, depending on your rights

**First, always:** **Monitor > Jobs**, open the job, and read the reason. Is it one server or all? If all, look at the CommServe, the MediaAgent and the storage first.

## A Server Can't Be Reached

**Manage > Infrastructure > Servers**, menu of the server, **Check readiness**. The answer tells you where to look:

| Message | Cause | What to do |
|---|---|---|
| `CommServe could not resolve the client name` | DNS | Correct the name in DNS. Test it from the CommServe |
| `Source could not resolve the destination` | DNS between two servers | Each must find the other by name |
| `Services on destination are down` | The Commvault service isn't running | Start it, see below |
| `Connect failed`, `Connect timed out` | Network or firewall | Test ports 8400 and 8403, see below |
| `Firewall connect failed` | The network settings are old | Send them again from the CommCell Console: **All Tasks > Push Network Configuration** |
| `Authentication failed` | The passwords on both sides differ | Commvault support can help. Don't guess |

```bash
commvault -all list
commvault -all start
nc -zv <commserve> 8403
```

More: [All messages](https://documentation.commvault.com/11.44/commcell-console/commcell_readiness_report_error_codes_and_solutions.html), [network problems](https://documentation.commvault.com/11.44/commcell-console/troubleshooting_for_network_routes.html).

**A copied virtual machine:** two servers with the same Commvault name can't work together. Give the copy a new name.

## A Job Is Waiting or Pending

| Status | Meaning | What to do |
|---|---|---|
| Queued | Another job for the same data runs | Wait. If the other one hangs, look there |
| Waiting | No free resource | Is a MediaAgent in maintenance mode? Is the storage offline? |
| Pending | A step failed. Commvault tries again | Read the reason, and solve it. The job goes on by itself |
| Suspended | **A person stopped it** | Ask why. Then **Resume** |

If **all** jobs wait, look at the disk of the CommServe, at a [blackout window](https://documentation.commvault.com/11.44/software/creating_blackout_window.html), and at the state of the deduplication database.

## A MediaAgent Is Offline

1. Is the server on?
2. Is it in maintenance mode? Someone may have forgotten it
3. On the server: do the services run, and is the disk full?

    ```bash
    commvault -all list
    df -h
    ```

4. **Check readiness**
5. Was it just updated? All MediaAgents of one deduplication database need the same release

## The Storage Is Full or Offline

- **Offline:** can the MediaAgent open the folder or share? Then **Validate** it. See [Storage](../../operations/procedures/index.md#storage)
- **Full:** see [Storage](../../operations/procedures/index.md#storage). **Never delete files by hand**
- `Media capacity is low`: there's less space than the last job needed. Act today

## The Deduplication Database Is Offline

1. **Wait first.** Commvault repairs it by itself, from its last backup. Look for that job
2. Look at the SSD: is it full, slow or broken?

    ```bash
    df -h
    dmesg | tail -50
    ```

3. **In maintenance mode?** Then Commvault compares it with the CommServe. This is normal after a DR restore. Jobs wait in this time
4. If the repair fails, open a case

!!! danger "Don't seal it, and don't delete it, to get rid of the error"
    After sealing, everything is stored again, and the storage can become full. Restores work without the database, so **you have time to ask support.**

More: [How the repair works](https://documentation.commvault.com/11.44/commcell-console/deduplication_database_recovery.html), [resync](https://documentation.commvault.com/11.44/commcell-console/resynchronizing_deduplication_database.html).

## The Second Copy Fails

| Code | Meaning | What to do |
|---|---|---|
| MM2000 | The two MediaAgents have different releases | Bring both to the same release |
| MM2001 | Waiting for a resource | It goes on by itself |
| MM2002 | More than 100 copy jobs at once use up the memory | Install the newest maintenance release. Start fewer at a time |

**It's always behind?** Then the network or the MediaAgent is too slow for the amount. More: [Copy problems](https://documentation.commvault.com/11.44/commcell-console/auxiliary_copy_troubleshooting.html), [good settings](https://documentation.commvault.com/11.44/commcell-console/auxiliary_copy_best_practices.html).

## VMware

**No machine in the backup.** The rule finds nothing, or the vCenter account can't see the machines. Open the VM group, and look at the preview of its content. Rights must also count for the objects below. See [the rights that are needed](https://documentation.commvault.com/11.44/commcell-console/permissions_for_vsphere_custom_user_accounts.html).

**One machine fails:**

1. Does a snapshot by hand in vCenter work? Then remove it again
2. Are there old snapshots on the machine, or is the datastore full?
3. Is another backup program working on the same machine?

**The certificate check fails only sometimes,** on a Linux access node: it doesn't know the CA of your vCenter. Add the CA to the system. Don't turn off the check. See [the steps](https://documentation.commvault.com/11.44/software/configure_and_validate_backups_for_vmware_vsphere_vms.html).

**It's slow.** Look in the job which way it reads. *NBD* goes through the network. See [the ways to read](../../architecture/how-it-works/index.md#vmware).

## You Can't Sign In

- **Everybody:** is the CommServe running? Is its disk full?
- **Only people with single sign-on:** the identity provider, or its certificate. Use the local administrator
- **One person:** locked after wrong passwords, or a new phone without the code. An administrator can help
- **A script:** the token has expired. See [Scripts](../../operations/scripts/index.md#if-it-doesnt-work)

## See also

- [Diagnostics](../diagnostics/index.md)
- [Known Issues](../known-issues.md)
- [Escalation](../escalation/index.md)
