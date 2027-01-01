---
tags:
  - powershell
  - security
description: "Make PowerShell safer: sign-in, limited rights, passwords in scripts, logging and approved scripts."
---
# PowerShell — Security

<div class="kb-summary">
Make PowerShell harder to misuse, without stopping your own work.

*Applies to: PowerShell 7.6 (LTS) and 7.7*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="authentication/"><strong>Authentication</strong><span>How remote sessions check you, and how scripts get passwords.</span></a>
<a class="kb-card" href="access-control/"><strong>Access Control</strong><span>Who may use remote sessions, and which commands.</span></a>
<a class="kb-card" href="encryption/"><strong>Encryption</strong><span>What is encrypted, and what isn't.</span></a>
<a class="kb-card" href="hardening/"><strong>Hardening</strong><span>Logs, limits, and only approved scripts.</span></a>
</div>

!!! note "The execution policy isn't a security border"
    It stops you from starting a script by accident. An attacker can go around it. See [Hardening](hardening/index.md).
