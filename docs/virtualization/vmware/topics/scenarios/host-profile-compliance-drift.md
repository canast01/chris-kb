---
tags:
  - scenarios
  - vmware
  - esxi
description: "An ESXi host no longer matches its host profile: find what changed, decide which side is right, and fix it safely."
---
# Host Profile Compliance Drift

<div class="kb-summary">
Find out what changed and why. Then fix the host, or update the profile. Don't remediate before you know which one is right.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

A **host profile** is a saved set of ESXi settings. *Drift* means that a host no longer matches it.

```d2
direction: down

a: "Host shows\nNon-compliant"
b: "See which\nsettings differ"
c: "Was the change\nplanned?" {shape: diamond}
d: "Update the profile.\nCheck all hosts again"
e: "Do you know who\nchanged it?" {shape: diamond}
f: "Ask security\nto look first"
g: "Maintenance mode"
h: "Run the pre-check,\nthen remediate"
i: "Compliant?" {shape: diamond}
j: "Done"

a -> b
b -> c
c -> d: yes
c -> e: no
e -> f: no
e -> g: yes
f -> g
g -> h
h -> i
i -> j: yes
i -> b: no
```

## First: which tool does the cluster use?

| Tool | Use it for |
|---|---|
| **Host Profiles** | Older clusters. Still works in vSphere 8, and is due to be removed after vSphere 9 |
| **Configuration Profiles** | Newer way: one set of settings for the whole cluster. Needs 8.0 U1 with a single image, or 8.0 U3 with baselines ([Configuration Profiles transition guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/managing-host-and-cluster-lifecycle-8-0/using-vsphere-config-profiles-to-manage-host-configuration-at-a-cluster-level/transition-to-using-vsphere-configuration-profiles.html)) |

**You can't attach or edit a host profile on a cluster that uses Configuration Profiles** ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf)). For such a cluster, go to **Configure → Desired State → Configuration** and check compliance there.

## Step 1: See what differs

1. Go to **Policies and Profiles → Host Profiles**.
2. Right-click the profile, and select **Check Host Profile Compliance**.
3. Open the profile, then **Monitor → Compliance**. Select the host to see the settings that differ.

| Status | Meaning |
|---|---|
| **Compliant** | The host matches |
| **Non-compliant** | At least one setting differs |
| **Unknown** | It couldn't be checked, often because the host is disconnected. **It doesn't mean good** |

For a list of all hosts:

```powershell
# Shows only hosts with differences. This only reads
Get-Cluster "Prod-Cluster" | Get-VMHost | ForEach-Object {
  $r = Test-VMHostProfileCompliance -VMHost $_
  foreach ($d in $r.IncomplianceElementList) {
    [pscustomobject]@{ Host = $_.Name; Difference = $d.Description }
  }
}
```

An empty list can also mean that a host has **no profile**, or that the check failed. Compare it with the vSphere Client ([Test-VMHostProfileCompliance reference](https://developer.broadcom.com/powercli/latest/vmware.vimautomation.core/commands/test-vmhostprofilecompliance)).

## Step 2: Find out why

Look at the host's **Monitor → Events**, your change records, and your log server.

| Setting that changed | Why it matters |
|---|---|
| SSH or the ESXi Shell is on | Often left on after a repair. A security risk |
| Time or DNS servers | Can break sign-in, certificates and logs |
| Log server | You lose the evidence |
| Users, roles or firewall | **Could be an attack.** Tell security before you undo it |
| Network or storage | A wrong fix can cut off the host |

**Nobody knows who did it?** Save the events and logs first. Remediation removes the evidence of the change.

## Step 3a: The host is wrong

!!! warning "Remediation changes everything that differs, and may reboot"
    It sets **all** settings to the profile's values, not only the one that you looked at. Use a change window. Do one host at a time.

1. Put the host in maintenance mode, and check that the VMs have moved.
2. Right-click the profile, and select **Remediate**. Select **only this host**.
3. Check the host's own values, such as its IP addresses and name.
4. Click **Pre-check Remediation**. **Read the list of tasks.** Stop if it has network or storage changes that you didn't expect.
5. Choose whether the host may reboot, then finish.
6. Check compliance again. If it's good, leave maintenance mode, and do the next host.

## Step 3b: The profile is out of date

The change was planned, so the profile needs to follow:

1. Export the profile first, as a backup. Passwords aren't exported ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf)).
2. For a small change, edit the profile. For more, right-click it and select **Copy Settings from Host**, then choose a host that you know is right.
3. **Check the profile again after copying.** Some values, such as fixed passwords, aren't copied ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf)).
4. Check compliance on **all** hosts, because the others may now differ.

## Step 3c: One host must be different

Use a **host customization** for values that belong to one host. If a setting should never be checked, leave it out of the profile. Write down who approved it, and until when.

## Verify

- [ ] Every host is **Compliant**, and none is **Unknown**
- [ ] No host was left in maintenance mode
- [ ] VMs can move to the fixed host, and it sees all datastores
- [ ] The cause is written down

## Prevent it

- Schedule the check: open the profile, then **Monitor → Scheduled Tasks → New Scheduled Task → Check Compliance**. Add an email address
- Give fewer people root access, and use lockdown mode where you can
- Update the profile **as part of** each planned change
- Plan the move to Configuration Profiles. **You can't undo it** ([Configuration Profiles guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/managing-host-and-cluster-lifecycle/using-vsphere-config-profiles-to-manage-host-configuration-at-a-cluster-level.html)), so try it on a test cluster first

## See also

- [ESXi Hardening](../../products/esxi/security/hardening.md)
- [Host patching](host-maintenance-patching.md)
- [Add an ESXi host](add-esxi-host-to-cluster.md)
- [Scenarios](index.md)
