---
tags:
  - operations
  - vmware
  - vsphere-8
description: "Checks to do after you change vSphere: compare with the state before, test hosts, storage, network, backups and applications."
---
# Post-Change Validation

<div class="kb-summary">
After a change, prove that everything works again. Do this **before** you close the change.

*Applies to: vSphere 8.0*
</div>

```d2
direction: right

c: "Compare with\nthe state before"
p: "Hosts, storage,\nvSAN, network"
b: "Backup and\nmonitoring"
a: "Application\nowner tests"
x: "Close"
c -> p -> b -> a -> x
```

## Before you begin

- **Have the files** from the [Pre-Change Checks](pre-change-check.md)
- **Access:** read access to vCenter, and SSH to the changed hosts
- **Know your stop time.** If a check fails and you can't fix it by then, go back

## 1. Compare

```powershell
$before = Import-Csv "<before-vms-file>.csv"
$after  = Get-VM | Select-Object Name, @{N="PowerState"; E={"$($_.PowerState)"}}
Compare-Object $before $after -Property Name, PowerState
```

No output means that no VM is missing, new, or in another power state. Then check the hosts:

```powershell
Get-VMHost | Sort-Object Name | Select-Object Name, ConnectionState, Version, Build
```

- [ ] Every host is `Connected`, and none is still in maintenance mode by mistake
- [ ] Hosts in one cluster have the same build, unless the upgrade isn't finished

## 2. Clusters and Alarms

```powershell
Get-Cluster | Select-Object Name, HAEnabled, DrsEnabled, DrsAutomationLevel
```

Did you switch off HA, DRS or alarms for the change? **Switch them on again.** Then look for new alarms:

```powershell
$root = Get-View (Get-View ServiceInstance).Content.RootFolder
$root.TriggeredAlarmState | ForEach-Object {
    [PSCustomObject]@{
        Object       = (Get-View $_.Entity).Name
        Alarm        = (Get-View $_.Alarm).Info.Name
        Status       = $_.OverallStatus
        Since        = $_.Time
        Acknowledged = $_.Acknowledged
    }
} | Sort-Object Status, Since
```

## 3. Storage and vSAN

On each changed host, this should be **0**:

```bash
esxcli storage core path list | grep -c "State: dead"
```

If you use vSAN:

```bash
esxcli vsan health cluster list
esxcli vsan debug object health summary get
esxcli vsan debug resync summary get
```

- The first command shows **green** for each test. For details of one test: `esxcli vsan health cluster get -t "<test name>"`
- In the second, all objects are in the `healthy` row, and `inaccessible` is **0** ([KB 326551](https://knowledge.broadcom.com/external/article/326551))
- In the third, `Total Number Of Resyncing Objects` is **0**, or falls each time you look

## 4. Network

Follow [Network Validation](../runbooks/network-validation.md). If the change touched NSX, sign in to an **NSX Manager** with SSH:

```text
get cluster status
```

It must say `Overall Status: STABLE`, with every member `UP`. Then, on an **Edge** node, find the Tier-0 service router and check its BGP neighbours:

```text
get gateways
get gateway <uuid> bgp neighbor summary
```

Each neighbour should be `Estab`.

## 5. Backup and Monitoring

- [ ] Run one backup of a VM on a changed host. Don't wait for the night
- [ ] Monitoring still receives data from vCenter
- [ ] Alerts that you silenced are on again

## 6. Applications

A green vCenter doesn't prove that the application works. Ask its owner to sign in and do one normal task, and write down who confirmed it.

## Verify

- [ ] All six checks are good
- [ ] Versions, results and the owner's answer are in the change
- [ ] Look again the next morning: [Daily Health Check](daily-health-check.md)

## See also

- [Pre-Change Checks](pre-change-check.md)
- [Evidence Collection](../runbooks/evidence-collection.md)
- [Troubleshooting](../troubleshooting/index.md)
