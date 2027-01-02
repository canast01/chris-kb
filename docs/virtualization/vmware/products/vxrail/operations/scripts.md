---
tags:
  - operations
  - vmware
  - vxrail
description: "Read VxRail health with the REST API, check by hand before an update, and rules for your own checks. Old upgrade scripts were removed."
---
# VxRail — Scripts

<div class="kb-summary">
Read the state with the API, and check by hand before an update.

*Applies to: Dell VxRail 8.0.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
b: "1. Is an update or\nchange running?"
h: "2. All nodes, vSAN\nand backups good?"
g: "3. Start it in\nVxRail Manager"
s: "Stop.\nGet help if not sure"
b -> h: "no"
h -> g: "yes"
b -> s: "yes"
h -> s: "no"
```
## Before you begin

!!! danger "Don't use the old scripts from this site to approve an update"
    We tested two old update checks with sample data. Both said **OK when the list of hosts was empty**. One said *safe to upgrade* when its own check had failed. Some old scripts also had passwords in commands.

    - Switch off copies that you saved or planned
    - Don't trust their old results
    - Did you use a real password in one? Tell your security team

## Read the State

curl asks for the password, so it isn't saved:

```bash
CA=/path/to/ca.pem
VXM=https://vxm.example.local
curl -sS --cacert "$CA" --user "<account>@vsphere.local" \
  "$VXM/rest/vxm/v1/system" | jq '{version, health}'
```

```text title="Example output (from Dell's cookbook, an older system with a problem)"
{
  "version": "4.7.410-26153554",
  "health": "Critical"
}
```

Long jobs, such as an update or a log bundle, give you a **request ID**. Ask for the state with `/rest/vxm/v1/requests/<id>`.

## Before an Update

This is a general safety rule, and not Dell's procedure. Read Dell's guide and release notes for your versions too.

1. Is any update or change running, in VxRail Manager or vCenter? If you can't tell, **stop**
2. Is **every** node listed, connected and healthy? An empty or short list isn't OK
3. vSAN: all health results, data that still syncs, free space, disks
4. Alarms, hardware, time, DNS and network
5. Tested backups on **another** system, an approval, and a plan if it goes wrong

Anything missing or not clear? **Don't start.** Ask Dell support.

!!! warning "Is an update already running?"
    Don't cancel it, don't start another one, and don't restart anything, not even VxRail Manager.

## If You Write Your Own Check

- An error, a timeout or an empty answer is **UNKNOWN**, and never OK
- Compare with your own list of nodes
- Accept only the health values from Dell's guide for your version. The cookbook shows `Healthy`, `Error` and `Critical`
- No passwords in scripts, and certificate checks stay on
- Only `GET` calls
- Test it with good, bad, empty and broken answers
- A script doesn't approve an update. A person does

Sources: Dell *VxRail 8.0.x Administration Guide* (Rev. 15, June 2026), *Release Notes* (to 8.0.390) and *RESTful API Cookbook* (August 2020). Nothing was run on a real system.

## See also

- [Health Checks](health-checks.md)
- [CLI Reference](cli-reference.md)
- [Pre-Upgrade Checks](pre-upgrade-checks.md)
