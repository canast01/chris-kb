---
tags:
  - inventory
  - vmware
  - reference
description: "Templates for a VMware inventory: clusters, hosts, datastores, networks, versions, accounts, certificates and backups."
---
# VMware — Inventory

<div class="kb-summary">
Templates to write down what you run, who owns it, and how it's protected.

*Applies to: vSphere 8 and 9*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="cluster-inventory/">
  <strong>Clusters</strong>
  <span>Purpose, size, HA, DRS and owner.</span>
</a>

<a class="kb-card" href="host-inventory/">
  <strong>Hosts</strong>
  <span>Hardware, version, support date and state.</span>
</a>

<a class="kb-card" href="datastore-inventory/">
  <strong>Datastores</strong>
  <span>Type, storage system, size and free space.</span>
</a>

<a class="kb-card" href="network-inventory/">
  <strong>Networks</strong>
  <span>Switches, port groups, VLANs and MTU.</span>
</a>

<a class="kb-card" href="management-tools/">
  <strong>Management Tools</strong>
  <span>Consoles, addresses and owners.</span>
</a>

<a class="kb-card" href="version-inventory/">
  <strong>Versions</strong>
  <span>What runs today, and where you want to go.</span>
</a>

<a class="kb-card" href="backup-coverage/">
  <strong>Backup Coverage</strong>
  <span>What's protected, and when a restore was tested.</span>
</a>

<a class="kb-card" href="certificate-inventory/">
  <strong>Certificates</strong>
  <span>End dates, issuers and renewals.</span>
</a>

<a class="kb-card" href="service-accounts/">
  <strong>Service Accounts</strong>
  <span>Purpose, rights, owner and password changes.</span>
</a>

</div>

**Let a script fill in the facts, and write only what a script can't know:** owner, purpose and exceptions. A list that people type by hand is soon wrong.

!!! warning "This list helps attackers too"
    Real names, addresses, accounts and gaps belong in a system with access control, and not on a public page.
