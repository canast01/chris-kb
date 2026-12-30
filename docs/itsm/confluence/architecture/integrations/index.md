---
tags:
  - confluence
  - architecture
description: "Connect Confluence to Jira, webhooks, directories, sign-in services and scripts, with the right API for Data Center and for Cloud."
---
# Confluence — Integrations

<div class="kb-summary">
How to connect Confluence to other systems, and what to check first.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: right
j: "Jira"
d: "Directory and\nsign-in service"
c: "Confluence"
w: "Webhooks"
o: "Scripts"
j <-> c: "application link"
d -> c: "people, groups"
c -> w: "events"
o -> c: "REST API"
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** Confluence administrator. For directories and webhooks: system administrator
- **Changes:** each connection can send your data out, or let another system change pages
- **Names:** replace anything in `<angle_brackets>`, and `confluence.example.com`, with your own values

## The Allowlist Comes First

**General Configuration > Allowlist** controls which addresses Confluence may call. It's on by default. Leave it on. See [Atlassian's guide](https://confluence.atlassian.com/doc/configuring-the-allowlist-381255821.html).

!!! warning "Confluence 11.0 checks more"
    From 11.0, **webhooks, OAuth, gadgets and app updates** also follow this list. Confluence also refuses private networks and cloud metadata addresses by default. Before you upgrade, write down which internal addresses it calls, and test them.

## Jira

**General Configuration > Application links.** Choose OAuth, and do it on both sides. Then a page can show live tickets with the **Jira** macro.

- People see only the tickets that they may see in Jira
- Never use *Trusted Applications* from old guides. A link should not act for everybody

## REST API

| | Data Center | Cloud |
|---|---|---|
| Pages and spaces | `/rest/api/content`, `/rest/api/space` | **`/wiki/api/v2/pages`, `/wiki/api/v2/spaces`** |
| Search | `/rest/api/content/search?cql=…` | `/wiki/rest/api/content/search?cql=…` |
| Sign-in | [Personal access token](../../security/authentication/index.md#personal-access-tokens) as `Bearer` | E-mail address and API token, or OAuth 2.0 |

!!! danger "Old page addresses are gone in Cloud"
    Atlassian's list for Cloud no longer has `/wiki/rest/api/content` for reading, creating, changing or deleting pages. Use `/wiki/api/v2/pages`. And `/api/v2` doesn't exist in Data Center.

More dates for Cloud:

| Address | End |
|---|---|
| Audit log, `GET /wiki/rest/api/audit` | From May 31, 2027. The new way is the *Workspace Events API* |
| Page restrictions in v1 | June 15, 2027. Use v2 |

Examples: [CLI Reference](../../operations/cli-reference/index.md). Sources: [Data Center API](https://developer.atlassian.com/server/confluence/rest/), [Cloud changes](https://developer.atlassian.com/cloud/confluence/changelog/).

## Webhooks

**General Configuration > Webhooks > Create webhook.** Confluence sends a message to your address when something happens, such as `page_created` or `page_trashed`.

1. Enter a name, an **HTTPS** address and a long random **secret**
2. Choose only the events that you need
3. Select **Test connection**, then save

- The message has mostly ID numbers, not names or text. Your system asks the API for the rest
- **Check the signature.** Confluence signs the message with your secret, and puts the result in `X-Hub-Signature`
- **Don't count on every message.** After five failures, Confluence skips the webhook for a while. Once a day, let your system ask for pages changed since yesterday

Source: [webhooks](https://confluence.atlassian.com/doc/managing-webhooks-1021225606.html).

## Directory (LDAP)

**General Configuration > User Directories > Add Directory.**

| Setting | Value for Active Directory |
|---|---|
| Port and SSL | 636, with **Use SSL** on |
| Username | A service account that can only **read** |
| Permissions | Read only, with local groups |
| User filter | Only members of one group, not the whole company |

- Keep one **local administrator** in the internal directory. If the LDAP server is down, you can still sign in
- You can't change the directory that you're signed in through. Use that local administrator
- To sync now: **User Directories > Synchronise**. We found no REST call for this in Atlassian's list. The one on the old page isn't there

## Sign-In Service (SAML or OpenID Connect)

See [Authentication](../../security/authentication/index.md#single-sign-on).

## Mail

**General Configuration > Mail Servers.** Use TLS, and a sender address that people can recognize. Send a test message before you save.

## Monitoring

- `https://confluence.example.com/status` answers `{"state":"RUNNING"}` without sign-in. Use it for the load balancer
- Turn off the load balancer's check while you **set up** a new server. It can disturb the setup wizard
- [check-confluence.sh](../../operations/scripts/index.md#check-confluence) checks more, and gives an exit code

## Verify

- Change a test page, and look for the message in the other system
- Turn the other system off, and check that Confluence still works
- Look for errors in `<local_home>/logs/atlassian-confluence.log`

## See also

- [Authentication](../../security/authentication/index.md)
- [Ports](../ports.md)
- [Hardening](../../security/hardening/index.md)
