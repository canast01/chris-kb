---
tags:
  - scenarios
  - vmware
  - vcf
description: "A VMware Cloud Foundation upgrade failed or hangs: find the stage, read the logs, and get support before you retry."
---
# VCF Upgrade Stalled in SDDC Manager

<div class="kb-summary">
A failed precheck is safe to fix and run again. A failed upgrade isn't: some parts may already be changed, so call Broadcom support first.

*Applies to: VMware Cloud Foundation 5.x, checked against Broadcom's 5.2 guides and support articles*
</div>

SDDC Manager upgrades VMware Cloud Foundation (VCF) in a fixed order. While it works, it holds a **lock**, so other changes have to wait.

```d2
direction: down

a: "What failed?" {shape: diamond}
b: "Precheck"
c: "Fix the cause.\nRun the precheck again"
d: "The upgrade itself"
e: "Only look.\nChange nothing"
f: "Write down which\nparts are upgraded"
g: "Read the upgrade logs"
h: "Open a Broadcom case"
i: "Support agrees\na plan"
j: "Fix, then retry"

a -> b
b -> c
a -> d
d -> e
e -> f
f -> g
g -> h
h -> i
i -> j
```

!!! danger "Don't retry a stuck upgrade on your own"
    A retry can repeat a change that's **already partly done**. **If an upgrade or retry may be running, don't stop it, retry it or start another.** Contact the VCF team and Broadcom support straight away. Until they say it's safe, don't restart SDDC Manager, restore anything, change a status, or delete snapshots or files. Keep the logs and backups.

## Step 1: Find what failed

1. In SDDC Manager, open the **Tasks** panel. Open the failed task, and write down the step, the message and the time.
2. Go to **Inventory → Workload Domains**, click the domain, and open the **Updates** tab.
3. Decide which case you have:

| What failed | What to do |
|---|---|
| **The precheck** | Nothing was upgraded. Go to step 2 |
| **The upgrade** | Go to step 3 |
| **"Resource is locked"**, or the update button is grey | Another task holds the lock, or an old failed task never let go. **Open a support case** ([KB 414920](https://knowledge.broadcom.com/external/article/414920), [KB 418563](https://knowledge.broadcom.com/external/article/418563)) |

## Step 2: Fix a failed precheck

1. In the precheck report, open **Errors**, then **Warnings**. Expand each line to see the cause.
2. Fix the cause. Common ones are vSAN health, DNS, time, passwords and expired certificates.
3. Click **Retry Precheck**, or **Retry All Failed Resources** ([VCF precheck guide](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-5-2-and-earlier/5-2/vmware-cloud-foundation-lifecycle-management/upgrade-the-management-domain-to-vmware-cloud-foundation-5-2-lifecycle/perform-upgrade-precheck-lifecycle.html)).

**Don't start while anything is red.** SDDC Manager lets you, but the update can fail ([VCF precheck guide](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-5-2-and-earlier/5-2/vmware-cloud-foundation-lifecycle-management/upgrade-the-management-domain-to-vmware-cloud-foundation-5-2-lifecycle/perform-upgrade-precheck-lifecycle.html)).

**Silenced alarms are skipped.** If someone silenced an alert in vSAN Skyline Health, the precheck skips that test too. Click **Restore Precheck** to bring it back ([VCF precheck guide](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-5-2-and-earlier/5-2/vmware-cloud-foundation-lifecycle-management/upgrade-the-management-domain-to-vmware-cloud-foundation-5-2-lifecycle/perform-upgrade-precheck-lifecycle.html)).

## Step 3: Record how far it got

**Only look.** Make a list for the support case:

| Part | Version before | Version now | Working? |
|---|---|---|---|
| SDDC Manager | | | |
| NSX managers, edges and hosts | | | |
| vCenter | | | |
| Each ESXi host | | | |

Also check that the VMs run, and that vSAN is healthy.

## Step 4: Read the logs

Sign in to SDDC Manager with SSH as `vcf`. The upgrade logs are in `/var/log/vmware/vcf/lcm` ([VCF upgrade logs guide](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-5-2-and-earlier/5-2/vmware-cloud-foundation-lifecycle-management/upgrading-cloud-foundation-lifecycle/log-files-lifecycle.html)):

```bash
ls -lt /var/log/vmware/vcf/lcm | head
grep -iE "error|fail" /var/log/vmware/vcf/lcm/lcm-debug.log | tail -40
```

**The first error near the start of the failure is usually the useful one.** Later errors often just follow from it.

## Step 5: Ask support before you run health checks

SDDC Manager has a health tool named **SoS**. **Wait until no upgrade or other task is running**: if one is, the tool stops, and forcing it can give wrong results ([KB 425322](https://knowledge.broadcom.com/external/article/425322)).

When support agrees, or before the next upgrade:

```bash
# All health checks for every domain. Only shows problems
sudo /opt/vmware/sddc-support/sos --health-check --domain-name ALL --short

# Compare the real versions with what SDDC Manager expects
sudo /opt/vmware/sddc-support/sos --version-health --domain-name ALL
```

Without `--domain-name`, it only checks the management domain. Green is good, yellow needs a look, and red needs action now ([SoS options](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-5-2-and-earlier/5-2/map-for-administering-vcf-5-2/supportability-and-serviceability-tool-and-options-admin/sos-utility-options-admin.html)).

## Step 6: Work with support

Send the task name, the time, your list from step 3 and the logs. **Leave out passwords, tokens and keys.**

Some Broadcom articles clear locks or change a status in SDDC Manager's database. **Only do that when support tells you to for your case, and with a fresh snapshot.** A wrong status can make SDDC Manager skip a part that was never upgraded.

If one of several clusters failed, you may have to wait until the others finish before you can retry it ([KB 400977](https://knowledge.broadcom.com/external/article/400977)).

## Never do this

- **Don't upgrade a part by hand** to "catch up". SDDC Manager then has the wrong versions on record
- **Don't go back to a snapshot of one part** while the others stay upgraded
- **With VxRail,** VxRail Manager upgrades the hosts. Dell has to help too

## Verify

- [ ] Every task in SDDC Manager is finished, with no failed ones left
- [ ] `--version-health` shows no differences
- [ ] The precheck is green for every domain
- [ ] vSAN, NSX and vCenter are healthy
- [ ] The backups of SDDC Manager, NSX and vCenter work

## Prevent it

- Run the precheck days before, not only on the day
- Before the change, check that backups work and that **no other task is running or failed**
- Check that passwords and certificates won't expire during the work
- Don't start other changes during the upgrade

## See also

- [VCF Procedures](../../products/vmware-cloud-foundation/operations/procedures.md)
- [VCF Diagnostics](../../products/vmware-cloud-foundation/troubleshooting/diagnostics.md)
- [vCenter upgrade failure](vcenter-upgrade-failure.md)
- [Scenarios](index.md)
