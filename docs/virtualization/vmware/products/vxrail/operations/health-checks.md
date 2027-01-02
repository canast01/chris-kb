---
tags:
  - operations
  - vmware
  - vxrail
description: "A short VxRail health routine: VxRail views in the vSphere Client, contact with Dell, changes from the standard, API status and backups."
---
# VxRail — Health Checks

<div class="kb-summary">
A short routine for the health of a VxRail cluster.

*Applies to: Dell VxRail 8.0.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. VxRail views\nin vSphere Client"
b: "2. Contact\nwith Dell"
c: "3. Changes from\nthe standard"
e: "4. API"
f: "5. Backup"
a -> b -> c -> e -> f
```
## Before you begin

- A vCenter account that can read is enough
- For the API: the certificate of your CA in a file, and `jq`
- No answer, or an empty one, means **UNKNOWN**, not healthy

## Run This Routine

**1. In the vSphere Client,** open the *VxRail* views of the cluster. Look at health, events, disks, nodes, power supplies and network cards.

**2. VxRail > Support:** was the last contact with Dell a short time ago?

**3. Changes:** does *Continuously Validated State* show **no** drift? And is the sign for updates not red?

**4. Ask the API.** curl asks for the password, so it isn't saved:

```bash
CA=/path/to/ca.pem
VXM=https://vxm.example.local/rest/vxm/v1
ACCOUNT=<account>@vsphere.local
curl -sS --cacert "$CA" --user "$ACCOUNT" "$VXM/system" |
  jq '{version, health, vc_connected, network_connected, baseline_drifted}'
curl -sS --cacert "$CA" --user "$ACCOUNT" "$VXM/hosts" |
  jq '.[] | {hostname, health, operational_status}'
```

```text title="What to look for"
system: healthy, both "connected" values true, baseline_drifted false.
hosts:  EVERY node of your cluster is listed, and healthy.
```

Count the nodes. A missing node is a problem, even if all others are healthy.

**5. Backup:** did the last backup of VxRail Manager work? Does any password end soon?

## Verify

- No critical alarm, all nodes are there, no drift, and a good backup

Something is wrong? [Common Issues](../troubleshooting/common-issues.md). Before an update, do these [checks](scripts.md#before-an-update) too.

Sources: Dell *VxRail 8.0.x Administration Guide* (Rev. 15, June 2026), *Release Notes* (to 8.0.390) and *RESTful API Cookbook* (August 2020). Nothing was run on a real system.

## See also

- [Procedures](procedures.md)
- [CLI Reference](cli-reference.md)
- [Daily Checks](daily-checks.md)
