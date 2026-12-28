---
tags:
  - scenarios
  - vcenter
  - vmware
  - vsphere-8
description: "A vCenter upgrade failed: which stage it was in, how to go back to the old appliance, and what to check before the next try."
---
# vCenter Upgrade Failure / Rollback

<div class="kb-summary">
A vCenter upgrade failed. Find out how far it got, and go back safely if you need to.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

**The upgrade builds a new vCenter next to the old one.** Going back means: switch the new one off, and switch the old one on ([KB 320223](https://knowledge.broadcom.com/external/article/320223)).

```d2
direction: down

a: "Upgrade failed"
b: "In which stage?" {shape: diamond}
c: "Stage 1: old vCenter still works.\nDelete the new VM, fix, try again"
d: "Stage 2: save the logs\nand the support bundle"
e: "Switch the NEW\nappliance off"
f: "Switch the OLD\nappliance on"
g: "Old one doesn't work:\nrestore the backup"

a -> b
b -> c: "1: deploy"
b -> d: "2: copy data"
d -> e
e -> f
f -> g: "only if needed"
```

## How far did it get?

| Stage | What happens | If it fails |
|---|---|---|
| **1. Deploy** | A new, empty appliance is created. The old vCenter isn't changed | Fix the cause, delete the new VM, start again |
| **2. Copy data** | A pre-check runs. Then the data is copied, and the new appliance takes over the old one's name and address | If the pre-check shows errors, nothing was moved: fix them. Later than that, go back as described below |

Source: "Stage 2 - Transfer the Data" in the [vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf).

If you closed the installer after stage 1, continue at `https://<temporary-address>:5480` on the new appliance.

## Before you go back

1. Write down the error, and take a screenshot.
2. On the **new** appliance, collect a [support bundle](../../operations/runbooks/evidence-collection.md).
3. See which first-start step failed:

    ```bash
    cat /var/log/firstboot/firstbootStatus.json
    ls -l /var/log/vmware/upgrade/
    ```

Do this first. When the new appliance is deleted, its logs are gone.

## Go back

!!! danger "Never run both"
    Both appliances use the same name and address. Switch the new one off **before** you switch the old one on.

1. Log in to the host of the new appliance: `https://<host>/ui`. **Power off the new vCenter.**
2. On the host of the old appliance, **power on the old vCenter**. If it is already on, restart it.
3. Wait until all services run, then log in and check the inventory.
4. If the old vCenter was in an Active Directory domain, it may need to join again.

If that fails, use the snapshot that was taken with vCenter **powered off**, or the backup.

!!! warning "Linked vCenters"
    With Enhanced Linked Mode, all linked vCenters must go back to the **same point in time** ([KB 372863](https://knowledge.broadcom.com/external/article/372863)). Ask Broadcom support before you revert one of them.

## Reduced downtime upgrade

This newer method works differently ([KB 313288](https://knowledge.broadcom.com/external/article/313288)):

- If it fails, it goes back to the old vCenter **by itself**.
- After it succeeds, **disconnect the network adapter of the old VM**. If somebody powers the old VM on, it deletes the new one.

## Common causes

| Error or sign | Check |
|---|---|
| Login error in the pre-check | The password of `administrator@<your-sso-domain>`. Has it expired? |
| The source can't reach its time servers | Time service on the old vCenter ([KB 314352](https://knowledge.broadcom.com/external/article/314352)) |
| A service doesn't start | Time on the hosts of both appliances, DNS in both directions |
| Certificate errors | [Expired certificates](certificate-expiry-rotation.md) on the old vCenter |
| Copying takes very long | How much history you chose to copy. Configuration only is the fastest |
| Port 5480 says *Update installation in progress* after going back | [KB 320702](https://knowledge.broadcom.com/external/article/320702) |

## Before the next try

- [ ] The upgrade path is allowed: [interoperability matrix](https://interopmatrix.broadcom.com/Upgrade)
- [ ] Other products (NSX, backup, Aria) support the new version, and you know the right order
- [ ] A new file-based backup, plus a snapshot of the powered-off vCenter VM
- [ ] DNS works forwards and backwards
- [ ] Hosts and vCenter use the same time source
- [ ] No disk is nearly full, and no certificate expires soon
- [ ] DRS can't move the vCenter VMs during the upgrade

On VxRail and VMware Cloud Foundation, use their own upgrade process, not the vCenter installer.

## Verify

- [ ] Only one vCenter is on
- [ ] Login works, and all hosts are **Connected**
- [ ] Backup, NSX and monitoring can connect
- [ ] A new backup of the working vCenter exists

## See also

- [vCenter install and upgrade](../../products/vcenter/operations/install-upgrade.md)
- [vCenter down](vcenter-down.md)
- [VxRail upgrade failure](vxrail-lcm-upgrade-failure.md)
- [Scenarios](index.md)
