---
tags:
  - confluence
  - faq
description: "Short answers about Confluence: Data Center end of life, versions, upgrades, clusters, search, backups, restricted pages and tokens."
---
# Confluence — FAQ

<div class="kb-summary">
Short answers to common questions about Confluence.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: right
q: "Question"
a: "Short answer"
p: "Full page"
q -> a
a -> p
```

## Versions

**Q: Which version should I run?**
A: The newest 10.2 (Long Term Support). See [Release Notes](../release-notes.md).

**Q: How long will Data Center exist?**
A: Until March 28, 2029. Then it's read-only. New customers can't buy it any more.

**Q: Can I upgrade without downtime?**
A: Often yes, on a cluster, for bug fixes and the next feature version. Not for a new main version, and **not to 11.1**. See [Install and Upgrade](install-upgrade/index.md#with-or-without-downtime).

**Q: Can I go back after an upgrade?**
A: Only by restoring the backup.

## Running Confluence

**Q: Does a cluster replace a backup?**
A: No. All nodes use the same database and the same files.

**Q: Is the daily XML backup enough?**
A: No. Atlassian recommends a database backup together with the home folders. See [Backup and Restore](backup-restore/index.md).

**Q: Can I restore a single space?**
A: Yes. Restore the backup on a second server, export the space there, and import it. See [the steps](backup-restore/index.md#restore-one-space).

**Q: A page exists, but search doesn't find it. Is it lost?**
A: No. The index is behind. See [Common Issues](../troubleshooting/common-issues/index.md#search-doesnt-find-a-page).

**Q: May I change data directly in the database?**
A: No. Use the web pages or the API.

**Q: Where are the attachments?**
A: In `attachments/` in the shared home of a cluster, or in the home folder without a cluster. In AWS, they can be in S3.

**Q: How many people can edit one page together?**
A: Up to 12.

## People and Access

**Q: Who can read a restricted page?**
A: The people in the restriction, and **everyone in the group `confluence-administrators`**. Keep that group small.

**Q: I gave someone access to a page, but they can't open it. Why?**
A: They also need the right to see the space, and all pages above this page. **Inspect permissions** shows the reason.

**Q: How do scripts sign in?**
A: With a [personal access token](../security/authentication/index.md#personal-access-tokens) in Data Center, and an API token in Cloud. Not with a password.

**Q: Someone left. Should I delete the account?**
A: No, disable it. Then their pages keep the right name.

**Q: We reached the license limit. What now?**
A: Take the right to use Confluence away from people who don't need it. Disabled people don't count. From March 30, 2028, you can't buy more.

## See also

- [Procedures](procedures/index.md)
- [Common Issues](../troubleshooting/common-issues/index.md)
