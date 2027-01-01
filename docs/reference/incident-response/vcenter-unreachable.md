---
tags:
  - vmware
  - vcenter
  - incident-response
description: "First actions when vCenter does not answer: what still works, how to find the failed layer, and what not to do before the cause is known."
---
# INC-001: vCenter Server Unreachable

<div class="kb-summary">
vCenter doesn't answer. The VMs keep running, so you have time to look before you restart anything.

*Applies to: vSphere 8 and 9*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Does https://vcenter:5480\nopen?" {shape: diamond}
b: "Is the vCenter VM on?\nLook on its ESXi host" {shape: diamond}
c: "Power it on"
d: "Network or DNS"
e: "Disk full?\nService stopped?\nCertificate expired?"
a -> e: "yes"
a -> b: "no"
b -> c: "off"
b -> d: "on"
```

| Works | Doesn't work |
|---|---|
| Running VMs, storage, vSAN | vMotion, DRS, new VMs from templates |
| HA still restarts VMs after a host failure | Backup jobs usually fail. Tell the backup team |
| Each host at `https://<host>/ui` | Automation and monitoring that log in to vCenter |

## First Ten Minutes

1. **Try another computer** and the full name of vCenter, not a bookmark.
2. **Check DNS in both directions.** Both answers must match:

    ```bash
    nslookup <vcenter-fqdn>
    nslookup <vcenter-ip>
    ```

3. **Open `https://<vcenter-fqdn>:5480`** and sign in as `root`. Look at the disks and services there.
4. **It doesn't open?** Go to the ESXi host that runs the vCenter VM: `https://<host>/ui`. Is the VM on? What does its console show?
5. **Ask what changed:** patches, certificates, DNS, firewall, storage.

## Look Before You Restart

Connect with SSH as `root`. These commands only read:

```bash
service-control --status --all
df -h
date
grep -iE 'error|fatal' /var/log/vmware/vpxd/vpxd.log | tail -50
```

Save the output. After a restart, the cause can be gone.

| You see | Next |
|---|---|
| A disk is full | The article for **that** disk: [KB 318953](https://knowledge.broadcom.com/external/article/318953). `/storage/archive` above 80% is normal |
| A service is stopped | [Start only this service](../../virtualization/vmware/operations/runbooks/vcenter-outage.md#step-3-are-the-services-running) |
| Expired certificate, or login fails | [Check the dates](../../virtualization/vmware/operations/runbooks/certificate-rotation.md#step-1-check-the-dates) |
| The time is wrong | [Repair the time](../../virtualization/vmware/topics/scenarios/ntp-drift-sso-certificate.md) first |

## Don't

- **Don't delete log or database files** to make space
- **Don't go back to an old snapshot** of vCenter. The hosts have moved on
- **Never run two copies.** Switch the old vCenter off before you start a restored one

## Restore Is the Last Choice

Open a Broadcom case first. A restore starts from the **vCenter installer** (*Restore*), not from the page on port 5480, and needs the installer of the same version, the backup and its password: [steps](../../virtualization/vmware/products/vcenter/operations/backup-restore.md). You lose changes made since the backup.

## Verify

- [ ] You can sign in with a normal account
- [ ] All hosts are **Connected**
- [ ] HA and DRS are on
- [ ] The next vCenter backup works
- [ ] Backup, monitoring and automation can sign in again

## See also

- [vCenter Outage Runbook](../../virtualization/vmware/operations/runbooks/vcenter-outage.md)
- [vCenter down, step by step](../../virtualization/vmware/topics/scenarios/vcenter-down.md)
- [Incident playbooks](index.md)
