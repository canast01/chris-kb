---
tags:
  - jira
  - troubleshooting
  - known-issues
description: "Known Jira Data Center problems with versions and fixes: December 2026 security holes, Jira 12.0 changes and end dates."
---
# Jira — Known Issues

<div class="kb-summary">
Known problems with versions and fixes, checked with Atlassian.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: right
v: "Your version"
t: "Is it in\nthe table?"
f: "Update to the\nfixed version"
c: "Common Issues"
v -> t
t -> f: "yes"
t -> c: "no"
```

Checked on December 29, 2026.

## Security

| Problem | Versions | Fixed in |
|---|---|---|
| Files can be read without signing in: [CVE-2026-21589](https://confluence.atlassian.com/security/cve-2026-21589-arbitrary-file-access-vulnerability-impacts-multiple-products-1870495748.html) | All older ones | 9.12.40, 10.3.26, 11.3.12 |
| The same again: [CVE-2026-21606](https://jira.atlassian.com/browse/JSWSERVER-27106), [CVE-2026-21607](https://jira.atlassian.com/browse/JSWSERVER-27107) | 10.3.26, 11.3.12 | 10.3.27, 11.3.13 |
| Java: [CVE-2026-114938](https://confluence.atlassian.com/security/cve-2026-114938-memory-corruption-in-openjdk-leading-to-possible-remote-code-execution-in-multiple-products-1899528215.html) | 10.3.0 to 10.3.27, 11.3.0 to 11.3.13 | 10.3.28, 11.3.14 |

**Use 11.3.15, 10.3.29 or newer.** More: [Release Notes](../release-notes.md#security-fixes).

## Jira 12.0

| Problem | Do |
|---|---|
| Nobody can work during the first start, because Jira builds the index | Plan the time |
| Webhooks, app links or OAuth stop | [Add the addresses to the allowlist](../architecture/integrations/index.md#the-allowlist-comes-first) |
| An app is off after the upgrade | Get a version for Jira 12 from the vendor |
| Big forms fail, and you use your old `server.xml` | Add `maxParameterCount="10000"` to the `Connector` |
| SQL Server: the certificate isn't accepted | The name in it must match the server |
| Rights for shared teams in Advanced Roadmaps ([JSWSERVER-24779](https://jira.atlassian.com/browse/JSWSERVER-24779)), and link direction in Automation ([JIRAAUTOSERVER-1173](https://jira.atlassian.com/browse/JIRAAUTOSERVER-1173)) | Fixed in 11.3.15, but **not** in 12.0.0 |

## Jira 10 and Later

| Problem | Do |
|---|---|
| The installer can't upgrade | Use the [archive](../operations/install-upgrade/index.md) |
| Webhook addresses with `${issue.key}` fail | Write `{issue.key}` |
| Webhooks arrive a little later | That's normal: Jira sends them in the background since 10.0 |

## Cloud

| Problem | Do |
|---|---|
| `/rest/api/3/search` is gone | Use [`/rest/api/3/search/jql`](../operations/cli-reference/index.md#cloud) |

## Is My Problem a Known Bug?

1. Copy the main part of the error, without names and numbers
2. Search at [jira.atlassian.com](https://jira.atlassian.com/) in the project **JRASERVER** (platform) or **JSWSERVER** (software)
3. Look at *Affects Version* and *Fix Version*

An old version of this page listed errors without a source, and told you to delete the index folder. We removed them.

## See also

- [Common Issues](common-issues/index.md)
- [Release Notes](../release-notes.md)
