---
tags:
  - confluence
  - troubleshooting
  - known-issues
description: "Known Confluence Data Center problems with versions and fixes: December 2026 security holes, version 11 changes and removed Cloud addresses."
---
# Confluence — Known Issues

<div class="kb-summary">
Known problems with versions and fixes, checked with Atlassian.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: right
a: "Your version"
b: "In the table?"
c: "Upgrade or\nworkaround"
a -> b
b -> c: "yes"
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** nothing to read this page. An administrator for the fixes
- **Changes:** each fix has its own steps, on the linked page
- **Names:** replace anything in `<angle_brackets>`, and `confluence.example.com`, with your own values

## Security

| Problem | Affected | Fix |
|---|---|---|
| CVE-2026-90436: someone can run code through the old remote API | 9.x and older, if XML-RPC and SOAP is on | 9.2.28, or [turn it off now](../release-notes.md#security-fixes) |
| CVE-2026-21589 | See [Atlassian's bulletins](https://confluence.atlassian.com/security) | 9.2.26, 10.2.19 |
| CVE-2026-114938: memory problem in Java | Several Atlassian products | 9.2.30, 10.2.22, 11.1.0 |
| Bulletin of December 9, 2026 | 9.2.0 to 9.2.30, 10.2.0 to 10.2.20, 11.0.0, 11.0.1 | **9.2.31, 10.2.22, 11.1.0** |

## Upgrades

| Problem | Affected | What to do |
|---|---|---|
| A rolling upgrade isn't possible | To 11.1, from any version | [Stop all nodes](../operations/install-upgrade/index.md#upgrade-with-downtime) |
| Confluence acts strangely after you copied the old `context.xml` | 11.1 | Use the new file |
| You can't go to 11 directly | 10.2.12 and older | First to the newest 10.2.x |
| Attachments are still in the old layout | 11.0 and later | Finish the move to `v4` **before** the upgrade |
| Apps in the old format don't start | 11.0 and later | Update the app, or replace it |
| Own scripts on pages stop working | 11.0 and later | New rules for scripts (CSP). Change the app or macro |

## Changed Behavior

| What you see | Since | Reason |
|---|---|---|
| Restore: *local drive* is missing | 11.0 | Off by default. Use the [restore folder](../operations/backup-restore/index.md#restore-one-space) |
| You can't change layouts or custom HTML | 11.0 | Off by default |
| Scripts get the answer 429 | 11.0 | [Rate limits](../security/hardening/index.md#rate-limits) are on |
| A webhook or app link to an internal address fails | 11.0 | The [allowlist](../architecture/integrations/index.md#the-allowlist-comes-first) covers more, and private networks are blocked |
| SQL commands for the table `BANDANA` fail | 11.0 | The table is gone |
| Cloud: `/wiki/rest/api/content/<id>` fails | Cloud | Use `/wiki/api/v2/pages/<id>` |

## Setup

| Problem | Reason | What to do |
|---|---|---|
| Strange errors with PostgreSQL | The database uses the collation `C` | Use a UTF-8 collation, such as `en_US.utf8`. For an existing database, [restore it into a new one](../operations/backup-restore/index.md#restore-everything) on a test system first |
| The installer stops with *FontConfiguration* | No fonts on the server | Install `fontconfig` and a font |
| Search breaks again and again | The local home is on NFS | Move it to a local disk |
| *Unlicensed* app on some nodes | The license was changed on one node | Disable and enable the app |

Sources: [11.0](https://confluence.atlassian.com/doc/confluence-11-0-release-notes-1875247238.html), [11.1](https://confluence.atlassian.com/doc/confluence-11-1-upgrade-notes-1904476292.html), [security](https://confluence.atlassian.com/security/security-bulletin-december-9-2026-1904017739.html), [cluster](https://confluence.atlassian.com/doc/data-center-troubleshooting-203618.html).

## Verify

After a fix, compare the version in **System Information** with the table, and repeat what failed before.

## See also

- [Release Notes](../release-notes.md)
- [Common Issues](common-issues/index.md)
