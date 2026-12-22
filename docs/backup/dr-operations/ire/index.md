---
tags:
  - dr
  - security
description: "Isolated recovery environment (IRE): a separate place to rebuild systems after ransomware, when you can't trust production, its administrators' accounts or its domain."
---
# Isolated Recovery Environment (IRE)

<div class="kb-summary">
After a ransomware attack, you can't trust production, its domain or its administrator accounts. An IRE is a separate environment with protected backups, where you rebuild and check systems before they go back. Normal failover doesn't help, because replication also copies the damage.
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="isolation/"><strong>Isolation</strong><span>What must be separate, and how to check it.</span></a>
<a class="kb-card" href="security/"><strong>Security</strong><span>Accounts, approvals, logs and evidence.</span></a>
<a class="kb-card" href="restore/"><strong>Restore</strong><span>Choose a recovery point and rebuild in the right order.</span></a>
<a class="kb-card" href="clean-room/"><strong>Clean Room</strong><span>Examine and clean restored systems.</span></a>
<a class="kb-card" href="validation/"><strong>Validation</strong><span>Approvals before anything returns to production.</span></a>
</div>
