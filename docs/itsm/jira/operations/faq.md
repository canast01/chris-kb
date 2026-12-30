---
tags:
  - jira
  - faq
description: "Short answers about Jira: Data Center end of life, versions, upgrades, clusters, search, backups, tokens and mails."
---
# Jira — FAQ

<div class="kb-summary">
Short answers to common questions about Jira.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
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
A: The newest 11.3 (Long Term Support). See [Release Notes](../release-notes.md).

**Q: How long will Data Center exist?**
A: Until March 28, 2029. Then it's read-only. New customers can't buy it any more.

**Q: Can I upgrade without downtime?**
A: Yes, on a cluster, inside one main version, such as 11.3.9 to 11.3.15. For a new main version, all nodes must stop. See [Install and Upgrade](install-upgrade/index.md).

**Q: Can I go back after an upgrade?**
A: Only by restoring the backup. During an upgrade without downtime, you can cancel until you select *Finalize*.

## Running Jira

**Q: Does a cluster replace a backup?**
A: No. All nodes use the same database and the same files.

**Q: A ticket exists, but search doesn't find it. Is it lost?**
A: Probably not. The index is behind. See [Common Issues](../troubleshooting/common-issues/index.md#search-shows-too-little).

**Q: May I delete the index folder?**
A: Not while Jira runs, and not as a first try. Use **Full re-index**.

**Q: May I change data directly in the database?**
A: No. Jira keeps data in memory and in the index too, so you can break it. Use the web pages or the API.

**Q: How much memory does Jira need?**
A: For small sites, 8 GB in the server is enough. More isn't always better. Measure first.

## People and Access

**Q: How do scripts sign in?**
A: With a [personal access token](../security/authentication/index.md#personal-access-tokens) in Data Center, and an API token in Cloud. Not with a password.

**Q: Someone left. Should I delete the account?**
A: Turn it off. See [Procedures](procedures/index.md#add-or-remove-a-person).

**Q: Nobody can sign in, and I'm the admin.**
A: See [Common Issues](../troubleshooting/common-issues/index.md#people-cant-sign-in).

## Cloud

**Q: What's different for scripts?**
A: The address (`/rest/api/3`), the search (`/search/jql`) and people (`accountId`). See [CLI Reference](cli-reference/index.md#cloud).

**Q: Who makes the backup in Cloud?**
A: Atlassian protects its service. If someone on your side deletes something, that's your problem. Plan your own backup for that.

## See also

- [Learning Path](../learning-path/index.md)
- [Common Issues](../troubleshooting/common-issues/index.md)
