---
tags:
  - operations
  - srm
  - vmware
description: "Site Recovery Manager procedures — planned migration, emergency failover, reprotect, failback, quarterly DR drills, protection groups, recovery plans..."
---
# SRM — Procedures

<div class="kb-summary">
Site Recovery Manager procedures — planned migration, emergency failover, reprotect, failback, quarterly DR drills, protection groups, recovery plans, network/resource mapping updates, SRM upgrade, and VM lifecycle management.

*Applies to: SRM 8.x / 9.x*
</div>

```text
Procedures ───────────────────────────────────────────┐
│                                                                                                       │
│   ┌──────────────────────────────────────────────┐  ┌─────────────────────────────────────────────┐   │
│   │              Routine Procedures              │  │                DR Procedures                │   │
│   │          Add new protection source           │  │              Initiate failover              │   │
│   │           Modify retention policy            │  │               Validate replica              │   │
│   │          Expire old recover points           │  │              Redirect host I/O              │   │
│   │             Add storage capacity             │  │         Test failover (non-disrupt)         │   │
│   │           Service account rotation           │  │            Failback to production           │   │
│   └──────────────────────────────────────────────┘  └─────────────────────────────────────────────┘   │
│                                                                                                       │
│   ┌───────────────────────────────────────────────────────────────────────────────────────────────┐   │
│   │                              Change Control Requirements for SRM                              │   │
│   │           All changes to protection policies require change ticket with rollback plan         │   │
│   │                      Failover tests must be scheduled in maintenance window                   │   │
│   │              Firmware/software upgrades need 48 h pre-approval and backup snapshot            │   │
│   │                  Post-change: verify jobs run successfully for 2 backup cycles                │   │
│   └───────────────────────────────────────────────────────────────────────────────────────────────┘   │
│                                                                                                       │
│  Physical Infrastructure:                                                                             │
│  Two vCenter instances (protected + recovery) · SRA on SRM server · Array replication link            │
│  Key terms:                                                                                           │
│                                                                                                       │
│  SRM           = Site Recovery Manager; VMware product for DR orchestration and testing               │
│  SRA           = Storage Replication Adapter; plugin linking SRM to specific array replication        │
│  Protection Group= logical grouping of VMs covered by a single replication consistency group          │
│  Recovery Plan = automated DR runbook: power-off order, datastore failover, IP customization          │
│  IP Customization= per-VM network settings applied at recovery site (different subnet/gateway)        │
│  Planned Migration= graceful workload movement; VMs shutdown at protected, started at recovery        │
│  Emergency Failover= disaster scenario; VMs powered on from latest available replica                  │
│  Failback      = after recovery, re-protect VMs and migrate back to production site                   │
│  Re-protect    = reverses replication direction; DR site becomes new protected site                   │
│  Recovery Point= specific replication snapshot used for VM recovery; RPO = interval                   │
│  vCenter Pair  = SRM connection between two vCenter instances enables cross-site orchestration        │
│  Startup Priority= ordering within recovery plan; lower number = powers on first                      │
│  Site Pair     = trust relationship between protected and recovery SRM servers                        │
│                                                                                                       │
└───────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

## Before you begin

- **Access:** vCenter read-only minimum; Administrator role for remediation steps
- **Timing:** safe to run during business hours unless a step is marked ⚠ (causes interruption)
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## Planned Migration

A planned migration gracefully shuts down VMs at the protected site, performs a final replication sync, then powers them on at the recovery site. Both sites must be operational.

### Pre-Migration Checklist

![Pre-Migration Checklist](../../../../../assets/srm-proc-pre-migration-checklist.svg)

- [ ] Both sites and SRM servers are reachable and healthy
- [ ] Replication is healthy with zero or acceptable backlog (RPO at target)
- [ ] Recovery plan has been tested successfully within the last quarter
- [ ] Change record approved; maintenance window scheduled
- [ ] Application owners notified; application shutdown pre-steps completed if required
- [ ] DNS/load balancer changes prepared (or scripted in recovery plan)

### Planned Migration Procedure

![Planned Migration Procedure](../../../../../assets/srm-proc-planned-migration-procedure.svg)

1. Navigate to **Recovery Plans** > select plan > **Run** > **Planned Migration**.
2. SRM confirms both sites are connected — if the protected site is unreachable, it refuses to run Planned Migration (use Emergency Failover instead).
3. SRM executes pre-power-off scripts (if configured).
4. SRM quiesces and powers off protected-site VMs in reverse boot order (web → app → DB → infra).
5. A final replication sync is triggered and completed — ensuring zero data loss.
6. SRM presents replica datastores at the recovery site.
7. VMs are registered and powered on at the recovery site in the defined boot sequence.
8. Post-power-on scripts execute (DNS updates, load balancer re-point, etc.).
9. Validate services, then close the change record.

!!! warning "No Rollback After Planned Migration"
    Once VMs are powered on at the recovery site, the original protected site is unpowered. To return to the original site, run **Reprotect** followed by a reverse failover.

---

## Emergency Failover (Disaster Recovery)

Follow [Run a Disaster Recovery](#run-a-disaster-recovery-protected-site-down).

---

## Reprotect

**Don't start reprotect straight after a disaster recovery.** When the protected site is back, run a planned migration with the same plan. Fix any errors and repeat until it succeeds. Check [Broadcom's requirements](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/reprotecting-virtual-machines-after-a-recovery/preconditions-for-performing-reprotection.html) first. Reprotect reverses the replication direction so the recovery site becomes the new protected site.

### Reprotect Procedure

![Reprotect Procedure](../../../../../assets/srm-proc-reprotect-procedure.svg)

1. Ensure the original protected site infrastructure (storage, network, vCenter) is restored and reachable.
2. Navigate to **Recovery Plans** > select plan > **Reprotect**.
3. SRM coordinates with the SRA or vSphere Replication to establish reverse replication:
   - For SRDF: SRDF pairs are re-established with the original R2 becoming R1.
   - For vSphere Replication: new replication sessions are created from recovery site back to original site.
   - For RecoverPoint: replication direction is reversed via the RecoverPoint API.
4. Initial sync (full or delta) from recovery site back to original site begins.
5. Monitor sync progress in vSphere Replication or the array management UI.
6. Once sync completes and RPO is at target, the environment is ready for failback.

!!! note "Reprotect Does Not Move VMs"
    Reprotect only reverses replication — VMs continue running at the recovery site. The original site datastores now receive replicated writes from the recovery site.

---

## Failback

Failback returns VMs to the original protected site. Mechanically, it is a planned migration in the reverse direction, using the reprotected recovery plan.

### Failback Procedure

![Failback Procedure](../../../../../assets/srm-proc-failback-procedure.svg)

1. Confirm replication from recovery site → original site is healthy and RPO is at target.
2. Navigate to **Recovery Plans** > select the **reverse/failback recovery plan** (SRM creates this automatically during Reprotect, or you create a new plan in the reverse direction).
3. Run as **Planned Migration**.
4. VMs are quiesced at the recovery site, a final sync is performed to the original site, and VMs are powered on at the original site.
5. After failback, run **Reprotect** again to restore the original replication direction (original site → recovery site).
6. Validate the environment; close the DR incident record.

### Failback Go/No-Go Criteria

![Failback Go/No-Go Criteria](../../../../../assets/srm-proc-failback-go-no-go-criteria.svg)

| Criteria | Required State |
|---|---|
| Original site vCenter reachable | Yes |
| Original site storage presenting correctly to hosts | Yes |
| Reverse replication RPO at target | Yes — zero or within tier RPO |
| Application owner sign-off on recovery-site validation | Yes |
| Change record approved for failback window | Yes |

---

## SRM Alarms and Monitoring

SRM generates vCenter alarms for key events. Monitor these in the vCenter Alarms view or your external monitoring system.

| Alarm | Trigger | Action |
|---|---|---|
| Protection group error | One or more VMs in error state | Check vSphere Replication or SRA; resolve replication issue |
| Recovery plan cannot be tested | Validation failure (mapping issue, etc.) | Run recovery plan validation; fix errors listed |
| RPO violation | Replication lag exceeds RPO target | Check WAN bandwidth; check storage performance; resolve blocking errors |
| SRM server unreachable | SRM service down or certificate issue | Restart SRM service; check certificate expiry |
| Array manager communication failure | SRA cannot reach array | Check SRA service; verify array credentials and network |

```powershell
# Check SRM service status on Windows SRM server
Get-Service -Name vmware-dr

# Restart SRM service if needed
Restart-Service -Name vmware-dr

# Review SRM logs
# Default log path: C:\ProgramData\VMware\VMware vCenter Site Recovery Manager\Logs\
Get-Content "C:\ProgramData\VMware\VMware vCenter Site Recovery Manager\Logs\vmware-dr.log" -Tail 100
```

---

## Quarterly DR Drill Process

| Step | Owner | Timing |
|---|---|---|
| Schedule maintenance window | Change Manager | T-4 weeks |
| Notify application owners | Infra Lead | T-2 weeks |
| Pre-test validation (run SRM validation wizard) | SRM Admin | T-1 day |
| Execute test failover | SRM Admin | During window |
| Application validation | App owners | During window |
| Record RTO achieved vs. target | SRM Admin | During window |
| Cleanup test environment | SRM Admin | End of window |
| Produce test report (RTO, issues, actions) | SRM Admin | T+2 days |
| Update action items in JIRA/ticketing | Infra Lead | T+5 days |

---

## Update Network and Resource Mappings

Network and resource mappings must be kept current when protected-site or recovery-site infrastructure changes.

1. In SRM, navigate to **Site Recovery → Configure → Network Mappings**
2. Click **Edit** on any mapping that requires updating — remap source port groups to the correct recovery-site port groups
3. Navigate to **Site Recovery → Configure → Resource Mappings**
4. Update cluster and resource pool assignments to reflect any changes to recovery-site compute infrastructure
5. Run the SRM recovery plan **Validate** wizard to confirm all mappings resolve correctly and no VMs report mapping errors
6. Resolve any validation warnings before the next scheduled DR test or production use

---

## Upgrade SRM Appliance (8.x+)

SRM 8.x ships as an appliance (OVA/VAMI managed). Follow this procedure for patch and minor version upgrades.

1. Download the new SRM OVA or upgrade ISO from the VMware Customer Connect portal — verify the SHA-256 checksum
2. Log in to the SRM appliance management UI at `https://<srm-appliance-ip>:5480`
3. Navigate to **Appliance Management → Upgrade**
4. Provide the path to the downloaded OVA or upgrade package
5. Click **Run Precheck** — resolve any pre-upgrade warnings (certificate validity, disk space, vCenter connectivity) before proceeding
6. Click **Upgrade** and monitor progress in the VAMI UI — the SRM services will restart during the upgrade
7. After the upgrade completes, log back in to vCenter and confirm the SRM site pair reconnects and shows both protected and recovery sites as **Connected**
8. Run a recovery plan validation to confirm all protection groups and recovery plans are intact post-upgrade

---

## Create a Protection Group

A protection group is a logical collection of VMs that are replicated and failed over together. This procedure covers creating a vSphere Replication-based protection group.

1. In vCenter, navigate to **Site Recovery → Protection Groups → New Protection Group**.
2. Enter a name and select the **Site Pair** (protected site → recovery site).
3. Select **Protection group type: vSphere Replication** (choose "Array Based Replication" if using SRA-managed replication).
4. Select the VMs to include — only VMs with an active vSphere Replication session are listed. If a VM is not shown, configure replication on the VM first before adding it to the group.
5. Set the **RPO** target (5 minutes to 24 hours) — this is the maximum acceptable data loss window for the group.
6. Click **Next**, review the summary, then click **Finish**.
7. Monitor the protection group status — it should transition to **OK** within one replication cycle.
8. If any VM shows **Not Configured** or **Error** state, click the VM and review the replication health details to identify the blocking issue.

```powershell
# PowerCLI — list all protection groups and their status
$srm = $global:DefaultSrmServers[0]
$pgs = $srm.ExtensionData.Protection.ListProtectionGroups()
foreach ($pg in $pgs) {
    $info = $pg.GetInfo()
    Write-Host "$($info.Name) — State: $($pg.GetProtectionState())"
}
```

---

## Create a Recovery Plan

A recovery plan is an automated runbook that defines how VMs are brought online at the recovery site. It can span one or more protection groups.

1. In vCenter, navigate to **Site Recovery → Recovery Plans → New Recovery Plan**.
2. Enter a name and select the **recovery site** (the site where VMs will be powered on during failover).
3. On the **Protection Groups** page, add one or more protection groups that this plan will recover.
4. On the **Test Networks** page, assign bubble network port groups for test failover — these are isolated VLANs used only during test mode and must not route to production.
5. On the **Recovery Settings** page:
   - Configure **Network Mappings** to map source port groups to recovery-site port groups.
   - Add **IP Customisation** rules for any VMs that require a different IP address at the recovery site.
   - Set **Startup Priority** — Priority 1 VMs power on first (infrastructure/database tier); priority 3 last (web/application tier).
   - Add any custom recovery steps (scripts, manual checkpoints) at the appropriate position in the plan.
6. Click **Next**, review, then click **Finish**.
7. Once created, click **Validate** to run the plan validation wizard — resolve all errors and warnings before the plan is used in a test or actual failover.

```powershell
# PowerCLI — list recovery plans and current state
$srm = $global:DefaultSrmServers[0]
$plans = $srm.ExtensionData.Recovery.ListPlans()
foreach ($plan in $plans) {
    $info = $plan.GetInfo()
    Write-Host "$($info.Name) — State: $($info.State)"
}
```

---

## Safe Recovery Test

!!! danger "A test can still change production"
    **Custom steps can change live systems during a test**, even when the test VMs are
    isolated. Cleanup may not undo those changes.

1. **Select the global refresh icon first.** Custom steps can be missing from the list
   and **still run**. Then check **every custom step**: the plan's **Test Steps** and **Recovery Steps**, and each
   VM's **Pre-Power On Steps** and **Post-Power On Steps**. Find out what each command
   changes, where it runs and which account it uses. **If a step could change production,
   or you're not sure, don't start the test.**
2. Check the replication, capacity, backups and **test network**. If you assign a test
   network, make sure it can't reach production. An automatic network is isolated **only
   if there are no site-level mappings**.
3. Check whether the plan **suspends VMs at the recovery site**. If it does, they're
   really suspended during the test. Get approval for that too.
4. Give the tester only the **Test** permission, and make sure someone can answer prompts.
5. Select the correct plan, then **Test**. Check the screen says it's a test before you
   continue. **Don't use Run.**
6. Check every step and warning. Test the apps, and keep them away from production.
7. Run **Cleanup** and make sure it succeeds **before** another test or real recovery.
8. Check any systems the custom steps use, and record the results.

Broadcom's guides explain [testing plans](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/creating-testing-and-running-recovery-plans/testing-a-recovery-plan.html) and [custom steps](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/configuring-a-recovery-plan/creating-custom-recovery-steps.html).

---

## Run a Disaster Recovery (Protected Site Down)

!!! danger "This is a real recovery, and both VM copies could end up running"
    SRM **tries** to sync storage and shut down the protected VMs. If it can't shut them
    down, it **still starts their copies** at the recovery site.

1. Check whether the protected site and its VMs are really down. **Losing contact with a
   site doesn't prove its VMs are off.**
2. Get your incident lead's approval. Agree who will keep users and apps away from the old
   copies, and how much data loss is acceptable.
3. Check the plan, its custom steps, the replicas and the recovery site. Make sure someone
   can answer prompts.
4. Select the correct plan, then **Run** and **Disaster Recovery**. Check the plan, sites
   and recovery type before you continue. Don't use **forced recovery** unless Broadcom's
   steps for your version and your storage team say it's needed.
5. Check **every warning**. If a plan-level command fails, later steps **keep running**. If
   a command that runs before a VM is powered on fails, **that VM isn't powered on**.
6. Check the apps and the age of their data, and record both.

**If the protected site comes back:** keep people and apps off its old copies, and **don't
start reprotect**. Check which VM copies are running and which data is newest. Broadcom says
running the plan again can turn off the protected VMs. **Get your incident lead's approval
first**, and contact Broadcom Support if anything is unclear. See Broadcom's guides to
[running a plan](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/creating-testing-and-running-recovery-plans/performing-a-planned-migration-or-disaster-recovery-by-running-a-recovery-plan.html) and [reprotect requirements](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/reprotecting-virtual-machines-after-a-recovery/preconditions-for-performing-reprotection.html).

---

## Add a VM to an Existing Protection Group

When a new VM requires DR coverage, add it to an existing vSphere Replication protection group. Replication must be fully configured and in an active replicating state before the VM can join a protection group.

**Step 1 — Configure vSphere Replication on the VM**

1. In vCenter, right-click the VM → **All vSphere Replication Actions → Configure Replication**.
2. Select the target recovery site vCenter as the replication target.
3. Select the target datastore at the recovery site for the replica files.
4. Set the RPO to match or be lower than the protection group's RPO target.
5. Click **Finish** and wait for the initial full sync to complete — the VM must show **Replicating** status (not **Initial sync**) before proceeding.

**Step 2 — Add VM to the Protection Group**

1. Navigate to **Site Recovery → Protection Groups → [group name]**.
2. Click **Edit** on the protection group, then select **Add VMs**.
3. Select the VM from the list of eligible replicated VMs — only VMs with active replication sessions appear.
4. Click **OK** — SRM validates that replication is active and RPO is within the group's tolerance.
5. Confirm the protection group status returns to **OK** and the new VM shows no errors in the VM list.

```powershell
# PowerCLI — check vSphere Replication state for a specific VM
$vm = Get-VM -Name "web-prod-01"
$hbr = Get-SpbmReplicationGroup -VM $vm
$hbr | Select-Object Name, State, Rpo, LatestRpo
```

---

## Change RPO on a vSphere Replication VM

Adjust the recovery point objective for a VM already enrolled in vSphere Replication. The change is made at the vSphere Replication layer; SRM reflects the updated value automatically.

1. In vCenter, navigate to the VM → **Configure** tab → **vSphere Replication** → **Replication** section.
2. Click **Edit** (pencil icon) on the active replication session.
3. On the **Replication Settings** page, adjust the **RPO slider** to the new target value (range: 5 minutes to 24 hours).
4. Click **Next** through any remaining wizard pages without changing other settings, then click **Finish**.
5. vSphere Replication applies the new RPO immediately; the replication schedule adjusts to meet the new interval.
6. In SRM, navigate to **Protection Groups → [group name]** and confirm the VM now reflects the updated RPO value in the VM list.
7. If the new RPO is tighter than the group's target, verify the VM is achieving it — check the **Latest RPO** column and ensure it is at or below the configured target after the next replication cycle completes.

```powershell
# PowerCLI — report configured and latest RPO for all replicated VMs
Connect-VIServer -Server <vCenter-FQDN>
$vms = Get-VM
foreach ($vm in $vms) {
    $hbr = Get-SpbmReplicationGroup -VM $vm -ErrorAction SilentlyContinue
    if ($hbr) {
        Write-Host "$($vm.Name) — Configured RPO: $($hbr.Rpo) min — Latest RPO: $($hbr.LatestRpo) min"
    }
}
```

---

## Remove VM from Protection (Decommission)

When a VM is decommissioned or no longer requires DR coverage, remove it cleanly from SRM to avoid orphaned replication jobs and replica files consuming storage at the recovery site.

**Step 1 — Remove from SRM Protection Group**

1. Navigate to **Site Recovery → Protection Groups → [group name]**.
2. Select the VM in the group's VM list.
3. Click **Remove from Protection Group** — SRM removes the VM from the group but does not stop the underlying replication session.
4. Confirm the protection group status returns to **OK** with the remaining VMs intact.

**Step 2 — Stop vSphere Replication on the VM**

1. In vCenter, right-click the VM → **All vSphere Replication Actions → Remove Replication**.
2. Confirm the removal — this stops the replication session and removes the replica VMDK files at the recovery site datastore.

**Step 3 — Verify No Orphaned Replication Jobs**

1. At the recovery site vCenter, navigate to **vSphere Replication → Incoming Replications**.
2. Confirm no incoming replication entry exists for the decommissioned VM.
3. Browse the recovery-site datastore to confirm no orphaned replica VMDK files remain from the removed VM.

```powershell
# PowerCLI — list all incoming replication sessions at the recovery site
# Run against the recovery site vCenter
Connect-VIServer -Server <recovery-vcenter-FQDN>
$incoming = Get-SpbmReplicationGroup
$incoming | Where-Object { $_.State -ne "Replicating" } | Select-Object Name, State, LatestRpo
```

---

## Add Custom Steps to a Recovery Plan

!!! danger "Custom steps can run during a test"
    **Don't test a new step with a recovery plan until you know it can't change
    production.** Cleanup may not undo its changes.

Broadcom's 9.1 guides differ: one says tests and real recoveries **share** custom steps,
and another has separate **Test Steps** and **Recovery Steps** for plan-level steps. A VM's
steps appear in **every plan that includes it**. Check both types and every VM.

- **Where it runs:** on the SRM server, where it uses the service account, or in the
  recovered VM
- **Test or recovery:** scripts can check `VMware_RecoveryMode`. Confirm the exact values
  for your version. If the script isn't certain it's a real recovery, it **must not change
  live systems**
- **Testing:** test the script away from production first
- **Prompts:** these pause the plan until someone answers
- **After reprotect:** steps run at the **new recovery site**. Check any site names,
  addresses or network settings in them

See Broadcom's guide to [custom steps](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/configuring-a-recovery-plan/creating-custom-recovery-steps.html).

---

## Resolve a Failed Recovery Plan Step

**Find out whether this is a test or a real recovery.** SRM doesn't always stop when a step
fails:

| What failed | What happens |
|---|---|
| Plan-level command | SRM shows a warning, and later custom steps **keep running** |
| Command before a VM is powered on | The remaining commands in that batch don't run, and **that VM isn't powered on** |
| Message prompt | Prompts don't fail. The plan waits for an answer |

1. Record the failed step, its error, and what has already finished at **both sites**.
2. Check which VM copies are running at **both sites**.
3. **Don't run the script again by hand.** It could repeat a live change. Test any fix away
   from production.
4. For a real recovery, or if anything is unclear, contact your incident lead and Broadcom
   Support **before** you cancel, rerun, clean up or reprotect anything.

See Broadcom's guide to [custom step failures](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/configuring-a-recovery-plan/creating-custom-recovery-steps/how-srm-handles-custom-recovery-steps.html).

---

## Configure SRM Email Notifications

SRM can send email notifications at recovery plan milestones (start, completion, failure). Requires SMTP relay access from the SRM Server.

### Step 1 — Configure SMTP in SRM

![Step 1 — Configure SMTP in SRM](../../../../../assets/srm-proc-step-1-configure-smtp-in-srm.svg)

SRM → **Site Recovery → Configuration → Email** (this option may be under the SRM Server's VAMI at `https://<srm-ip>:5480` for appliance-based SRM):

- **SMTP server**: FQDN or IP of the mail relay (e.g., `smtp.example.local`)
- **Port**: 25 (unauthenticated) or 587 (STARTTLS)
- **From address**: `srm-alerts@example.local`
- Click **Test** — verify a test email is received

### Step 2 — Add Email Recipients to a Recovery Plan

![Step 2 — Add Email Recipients to a Recovery Plan](../../../../../assets/srm-proc-step-2-add-email-recipients-to-a-recovery-plan.svg)

SRM → **Recovery Plans** → select the plan → **Edit** → navigate to **Notifications**:

1. Click **Add Recipient**
2. Enter the recipient email (e.g., DR team distribution list: `dr-team@example.local`)
3. Select notification events: **Plan started** / **Plan completed** / **Plan failed** / **Custom step failed**
4. Save

### Step 3 — Add an Email Step Inline (Alternative)

![Step 3 — Add an Email Step Inline (Alternative)](../../../../../assets/srm-proc-step-3-add-an-email-step-inline-alternative.svg)

Instead of notifications, add a **Message** step with instructions for operators — this keeps all DR communication as part of the recovery plan audit trail and does not depend on SMTP.

---

## See also

- [SRM — Health Checks](../health-checks/)
- [VMware SRM — Common Issues](../../troubleshooting/common-issues/)
- [SRM — CLI Reference](../cli-reference/)

## Verify

- **Alarms:** vSphere Client → Home → Alarms — no new critical alarms after the operation
- **Events:** monitor the vCenter Events view for the affected object for 5 minutes
- **Health check:** run the morning health-check sequence for the affected product tier
