---
tags:
  - san
description: "Run Cisco MDS 9000 storage switches on NX-OS 9.4: how they work, deploy, zones, upgrades, backups, security and problems."
---
# Cisco MDS

<div class="kb-summary">
How to run Cisco MDS switches, which connect servers to their storage over Fibre Channel.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

!!! danger "Update to NX-OS 9.4(5a)"
    Cisco published security holes rated up to 9.8 in October 2026. They affect every MDS switch, and 9.3 and older get no fix. See [Release Notes](release-notes.md).

<div class="kb-grid kb-grid-2">

<a class="kb-card" href="architecture/">
  <strong>Architecture</strong>
  <span>How it works, design rules, models, limits and ports.</span>
</a>

<a class="kb-card" href="deploy/">
  <strong>Deploy</strong>
  <span>From an unopened switch to a working fabric.</span>
</a>

<a class="kb-card" href="operations/">
  <strong>Operations</strong>
  <span>Zones, daily checks, upgrades, backups and scripts.</span>
</a>

<a class="kb-card" href="security/">
  <strong>Security</strong>
  <span>Sign-in, roles, encryption, and what stops an attacker.</span>
</a>

<a class="kb-card" href="troubleshooting/">
  <strong>Troubleshooting</strong>
  <span>A host lost its storage, a port is down, or a link is isolated.</span>
</a>

<a class="kb-card" href="learning-path/">
  <strong>Learning Path</strong>
  <span>Learn it in five steps.</span>
</a>

<a class="kb-card" href="release-notes/">
  <strong>Release Notes</strong>
  <span>Which version to run, and when support ends.</span>
</a>

</div>

## Find It Fast

| You want to | Go to |
|---|---|
| Give a new host its storage | [Add a Zone](operations/procedures.md#add-a-zone) |
| Find out why a host lost its storage | [Common Issues](troubleshooting/common-issues.md#a-host-cant-see-its-storage) |
| Upgrade a switch | [Install and Upgrade](operations/install-upgrade.md) |
| Save the settings, or put them back | [Backup and Restore](operations/backup-restore.md) |
| Look up a command | [Command Reference](operations/cli-reference.md) |
| Protect a switch | [Hardening](security/hardening.md) |

!!! warning "One fabric at a time"
    Change fabric A, check that every host has all its paths, and only then change fabric B.

## See also

- [Nexus Dashboard](../nexus-dashboard/index.md)
- [How It Works](architecture/how-it-works.md)
- [Escalation](troubleshooting/escalation.md)
