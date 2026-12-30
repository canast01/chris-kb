---
tags:
  - jira
description: "Supported Jira versions, end dates, December 2026 security fixes, changes in Jira 12.0, and the end of Data Center in 2029."
---
# Jira — Release Notes

<div class="kb-summary">
Which Jira version to use, which security fixes you need, and when support ends.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: right
a: "11.3.12 or 10.3.26\nstill has holes"
b: "11.3.15 or 10.3.29\nuse this or newer"
c: "12.0\ntest your apps first"
d: "March 28, 2029\nData Center ends"
a -> b: "now"
b -> c
c -> d
```

Checked with Atlassian on December 29, 2026.

## Security Fixes

!!! danger "Check your version today"
    **Use at least 11.3.15 or 10.3.29.** Atlassian [recommends these two](https://confluence.atlassian.com/security/security-bulletin-december-9-2026-1904017739.html) since December 9, 2026.

| Problem | Hits | Fixed in |
|---|---|---|
| [CVE-2026-21589](https://confluence.atlassian.com/security/cve-2026-21589-arbitrary-file-access-vulnerability-impacts-multiple-products-1870495748.html) (critical): anyone can read some files, without signing in | **All** older versions | 9.12.40, 10.3.26, 11.3.12 |
| [CVE-2026-21606](https://jira.atlassian.com/browse/JSWSERVER-27106) and [CVE-2026-21607](https://jira.atlassian.com/browse/JSWSERVER-27107) (high): the same kind of problem | **Only 10.3.26 and 11.3.12** | 10.3.27, 11.3.13 |
| [CVE-2026-114938](https://confluence.atlassian.com/security/cve-2026-114938-memory-corruption-in-openjdk-leading-to-possible-remote-code-execution-in-multiple-products-1899528215.html) (critical): Java, may let someone run code | Bundled Java up to 10.3.27 and 11.3.13, on x86 | 10.3.28, 11.3.14 |

- **The first fix brought new holes.** If you stopped at 11.3.12 or 10.3.26, you must update again
- **Your own Java?** Then update it too: 21.0.13.1 or 25.0.5.1, or newer
- **Can't update now?** Take Jira off the internet. The page for CVE-2026-21589 has rules for your proxy
- **Was Jira open to the internet before the fix?** Someone may have read files. Ask your security team to check the access logs, and [replace the secrets](security/hardening/index.md#after-a-possible-break-in)

New fixes come every month. Read [Atlassian's bulletins](https://www.atlassian.com/trust/security/advisories).

## Supported Versions

| Version | Support ends | Note | Source |
|---|---|---|---|
| 12.0 | Not listed yet. Normally two years after December 9, 2026 | New | [Release notes](https://confluence.atlassian.com/jirasoftware/jira-software-12-0-x-release-notes-1721012950.html) |
| **11.3** | March 31, 2028 | **Long Term Support** | [Policy](https://confluence.atlassian.com/support/atlassian-end-of-support-policy-201851003.html) |
| 11.2 | November 6, 2027 | | [Policy](https://confluence.atlassian.com/support/atlassian-end-of-support-policy-201851003.html) |
| 11.1 | September 24, 2027 | | [Policy](https://confluence.atlassian.com/support/atlassian-end-of-support-policy-201851003.html) |
| 11.0 | August 13, 2027 | | [Policy](https://confluence.atlassian.com/support/atlassian-end-of-support-policy-201851003.html) |
| 10.7 | June 13, 2027 | | [Policy](https://confluence.atlassian.com/support/atlassian-end-of-support-policy-201851003.html) |
| 10.6 | April 23, 2027 | | [Policy](https://confluence.atlassian.com/support/atlassian-end-of-support-policy-201851003.html) |
| 10.5 | March 12, 2027 | | [Policy](https://confluence.atlassian.com/support/atlassian-end-of-support-policy-201851003.html) |
| **10.3** | March 31, 2027 (was December 5, 2026) | **Long Term Support** | [Policy](https://confluence.atlassian.com/support/atlassian-end-of-support-policy-201851003.html) |
| 10.4 | **January 22, 2027** | Ends soon | [Policy](https://confluence.atlassian.com/support/atlassian-end-of-support-policy-201851003.html) |
| 10.2, 10.1, 10.0, 9.x | Ended | Upgrade now | [Policy](https://confluence.atlassian.com/support/atlassian-end-of-support-policy-201851003.html) |

Security fixes usually come only for the Long Term Support versions and the newest one.

## Data Center Ends in 2029

| Date | What happens |
|---|---|
| March 30, 2026 | New customers can't buy it any more |
| March 30, 2028 | Last day to buy more users, for existing customers |
| **March 28, 2029** | Licenses end. Jira becomes **read-only** |

Longer support is possible only as an exception. Start with a list of your apps, because some don't exist for Cloud. Source: [Atlassian](https://www.atlassian.com/licensing/data-center-end-of-life).

## What Changes in 12.0

| Change | What to do |
|---|---|
| Java 25 only | Update Java if you use your own |
| The index is built again at the first start, **and nobody can work during that time** | Measure it on a test system |
| Old "transformed" apps are turned off | Ask each vendor for a version for Jira 12 |
| Webhooks, app links and OAuth follow the allowlist | [Add their addresses first](architecture/integrations/index.md#the-allowlist-comes-first) |
| Stricter certificate check for SQL Server | Check that the name in the certificate is right |
| `server.xml` needs `maxParameterCount="10000"` | Keep it when you copy your settings. Big forms fail without it |

12.0.0 also **lacks two fixes from 11.3.15**: rights for shared teams in Advanced Roadmaps, and link direction in Automation. If you use these, wait for the next 12.0 version. Source: [release notes](https://confluence.atlassian.com/jirasoftware/jira-software-12-0-x-release-notes-1721012950.html).

## Which Version Do I Have?

```bash
curl -s https://jira.example.com/rest/api/2/serverInfo | python3 -m json.tool | grep '"version"'
```

Or look at **System > System info**.

## See also

- [Install and Upgrade](operations/install-upgrade/index.md)
- [Hardening](security/hardening/index.md)
