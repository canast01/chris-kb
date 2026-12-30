---
tags:
  - jira
  - architecture
description: "Connect Jira to Git, build tools, webhooks, directories, sign-in services and other systems, safely and with the right API."
---
# Jira — Integrations

<div class="kb-summary">
How to connect Jira to other systems, and what to check first.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: right
g: "Git and builds"
d: "Directory and\nsign-in service"
j: "Jira"
w: "Webhooks"
o: "Other systems"
g -> j: "commits, build results"
d -> j: "people, groups"
j -> w: "events"
o -> j: "REST API"
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Jira server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** Jira admin. For webhooks and directories: system admin
- **Changes:** each connection can send your data out, or let another system change tickets
- **Names:** replace anything in `<angle_brackets>`, and `jira.example.com`, with your own values

## The Allowlist Comes First

**System > Allowlist** controls which addresses Jira may call. Leave it on.

!!! warning "Jira 12.0 checks more"
    From 12.0, **webhooks, sign-in with OAuth, app links, gadgets and app updates** also follow this list. Before you upgrade, write down which addresses they use, and add them. If you forget one, that connection stops.

## Git

Connect GitHub, GitLab or Bitbucket in **Applications > DVCS accounts**. Then put the ticket number in the commit message:

```text
PROJ-123 Fix the sign-in page
```

*Smart commits* can also change the ticket: `PROJ-123 #comment Fixed` or `PROJ-123 #time 2h`. The e-mail address in Git must be the same as in Jira.

## Build Tools

| Tool | How |
|---|---|
| Jenkins | The [Jira plugin](https://plugins.jenkins.io/jira/). For Cloud: *Atlassian Jira Software Cloud* |
| GitHub, GitLab, Bitbucket | The official app for Jira. It shows branches, builds and releases in the ticket |

You don't need a script that moves tickets after a build. If you want one, use the REST API with a token that can only do that.

## REST API

| | Data Center | Cloud |
|---|---|---|
| Address | `/rest/api/2/…` | `/rest/api/3/…` |
| Sign-in | [Personal access token](../../security/authentication/index.md#personal-access-tokens) as `Bearer` | E-mail address and API token, or OAuth 2.0 |
| People | `name` | `accountId` |
| Search | `/rest/api/2/search` | **`/rest/api/3/search/jql`** |

!!! danger "The old search address is gone in Cloud"
    Atlassian [removed `/rest/api/3/search`](https://confluence.atlassian.com/jirakb/run-jql-search-query-using-jira-cloud-rest-api-1289424308.html). Use `/rest/api/3/search/jql`. It gives the next page with `nextPageToken`, not `startAt`. The old one still works in Data Center.

Examples: [CLI Reference](../../operations/cli-reference/index.md).

## Webhooks

**System > WebHooks > Create a WebHook.** Jira sends a message to your address when something happens.

- Use **HTTPS**, and limit the webhook with JQL, for example `project = PROJ`
- The message contains ticket text and names. Send it only to systems that may have them
- The receiver should answer at once, and do the work later
- **Don't count on every message.** Once a day, let the receiver ask Jira for tickets changed since yesterday
- From Jira 10, variables in the address have no `$`: write `{issue.key}`, not `${issue.key}`

The old page promised 10 repeats and a list of recent deliveries. We didn't find that in the Data Center documentation, so don't plan with it.

## Directory (LDAP)

**User management > User Directories > Add Directory.**

| Setting | Value for Active Directory |
|---|---|
| Port and SSL | 636, with **Use SSL** on |
| Username | A service account that can only **read** |
| Permissions | Read only, with local groups |
| User filter | `(&(objectCategory=Person)(sAMAccountName=*))`. Better: only members of one group |

- Keep one **local admin** in the internal directory. If the directory is down, you can still sign in
- **Order matters:** if a name is in two directories, Jira uses the first one, for the password **and** the groups. Avoid the same name twice
- To sync now: **User Directories > Synchronise**. We found no REST call for this. The one on the old page starts something else

## Sign-In Service (SAML or OpenID Connect)

See [Authentication](../../security/authentication/index.md#single-sign-on).

## Confluence

Use **Applications > Application links**. Choose OAuth, not a shared user. Do it on both sides.

## ServiceNow and Others

| Way | Good for |
|---|---|
| Connector from ServiceNow or the Marketplace | Two-way updates |
| Automation in Jira, with *Send web request* | One simple message |
| Your own small service | Special rules |

For a two-way link, decide **which system wins** if both change. Add a mark to each update, so they don't answer each other for ever.

## Verify

- Change a test ticket, and look for the message in the other system
- Turn the other system off, and check that Jira still works
- Look for errors in `<local home>/log/atlassian-jira.log`

## See also

- [Authentication](../../security/authentication/index.md)
- [Ports](../ports.md)
- [Hardening](../../security/hardening/index.md)
