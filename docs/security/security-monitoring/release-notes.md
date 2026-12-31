---
tags:
  - security
  - security-monitoring
description: "Microsoft Sentinel leaves the Azure portal after March 31, 2027 and moves to the Defender portal. How to prepare your team and automation."
---
# Security Monitoring — Changes to Know About

<div class="kb-summary">
Security monitoring is a process, so it has no versions. This page lists changes to the tools that affect your work.

*Applies to: Microsoft Sentinel and Wazuh*
</div>

## Before you begin

This isn't a full list. Check the linked pages before you plan a change.

## The Changes

| Date | What changed | What to do |
|---|---|---|
| March 31, 2025 | PCI DSS 10.4.1.1 requires **automated** log reviews | Reading logs by hand is no longer enough for these systems |
| March 31, 2027 | Microsoft Sentinel is no longer supported in the **Azure portal**. It will be only in the **Microsoft Defender portal** | Plan the move now. An earlier date, July 2026, was moved |
| Wazuh 5 | Some parts changed from version 4, including the names of events and parts of the API | Test your scripts and rules before you upgrade |

Moving to the Defender portal doesn't move your data to another workspace.

## Prepare for the Sentinel Move

```d2
direction: down
a: "Do you still work with Sentinel\nin the Azure portal?" {shape: diamond}
b: "Nothing to move"
c: "Check who has access\nin the Defender portal"
d: "Test automation rules, playbooks\nand scripts with test incidents"
e: "Update your instructions and links"
f: "Train the team, then switch"
a -> b: no
a -> c: yes
c -> d
d -> e
e -> f
```

## See also

- [Security Monitoring](index.md)
- [Security Monitoring Procedures](operations/index.md)
- [Microsoft: move Sentinel to the Defender portal](https://learn.microsoft.com/azure/sentinel/move-to-defender)
- [Wazuh documentation](https://documentation.wazuh.com/current/index.html)
