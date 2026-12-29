---
tags:
  - dell
description: "Dell PowerPath gives a server several paths to the same disk, so one broken cable or switch does not stop the app."
---
# Dell PowerPath

<div class="kb-summary">
PowerPath gives a server several paths to the same disk, so one broken cable or switch doesn't stop the app.

*Applies to: PowerPath*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="architecture/">
  <strong>Architecture</strong>
  <span>How it works, integrations, and design standards.</span>
</a>

<a class="kb-card" href="operations/">
  <strong>Operations</strong>
  <span>CLI reference, health checks, procedures, lifecycle, backup, and scripts.</span>
</a>

<a class="kb-card" href="security/">
  <strong>Security</strong>
  <span>Authentication, access control, encryption, and hardening.</span>
</a>

<a class="kb-card" href="troubleshooting/">
  <strong>Troubleshooting</strong>
  <span>Common issues, diagnostics, and escalation.</span>
</a>

</div>

## How it works in one picture

The app sees **one disk**. PowerPath sends the data over the paths that work.

```d2
direction: down
a: "App: sees one disk"
p: "PowerPath on the server"
x: "Adapter 1, fabric A"
y: "Adapter 2, fabric B"
s: "Storage array" {shape: cylinder}
a -> p
p -> x -> s
p -> y -> s
```

## Start here

| What you need | Page |
|---|---|
| A server lost its disks | [First response](operations/common-issues.md) |
| A path is dead or missing | [Common issues](troubleshooting/common-issues.md) |
| The routine check | [Health checks](operations/health-checks.md) |
| Before SAN work, or to add a disk | [Procedures](operations/procedures.md) |
| Upgrade PowerPath or the kernel | [Install and upgrade](operations/install-upgrade.md) |
| You're new to PowerPath | [Learning path](learning-path/index.md) |

## Three things to remember

1. **"No dead paths" isn't proof.** A missing path isn't listed, and a failed command shows nothing. Compare with your list.
2. **`powermt restore` is a change, not a check.** It tests paths and can mark them dead. It doesn't bring back settings.
3. **Only one multipath tool for each disk.** Don't let PowerPath and Linux multipath manage the same one.
