---
tags:
  - reference
  - incident-response
description: "Playbooks for the five most common infrastructure incidents, with the first rules for the first ten minutes."
---
# Incident Response Playbooks

<div class="kb-summary">
Something is broken now. Take the playbook that fits, and go step by step. Nothing fits? [Choose what you see](../../broken.md).

*Applies to: VMware, storage, backup and replication*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="ransomware-detection/">
  <strong>Ransomware</strong>
  <span>Files are being encrypted. Get security in at once.</span>
</a>

<a class="kb-card" href="vcenter-unreachable/">
  <strong>vCenter Can't Be Reached</strong>
  <span>The VMs normally keep running.</span>
</a>

<a class="kb-card" href="host-disconnected/">
  <strong>ESXi Host Disconnected</strong>
  <span>Are its VMs still running? Check that first.</span>
</a>

<a class="kb-card" href="storage-array-full/">
  <strong>Storage Is Full</strong>
  <span>VMs stop, or can't write.</span>
</a>

<a class="kb-card" href="replication-lag-alert/">
  <strong>Replication Is Behind</strong>
  <span>The copy on the other site is too old.</span>
</a>

</div>

## The first ten minutes

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "What exactly fails?\nSince when? For whom?"
s: "Could it be\nan attack?" {shape: diamond}
x: "Call security.\nDon't restart or clean up"
c: "What changed last?"
p: "Take the playbook"
a -> s
s -> x: "yes"
s -> c: "no"
c -> p
```

1. **Look before you act.** A restart can delete the evidence, or make it worse.
2. **One person decides,** another one writes down every step with the time.
3. **Tell people early,** even when you only know that something is wrong.
4. Change **one thing at a time.** Undo it if it doesn't help.
5. Open the vendor case early. You can close it again.

## Afterwards

Within a week: what happened, why, what helped, and **which check would have shown it earlier**. Add that check to your [monitoring](../monitoring-thresholds/index.md).
