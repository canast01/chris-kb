---
description: "VxRail 8.0.x troubleshooting overview: health, passwords, upgrade readiness, log bundles and Dell support."
tags:
  - troubleshooting
  - vxrail
search:
  boost: 1.5

---
# VxRail — Troubleshooting

<div class="kb-summary">
Troubleshooting VxRail 8.0.x: check VxRail health and events in the vSphere Client, expired passwords that mute monitoring, the Update Advisor Report for upgrade problems, then collect a log bundle and open a Dell service request.

*Applies to: Dell VxRail 8.0.x (documentation through 8.0.390)*
</div>

## Before you begin

<!-- b1-vx -->
Facts come from Dell's **VxRail 8.0.x Administration Guide** (Rev. 15, June 2026), **VxRail 8.0.x Release Notes** (through 8.0.390, August 2026), **VxRail Security Configuration Guide** (Rev. 15, July 2025) and **VxRail RESTful API Cookbook** (August 2020), all from Dell Support. Nothing was run on a real system.

```mermaid
flowchart LR
    A["VxRail health,<br/>events"] --> B["Passwords,<br/>connectivity"] --> C["Log bundle"] --> D["Dell SR"]
```

## Pages

- [Common Issues](common-issues.md): symptoms and first checks
- [Diagnostics](diagnostics.md): log bundles
- [Escalation](escalation.md): what Dell support needs
- [Known Issues](known-issues.md): examples from the release notes
