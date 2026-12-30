---
tags:
  - confluence
  - release-notes
description: "Supported Confluence versions, end dates, December 2026 security fixes, changes in Confluence 11, and the end of Data Center in 2029."
---
# Confluence — Release Notes

<div class="kb-summary">
Which Confluence version to run, what changed, and when support ends.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: right
a: "Which version\ndo I have?"
b: "Is it still\nsupported?"
c: "Is it fixed?"
d: "Upgrade"
a -> b
b -> c
c -> d: "no"
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Which Version to Run

| You want | Version on December 29, 2026 |
|---|---|
| Few changes (Long Term Support) | **10.2.23** or later |
| The newest functions | **11.1.0** or later |
| You're still on 9.2 | **9.2.31**, and plan the move now. It ends on March 31, 2027 |

Check yours: **General Configuration > System Information**, or see [CLI Reference](operations/cli-reference/index.md#version-and-size).

## Supported Versions

| Version | Support ends | Source |
|---|---|---|
| 11.1 | We didn't find a date. The version came out on December 1, 2026 | [Release notes](https://confluence.atlassian.com/doc/confluence-11-1-release-notes-1904902356.html) |
| 11.0 | October 8, 2028 | [End of support](https://confluence.atlassian.com/support/atlassian-support-end-of-life-policy-201851003.html) |
| 10.2 LTS | March 31, 2028 | [End of support](https://confluence.atlassian.com/support/atlassian-support-end-of-life-policy-201851003.html) |
| 10.1 | October 7, 2027 | [End of support](https://confluence.atlassian.com/support/atlassian-support-end-of-life-policy-201851003.html) |
| 10.0 | August 5, 2027 | [End of support](https://confluence.atlassian.com/support/atlassian-support-end-of-life-policy-201851003.html) |
| 9.2 LTS | March 31, 2027 | [End of support](https://confluence.atlassian.com/support/atlassian-support-end-of-life-policy-201851003.html) |
| 8.9, 9.0, 9.1 | Ended in 2026 | [End of support](https://confluence.atlassian.com/support/atlassian-support-end-of-life-policy-201851003.html) |

Versions 9.3, 9.4 and 9.5 end between February and June 2027.

## The End of Data Center

| Date | What happens |
|---|---|
| March 30, 2026 | New customers can't buy it any more |
| March 30, 2028 | Customers can't add people or apps any more |
| **March 28, 2029** | **Licenses end. Confluence becomes read-only** |

Plan the move to Cloud, or to another product, now.

## Security Fixes

| Problem | Who is affected | Fixed in |
|---|---|---|
| [**CVE-2026-90436**](https://confluence.atlassian.com/security/cve-2026-90436-remote-code-execution-in-confluence-data-center-1874560038.html): someone can run code on the server. 9.3 of 10 | Versions 9.x and older, if the **old remote API** (XML-RPC and SOAP) is on. It's off by default, and gone since 10.0 | 9.2.28 |
| [**Bulletin of December 9, 2026**](https://confluence.atlassian.com/security/security-bulletin-december-9-2026-1904017739.html): several serious problems | 9.2.0 to 9.2.30, 10.2.0 to 10.2.20, 11.0.0 and 11.0.1, and older ones | **9.2.31, 10.2.22, 11.1.0** |

!!! danger "Can't upgrade today?"
    For CVE-2026-90436: go to **General Configuration > Further Configuration**, clear **Remote API (XML-RPC & SOAP)**, and save. Then open `https://confluence.example.com/plugins/servlet/soap-axis1/confluenceservice-v2`. It must answer **403**. This doesn't fix the other problems.

Atlassian publishes new bulletins [each month](https://confluence.atlassian.com/security).

## New in 11.1

- **You can't do a rolling upgrade to 11.1.** All nodes must stop, also a separate Synchrony cluster
- Tomcat is stricter. Don't copy an old `context.xml`. Start from the new files
- Check your database on [Supported Platforms](https://confluence.atlassian.com/doc/supported-platforms-207488198.html) before you start

Source: [upgrade notes](https://confluence.atlassian.com/doc/confluence-11-1-upgrade-notes-1904476292.html).

## New in 11.0

| Change | What you do |
|---|---|
| Only Java 25. PostgreSQL 16, SQL Server 2019 and Oracle 19c are gone | Upgrade the database first |
| **Restore from local drive** is off | Copy the file to `restore/`, or set `confluence.restore.from.local.drive.enabled` for a short time |
| Custom HTML and layouts can't be changed | Check if you use them |
| [Rate limiting](security/hardening/index.md#rate-limits) is on | Test your scripts |
| Stricter rules for scripts in pages (CSP) | Test your apps |
| The allowlist also covers webhooks, OAuth and app updates | [Add your addresses](architecture/integrations/index.md#the-allowlist-comes-first) |
| Old attachment storage (`ver003`) is gone | The move to `v4` must be **finished before** you upgrade |
| The database table `BANDANA` is gone | Old SQL commands that use it don't work |
| Apps in the old format don't start | Check each app |

Source: [release notes](https://confluence.atlassian.com/doc/confluence-11-0-release-notes-1875247238.html).

## See also

- [Install and Upgrade](operations/install-upgrade/index.md)
- [Known Issues](troubleshooting/known-issues.md)
