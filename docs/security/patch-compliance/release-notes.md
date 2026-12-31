---
tags:
  - security
  - patch-compliance
description: "WSUS is deprecated and leaves Windows Server 2028, a critical WSUS security update from October 2025, and new US patch deadlines from June 2026."
---
# Patch Compliance — Changes to Know About

<div class="kb-summary">
Patch compliance is a process, so it has no versions. This page lists changes that affect how you patch.

*Applies to: WSUS on Windows Server, and organizations that use CISA deadlines*
</div>

## Before you begin

This isn't a full list. Check the linked pages before you plan a change.

## The Changes

| Date | What changed | What to do |
|---|---|---|
| September 20, 2024 | Microsoft stopped developing WSUS. It stays supported in the versions of Windows Server that have it | No rush, but plan what comes next |
| October 23, 2025 | Critical security update for WSUS, CVE-2025-59287. **It was used in real attacks.** The update of October 14 didn't fix it completely | Check that every WSUS server has the October 23 update or a later one, **and was restarted** |
| June 10, 2026 | CISA replaced its rule BOD 22-01 with [BOD 26-04](https://www.cisa.gov/news-events/directives/bod-26-04-prioritizing-security-updates-based-risk). Deadlines now depend on four questions | It binds only US federal civilian agencies. Others can use the idea. See [How Fast to Fix](../vulnerability-management/index.md#how-fast-to-fix) |
| Windows Server 2028 (preview) | The WSUS role is **removed**. Microsoft says plans can still change before release | You can keep WSUS on Windows Server 2025 or earlier, and still update Windows Server 2028 from there |

## What Comes After WSUS?

```d2
direction: down
a: "Can your servers use\na cloud service?" {shape: diamond}
b: "Look at Azure Update Manager\nfor servers"
c: "Keep WSUS on a supported\nWindows Server"
d: "Watch for Microsoft's plan\nfor closed networks"
a -> b: yes
a -> c: no
c -> d
```

## Protect the WSUS Server

- Never make it reachable from the internet
- Allow ports 8530 and 8531 only from the computers that use it
- Patch it first. It can send software to all the others

## See also

- [Patch Compliance](index.md)
- [Patch Compliance Procedures](operations/index.md)
- [Microsoft: features removed from Windows Server](https://learn.microsoft.com/windows-server/get-started/removed-deprecated-features-windows-server)
- [CISA: WSUS vulnerability CVE-2025-59287](https://www.cisa.gov/news-events/alerts/2025/10/24/microsoft-releases-out-band-security-update-mitigate-windows-server-update-service-vulnerability-cve)
