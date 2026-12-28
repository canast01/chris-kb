---
tags:
  - scenarios
  - vmware
  - vxrail
description: "What to do when a VxRail upgrade fails or stops: don't retry, find out what is running, keep the logs, and call Dell."
---
# VxRail Upgrade Failure

<div class="kb-summary">
Don't retry and don't restart anything. Find out which hosts were upgraded, keep the logs, and call Dell support.

*Applies to: VxRail 8.0.x, checked against Dell's VxRail 8.0 administration guide and Broadcom's support articles*
</div>

```d2
direction: down

a: "Upgrade failed\nor stopped"
b: "Is it still running,\nor can't you tell?" {shape: diamond}
c: "Leave it alone.\nCall Dell support"
d: "Are VMs down or\ndata at risk?" {shape: diamond}
e: "Raise a major incident.\nCall Dell now"
f: "Write down each\nhost's version"
g: "Collect the logs"
h: "Open a Dell case"
i: "Fix only what\nDell agrees"
j: "Dell says:\nsafe to retry"
k: "Retry in VxRail\nManager"

a -> b
b -> c: yes
b -> d: no
d -> e: yes
d -> f: no
f -> g
g -> h
h -> i
i -> j
j -> k
```

!!! danger "Don't retry a failed upgrade until Dell support says it's safe"
    Hosts may be on different versions, and work may still be running. Don't retry, resume or cancel the upgrade, or restart anything. Keep the logs, and follow the steps Dell support gives you. This is a general safety rule, not a Dell procedure.

## Step 1: Check whether it's still running

Look in the **VxRail** pages of the cluster, and at **Recent Tasks** in vCenter.

- **Failed, blank or unclear doesn't mean that nothing is running.** If you can't tell, treat it as running
- Upgrades go host by host, so a long wait can be normal while VMs move or vSAN copies data

!!! danger "Don't check the status with the upgrade API"
    `POST /rest/vxm/v1/lcm/upgrade` **starts an upgrade of the whole system**. An older version of this page used that path as a status check. Check upgrades in VxRail Manager and vCenter instead. If you used a real password in an old command or script from this page, tell your security team.

## Step 2: Check the VMs and the storage

1. Are any VMs down? Are any hosts disconnected?
2. Open **Skyline Health** for vSAN. Is any data unavailable, or is a resync running?
3. **Don't take a host out of maintenance mode, or put another one in**, until you know why it's there.

If VMs are down or data is unavailable, call Dell now with the highest priority that fits.

## Step 3: Write down where each host is

These commands only read:

```powershell
# Version and state of every host
Get-Cluster "VxRail-Cluster" | Get-VMHost | Sort-Object Name |
  Select-Object Name, ConnectionState, Version, Build
```

Different builds mean that the upgrade stopped part-way. **A mixed cluster is a temporary state**, so don't leave it like that or start other changes.

## Step 4: Find the likely cause

| What you see | Look at | Who fixes it |
|---|---|---|
| A host can't enter maintenance mode | A VM that can't move: tied to a host, using a local device, or blocked by a DRS rule | You, once Dell agrees |
| Not enough room for the VMs | Free CPU and memory, HA admission control | You, once Dell agrees |
| vSAN stops the upgrade | Skyline Health, resync, free space | You and Dell |
| Time, name or certificate errors | DNS, time servers, certificate dates | You, once Dell agrees |
| Firmware or driver error | The hardware messages in iDRAC | **Dell** |
| A package conflict | Packages added outside VxRail | **Dell**. Don't remove packages yourself |
| "Failed to initialize cluster" on the way to ESX 9.1 (VCF on VxRail) | Hardware support package in VxRail Manager ([KB 455577](https://knowledge.broadcom.com/external/article/455577)) | **Dell** |

## Step 5: Collect the logs

In the vSphere Client, select the cluster and open **Configure**. Then:

| VxRail version | Go to |
|---|---|
| Before 8.0.210 | **VxRail → Troubleshooting → Log Collection → Create** |
| 8.0.210 and later | **VxRail → Support → Troubleshooting** tab **→ Create** |

Choose the log types, wait, then select the bundle and click **Download**. Logs can contain private details, so **only send them the way Dell asks**.

If an upgrade is still running, ask Dell before you collect.

## Step 6: Give Dell the facts

- Service tags, and the VxRail version before and after
- The exact error, the step and the time
- The host list from step 3
- What changed since the last good upgrade
- What you have already done

## Never do this

- **Don't patch with vCenter**, its Lifecycle Manager, or the command line. Only use builds that come through VxRail. If somebody already did, VxRail support has to help repair it ([KB 378865](https://knowledge.broadcom.com/external/article/378865))
- **Don't edit the cluster image** in vCenter ([KB 455577](https://knowledge.broadcom.com/external/article/455577))
- **Don't restore the VxRail Manager VM** or reinstall a host without Dell

## Verify

- [ ] Dell confirms that the upgrade is complete
- [ ] All hosts have the same version and build
- [ ] No host is in maintenance mode by mistake
- [ ] Skyline Health is good, and nothing is resyncing
- [ ] Backups and monitoring work again

## Prevent it

- Run the VxRail pre-check a few days early, and again just before the change
- Fix VMs that can't move, before the window
- With your own vCenter outside VxRail, check whether it must be upgraded first
- Plan time for a Dell call inside the change window

## See also

- [Upgrade Failure Checks](../../products/vxrail/operations/lcm-failure-triage.md)
- [VxRail Pre-Upgrade Checks](../../products/vxrail/operations/pre-upgrade-checks.md)
- [Time problems and sign-in](ntp-drift-sso-certificate.md)
- [Scenarios](index.md)
