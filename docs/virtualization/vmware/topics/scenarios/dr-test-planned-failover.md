---
tags:
  - scenarios
  - vmware
  - srm
description: "Test a recovery plan without touching production, or move VMs to the recovery site on purpose: what differs, and how to do both safely."
---
# DR Test and Planned Failover

<div class="kb-summary">
Test your recovery plan, or move VMs to the other site on purpose. A test leaves production running. A planned migration really moves it.

*Applies to: Site Recovery Manager 8.8 / Live Site Recovery 9.x and vSphere Replication, checked against Broadcom's guides*
</div>

**Know which one you're starting.** Both use the same recovery plan in Site Recovery Manager (SRM), now called Live Site Recovery.

| | Test | Planned migration | Disaster recovery |
|---|---|---|---|
| Use it when | You want to check the plan | You want to move, and both sites work | The main site has failed |
| Production VMs | Keep running | **Shut down** | Shut down, if SRM can reach them |
| Network | Test network | Real network | Real network |
| If there's an error at the main site | Doesn't apply | **The plan stops** | It continues |
| Afterwards | Clean up | Reprotect | Reprotect, when the site is back |

Sources: [Site Recovery test guide](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-0-3/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/creating-testing-and-running-recovery-plans/differences-between-testing-and-running-a-recovery-plan.html) and [Site Recovery run guide](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-0-4/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/creating-testing-and-running-recovery-plans/performing-a-planned-migration-or-disaster-recovery-by-running-a-recovery-plan.html).

```d2
direction: down

a: "What do you need?" {shape: diamond}
t: "Test"
p: "Planned migration"
t1: "Check replication\nand custom steps"
t2: "Test in an\nisolated network"
t3: "Clean up"
p1: "A recent test passed,\nand owners approve"
p2: "Run: Planned Migration"
p3: "Test the apps"
p4: "Reprotect"

a -> t: check the plan
a -> p: move for real
t -> t1
t1 -> t2
t2 -> t3
p -> p1
p1 -> p2
p2 -> p3
p3 -> p4
```

## Before both: check these

- [ ] Every VM in the plan is replicated, with no error and no [RPO violation](srm-replication-lag-rpo-violation.md)
- [ ] The two sites are connected, and there are no warnings on the protection groups and the plan
- [ ] The recovery site has enough CPU, memory and storage, **also for its own VMs**
- [ ] Every network has a mapping, for the test and for the real run
- [ ] You've read **every custom step**, and know what it changes
- [ ] The app owners are ready to test, with a written list of checks

A simple look at the free capacity at the recovery site:

```powershell
Get-Cluster "DR-Cluster" | Get-VMHost |
  Select-Object Name, ConnectionState,
    @{N='FreeCpuMhz';E={$_.CpuTotalMhz - $_.CpuUsageMhz}},
    @{N='FreeMemGB';E={[math]::Round($_.MemoryTotalGB - $_.MemoryUsageGB)}}
```

Keep the capacity that vSphere HA needs. Compare the rest with the VMs in the plan.

## Run a test

!!! danger "A test can still change production"
    Custom steps are **really run** during a test. A plan can also **suspend VMs** at the recovery site, and a test does that for real too ([Site Recovery testing overview](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-0-3/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/creating-testing-and-running-recovery-plans/testing-a-recovery-plan.html)). If you aren't sure what a step does, don't start.

1. Follow the [safe test steps](../../products/srm/operations/procedures.md#safe-recovery-test). They cover the network, permissions and prompts.
2. Check that the test network **can't reach production**. The automatic network is only isolated if there are no site-level mappings ([Site Recovery test guide](https://techdocs.broadcom.com/us/en/vmware-cis/live-recovery/live-site-recovery/9-0-3/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/creating-testing-and-running-recovery-plans/differences-between-testing-and-running-a-recovery-plan.html)).
3. Select **Replicate recent changes** if you want the newest data. It takes longer.
4. Select **Test**, not **Run**.
5. Let the app owners sign in and work through their list. Write down what fails, and **how long everything took**.
6. Run **Cleanup**. The plan isn't ready for a real recovery until this is done.

**What a test doesn't prove:** that users can connect after a real move, or that DNS, firewalls and links to other systems work. Plan those checks separately.

## Do a planned migration

!!! warning "This stops production"
    Users can't work from the moment the VMs shut down until the apps run at the other site. Use the times from your last test to plan the window.

1. Check that a recent test passed. Get the final approval.
2. Follow the [planned migration steps](../../products/srm/operations/procedures.md#planned-migration). SRM copies the latest changes, shuts down the VMs, copies again, and starts them at the other site.
3. **If there's an error, the plan stops.** Find the cause before you run it again. **Don't switch to Disaster Recovery to get past an error.** It ignores problems at the main site, and you can lose data.
4. Check the VMs:

    ```powershell
    # VMs in the recovery cluster that aren't running. Compare with the plan
    Get-Cluster "DR-Cluster" | Get-VM |
      Where-Object PowerState -ne 'PoweredOn' |
      Select-Object Name, PowerState
    ```

5. **If the IP addresses changed**, update DNS, load balancers and firewall rules. Then test a name from a user's PC:

    ```bash
    nslookup app.example.com
    ```

6. Let the app owners test and approve.
7. **Reprotect.** Until that works, the VMs have **no protection** at another site. It can overwrite the old copies, so read the [reprotect steps](../../products/srm/operations/procedures.md#reprotect) first.

If NSX is used, check that the segments, gateways and firewall rules at the recovery site are ready. **NSX tags matter too:** without them, a recovered VM may not be in its firewall groups.

## Move back

Moving back is another planned migration, in the other direction. Reprotect first, check the main site, run a test, then follow the [failback steps](../../products/srm/operations/procedures.md#failback).

## Verify

- [ ] **Test:** cleanup finished without errors, and production wasn't touched
- [ ] **Migration:** every app is approved by its owner, and reprotect finished without errors
- [ ] Backup and monitoring work at the new site
- [ ] The report is exported from the plan's **History**, with the times and problems

## Prevent surprises

- Test at least as often as your policy says, and after every big change
- Update the plan when VMs, networks or apps change
- Fix what failed, then **test again**. A failed test without a retest isn't a pass

## See also

- [SRM Procedures](../../products/srm/operations/procedures.md)
- [Replication lag and RPO violation](srm-replication-lag-rpo-violation.md)
- [Broadcom's checklist (KB 426549)](https://knowledge.broadcom.com/external/article/426549)
- [Scenarios](index.md)
