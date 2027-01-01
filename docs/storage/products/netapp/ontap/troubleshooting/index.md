---
tags:
  - netapp
  - troubleshooting
description: "Fix ONTAP problems: full volumes, shares that do not work, slow storage, failed disks and takeover."
---
# ONTAP — Troubleshooting

<div class="kb-summary">
Something is full, slow or gone? Start here.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="common-issues/"><strong>Common Issues</strong><span>Full, slow, no access, or a broken disk.</span></a>
<a class="kb-card" href="diagnostics/"><strong>Diagnostics</strong><span>Commands that only read.</span></a>
<a class="kb-card" href="known-issues/"><strong>Known Issues</strong><span>Real bugs, and traps in upgrades.</span></a>
<a class="kb-card" href="escalation/"><strong>Escalation</strong><span>When to call NetApp, and what to collect.</span></a>
</div>

**First step:**

```bash
system health alert show
storage failover show
```

The first should be empty. The second should say `true` for each node.
