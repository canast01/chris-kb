---
tags:
  - vxrail
description: "VxRail Manager: check the service, follow updates, collect logs, fix the connection to Dell and look after certificates."
---
# VxRail Manager

<div class="kb-summary">
Look after VxRail Manager itself, and collect data for Dell.

*Applies to: Dell VxRail 8.0*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="service-health/">
  <strong>Service Health</strong>
  <span>Does it run? Page, API and restore.</span>
</a>

<a class="kb-card" href="lifecycle-jobs/">
  <strong>Update Jobs</strong>
  <span>Follow a running update.</span>
</a>

<a class="kb-card" href="support-bundles/">
  <strong>Support Bundles</strong>
  <span>Collect data for a Dell case.</span>
</a>

<a class="kb-card" href="logs/">
  <strong>Logs</strong>
  <span>Which logs there are.</span>
</a>

<a class="kb-card" href="connectivity/">
  <strong>Connection to Dell</strong>
  <span>Account, heartbeat and API.</span>
</a>

<a class="kb-card" href="certificates/">
  <strong>Certificates</strong>
  <span>Renew and import.</span>
</a>

</div>

## If VxRail Manager is down

Your VMs **keep running**. You can't start updates, and Dell gets no messages from the cluster. Check these in order:

1. Is the VM switched on in vCenter?
2. Are DNS and the clock right?
3. Has the certificate expired?
4. Then collect logs and open a case with Dell. **Don't delete the VM.**
