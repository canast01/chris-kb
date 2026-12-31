---
tags:
  - vmware
search:
  boost: 2
description: "VMware pages: what to do when something is broken, health checks, and all products from vCenter and ESX to vSAN, NSX and VCF."
---
# VMware Platform

<div class="kb-summary">
Something is broken, a daily check, or a product: start here.

*Applies to: vSphere 8 and 9, and the products around it*
</div>

## What do you need?

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="operations/troubleshooting/">
  <strong>Something is broken</strong>
  <span>Find out how much is affected, then the right page.</span>
</a>

<a class="kb-card" href="operations/morning-health-check/">
  <strong>Morning check</strong>
  <span>Every step only reads.</span>
</a>

<a class="kb-card" href="operations/runbooks/">
  <strong>Runbooks</strong>
  <span>Incidents and planned work, step by step.</span>
</a>

</div>

## Products

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="products/vcenter/">
  <strong>vCenter</strong>
  <span>Controls hosts, clusters, rights and updates.</span>
</a>

<a class="kb-card" href="products/esxi/">
  <strong>ESX (ESXi)</strong>
  <span>The host system that runs the VMs.</span>
</a>

<a class="kb-card" href="products/vsan/">
  <strong>vSAN</strong>
  <span>One storage from the disks in the hosts.</span>
</a>

<a class="kb-card" href="products/nsx/">
  <strong>NSX</strong>
  <span>Virtual networks, gateways and firewall.</span>
</a>

<a class="kb-card" href="products/vmware-cloud-foundation/">
  <strong>Cloud Foundation (VCF)</strong>
  <span>All parts together, version 9.</span>
</a>

<a class="kb-card" href="products/vxrail/">
  <strong>VxRail</strong>
  <span>Dell servers with vSphere and vSAN.</span>
</a>

<a class="kb-card" href="products/aria-operations/">
  <strong>Aria Operations</strong>
  <span>Health, alerts and capacity.</span>
</a>

<a class="kb-card" href="products/aria-operations-for-logs/">
  <strong>Aria Operations for Logs</strong>
  <span>Search the logs of all systems.</span>
</a>

<a class="kb-card" href="products/aria-operations-for-networks/">
  <strong>Aria Operations for Networks</strong>
  <span>See who talks to whom.</span>
</a>

<a class="kb-card" href="products/aria-automation/">
  <strong>Aria Automation</strong>
  <span>Teams order VMs themselves.</span>
</a>

<a class="kb-card" href="products/aria-suite-lifecycle/">
  <strong>Aria Suite Lifecycle</strong>
  <span>Install and update the Aria products.</span>
</a>

<a class="kb-card" href="products/srm/">
  <strong>Site Recovery Manager</strong>
  <span>Switch to the second site with a plan.</span>
</a>

<a class="kb-card" href="products/vsphere-replication/">
  <strong>vSphere Replication</strong>
  <span>Copy VMs to a second site.</span>
</a>

<a class="kb-card" href="products/tanzu/">
  <strong>Kubernetes on vSphere</strong>
  <span>Supervisor and VKS, before: Tanzu.</span>
</a>

<a class="kb-card" href="products/horizon/">
  <strong>Horizon</strong>
  <span>Virtual desktops, now from Omnissa.</span>
</a>

<a class="kb-card" href="products/powercli/">
  <strong>PowerCLI</strong>
  <span>Scripts for all of it.</span>
</a>

</div>

## Learn and look up

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="operations/">
  <strong>Operations</strong>
  <span>Checks, runbooks and troubleshooting.</span>
</a>

<a class="kb-card" href="topics/">
  <strong>Topics</strong>
  <span>HA, DRS, snapshots and storage in special cases.</span>
</a>

<a class="kb-card" href="internals/">
  <strong>Internals</strong>
  <span>How vSphere works inside.</span>
</a>

<a class="kb-card" href="reference/">
  <strong>Reference</strong>
  <span>Versions, licences, standards and quick lists.</span>
</a>

<a class="kb-card" href="../../certifications/vmware/">
  <strong>Certifications</strong>
  <span>The exams for version 9.</span>
</a>

</div>

## How the parts fit together

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
v: "vCenter\ncontrols all hosts"
e: "ESX hosts\nrun the VMs"
s: "vSAN\nstorage"
n: "NSX\nnetworks"
v -> e
e -> s
e -> n
```

**If vCenter is down, your VMs keep running.** You just can't manage them in one place, and DRS stops.

## New names

In version 9, **Aria Operations** is *VCF Operations* and **Aria Automation** is *VCF Automation*. **ESXi** is again called *ESX*. The pages here for Aria are about version 8.18, unless they say something else.
