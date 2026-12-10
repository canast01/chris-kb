---
description: "VxRail 8.0.x deployment: planning, Day 1 bring-up through the wizard or API with a dry run, and cluster expansion, from Dell's documentation."
tags:
  - deployment
  - vmware
  - vxrail
search:
  boost: 1.5

---
# VxRail — Deploy

<div class="kb-summary">
Deploying VxRail: plan the network with Dell's Network Planning Guide, rack the nodes and top-of-rack switches, then run the Day 1 bring-up from the VxRail Manager wizard or the VxRail API (validate with a dry run first); expand later by powering on new nodes that VxRail Manager discovers.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system. Earlier versions of this page used commands that aren't in Dell's documents; they've been removed. Dell or a
partner often performs the initial deployment; Dell publishes the full procedure in SolVe Online.

- Plan VLANs, IPs, DNS, NTP and the vCenter option (VxRail-managed or customer-managed) with Dell's **VxRail Network
  Planning Guide**.
- Configure the top-of-rack switches, including IPv6 multicast on the management VLAN for node discovery.

```mermaid
flowchart LR
    A["Plan network"] --> B["Rack nodes,<br/>switches"] --> C["Set VxRail<br/>Manager IP"] --> D["Dry run"] --> E["Day 1 bring-up"]
```

## Day 1 Bring-Up through the API

From the VxRail API cookbook:

1. Set the VxRail Manager IP: `POST /rest/vxm/v1/network/vxrail-manager`.
2. Validate the JSON configuration: `POST /rest/vxm/v1/system/initialize?dryrun=true`, and watch
   `/rest/vxm/v1/system/initialize/status`.
3. When the dry run reports no warnings or errors, run `POST /rest/vxm/v1/system/initialize` and watch the same status
   endpoint.

The VxRail Manager first-run wizard does the same steps interactively.

## Expansion

Power on new nodes; VxRail Manager detects them. Use **Expand a cluster** in VxRail Manager; up to six nodes can be added
in parallel.

## Verify

- The cluster appears in vCenter with the VxRail plug-in, and VxRail health shows no errors

---

## See also

- [VxRail — How It Works (VMware Platform)](../architecture/how-it-works/)
- [VxRail — Health Checks](../operations/health-checks/)
- [VxRail — Common Issues](../troubleshooting/common-issues/)
