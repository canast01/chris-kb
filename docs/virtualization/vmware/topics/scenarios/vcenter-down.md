---
tags:
  - scenarios
  - vcenter
  - vmware
  - vsphere-8
description: "vCenter does not answer: what keeps working, how to find the layer that failed, and which fix belongs to it."
---
# vCenter Down / Unreachable

<div class="kb-summary">
vCenter doesn't answer. Find out which layer failed, then use the fix for that layer.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

**This isn't a VM outage.** Running VMs keep running, and HA still restarts them after a host failure ([KB 416349](https://knowledge.broadcom.com/external/article/416349)). So take the time to find the cause.

This page helps you find the cause. The commands are in the [vCenter Outage Runbook](../../operations/runbooks/vcenter-outage.md).

```d2
direction: down

a: "vSphere Client\ndoesn't work"
b: "Does ping and port 5480\nanswer?" {shape: diamond}
c: "VM, host, network\nor DNS problem"
d: "Can you see the\nlogin page?" {shape: diamond}
e: "Disk full, or a\nservice stopped"
f: "Login fails: time,\ncertificate or directory"

a -> b
b -> c: no
b -> d: yes
d -> e: no
d -> f: "yes, but\nlogin fails"
```

## What still works?

| | While vCenter is down |
|---|---|
| Running VMs | Keep running |
| Storage and vSAN | Keep running. You don't see alarms or health in vCenter |
| vSphere HA | Restarts VMs after a host failure, but without checking affinity rules |
| vMotion, DRS, templates, new permissions | Not available |
| Backup jobs | Usually fail, because they log in to vCenter. Tell the backup team |
| One host | Manage it at `https://<host>/ui` |

## What do you see?

| You see | Likely cause | Go to |
|---|---|---|
| No ping, no page on port 5480 | The VM is off, its host failed, or a network or DNS problem | [Runbook, step 1](../../operations/runbooks/vcenter-outage.md#step-1-can-you-reach-it) |
| Port 5480 works, the client doesn't | A full disk or a stopped service | [Step 2](../../operations/runbooks/vcenter-outage.md#step-2-is-a-disk-full), [step 3](../../operations/runbooks/vcenter-outage.md#step-3-are-the-services-running) |
| *503* or *no healthy upstream* | Services are still starting, or one failed ([KB 344201](https://knowledge.broadcom.com/external/article/344201)) | [Step 3](../../operations/runbooks/vcenter-outage.md#step-3-are-the-services-running) |
| Login page works, every login fails | Wrong time, or an expired certificate | [Time problems](ntp-drift-sso-certificate.md), [certificates](certificate-expiry-rotation.md) |
| Only domain users can't log in | Active Directory, its certificate, or time | Log in with `administrator@vsphere.local` |
| It broke during an upgrade | The upgrade | [Upgrade failure](vcenter-upgrade-failure.md) |
| vCenter HA is in use | One copy may have taken over | [vCenter HA](vcenter-ha-failover.md) |

## Read before you restart

Restarting everything can hide the cause. Do these first:

1. Write down the exact error and the time.
2. Save the list of services: `service-control --status --all`
3. Check the disks: `df -h`
4. Look at the last errors of the main service:

    ```bash
    grep -iE 'error|fatal' /var/log/vmware/vpxd/vpxd.log | tail -50
    ```

5. Collect a [support bundle](../../operations/runbooks/evidence-collection.md) if you will need Broadcom.

!!! danger "Don't do this"
    - **Don't delete log or database files** to free space. Follow the Broadcom article for that disk ([KB 318953](https://knowledge.broadcom.com/external/article/318953)).
    - **Don't kill vCenter processes** with `kill -9`. Use `service-control`.
    - **Don't revert an old snapshot.** Hosts, vSAN and distributed switches have moved on since then.
    - **Don't start a restored copy** while the old vCenter is still on.

## If you have to restore

Restore the file-based backup when support agrees that repair isn't possible. Steps: [vCenter backup and restore](../../products/vcenter/operations/backup-restore.md). You need the backup's location, its password, and the installer of the **same** version.

## Verify

- [ ] You can log in with a local and with a domain account
- [ ] The services that normally run are running again
- [ ] All hosts are **Connected**
- [ ] Backup, monitoring and other connected products work again
- [ ] The cause is written down

## Prevent it

- A daily file-based backup, and a restore test: [vCenter Backup](../../operations/runbooks/vcenter-backup.md)
- Alerts for disk space, certificates and time
- Write down which host and datastore the vCenter VM uses

## See also

- [vCenter Outage Runbook](../../operations/runbooks/vcenter-outage.md)
- [ESXi host disconnected](esxi-host-disconnected.md)
- [Scenarios](index.md)
