---
tags:
  - security
description: "Venafi Trust Protection Foundation versions 24.1 to 26.2: release dates, end of fixes, and the most important change in each version."
---
# Venafi — Release Notes

<div class="kb-summary">
Which versions exist, and what changed in them.

*Applies to: Trust Protection Foundation, self-hosted (formerly Venafi Trust Protection Platform). Not the cloud service*
</div>

```d2
direction: right
o: "24.1 or older"
m: "25.1"
d: "24.3, 25.1,\n25.3, 26.1"
n: "26.2"
o -> m -> n
d -> n: "directly"
```

## Before you begin

Read the vendor's list of changes for **every** version between yours and the new one.

## Version History

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| 26.2 | December 2026 | New name: Trust Protection Foundation. Stricter check of the log server's certificate. New encryption for PKCS#12 files. ACME version 1 is gone | [Changes](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/important_considerations.php), [known issues](https://docs.venafi.com/Docs/current/TopNav/Content/Release-Documents/Readme.php) |
| 26.1 | 28 May 2026 | Entrust as its own CA and reports by FTP are gone | Fixes until 28 May 2028. [Source](https://knowledgebase.paloaltonetworks.com/KCSArticleDetail?lang=en_US&id=kA1hj00000014UjCAI) |
| 25.3 | 16 Nov 2025 | Needs the WebView2 runtime | Fixes until 16 Nov 2027. [Source](https://knowledgebase.paloaltonetworks.com/KCSArticleDetail?lang=en_US&id=kA1hj00000014UjCAI) |
| 25.1 | 17 Apr 2025 | Windows Server 2012 isn't supported | Fixes until 16 Apr 2027. [Source](https://knowledgebase.paloaltonetworks.com/KCSArticleDetail?lang=en_US&id=kA1hj00000014UjCAI) |
| 24.3 | 23 Sep 2024 | SQL Server 2012 isn't supported | **No more fixes** since 22 Sep 2026. [Source](https://knowledgebase.paloaltonetworks.com/KCSArticleDetail?lang=en_US&id=kA1hj00000014UjCAI) |
| 24.1 | 22 Apr 2024 | | **No more fixes** since 21 Apr 2026. [Source](https://knowledgebase.paloaltonetworks.com/KCSArticleDetail?lang=en_US&id=kA1hj00000014UjCAI) |

Version 26.2 fixes 11 security problems, and 2 of them are *high*. The vendor doesn't give details.

## Upgrade Path

- From 24.3 or newer, you can go directly to 26.2
- From 24.1 or older, go to 25.1 first, on all servers

See [the steps and what can break](operations/install-upgrade/index.md).

## See also

- [Known issues](troubleshooting/known-issues.md)
- [Vendor: upgrade paths](https://docs.venafi.com/Docs/current/TopNav/Content/Install/r-supported-upgrade-paths-tpp.php)
