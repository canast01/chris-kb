---
tags:
  - servicenow
  - architecture
description: "ServiceNow integrations: REST, import sets, MID Server and ECC queue, clusters, directory, email and monitoring, with rules for reliable connections."
---
# ServiceNow — Integration Patterns

<div class="kb-summary">
How data gets in and out: which way suits which purpose, and what to look out for so that an integration still works next year.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

s: "Your system"
r: "REST interface"
i: "Import set"
t: "Table"
m: "MID Server"
x: "Internal systems"
o: "Cloud service"

s -> r -> t: "single records"
s -> i -> t: "many records,\nwith mapping"
t -> m -> x: "inside your network"
t -> o: "spoke or REST"
```

## Which way?

| Need | Use |
|---|---|
| Create or change single records | Table API |
| Many records from a list or other system | Import set with a transform map |
| CIs from another source | *Identification and Reconciliation* API, so that no duplicates occur |
| ServiceNow calls a cloud service | Integration Hub *spoke*, or a REST message |
| ServiceNow reaches an internal system | The same, through a MID Server |
| Users from the directory | SSO with SCIM or LDAP import |

**Don't write directly into CMDB tables with the Table API.** It skips the rules that recognize an existing server.

## Rules for each integration

- [ ] Its own account, **only** for this integration, marked as *Web service access only*
- [ ] Only the roles it needs, never `admin`
- [ ] OAuth instead of a password: [Authentication](../../security/authentication/index.md)
- [ ] A key that recognizes a repeated record, for example `correlation_id`
- [ ] Repeat after an error with a growing pause, and stop at some point
- [ ] Someone notices when nothing arrives anymore
- [ ] Owner and purpose are written down
- [ ] Tested on a test instance with its **own** address and credentials

## MID Server

The instance puts work into the **ECC queue**. The MID Server asks for it, does it and puts the result back into the queue.

| Direction in the queue | Meaning |
|---|---|
| *output* | Work from the instance to the MID Server |
| *input* | Result from the MID Server |

If something doesn't work, look there first: **MID Server** → **ECC Queue**, by time and *Agent*. A lot of *output* in *Ready* means that nobody collects the work.

### Size

ServiceNow names 4 CPU cores with at least 2 GHz as the minimum for one MID Server with 25 threads. By default, it uses 1 GB of memory for Java. How much more you need depends on what it does. High CPU load for a short time during Discovery is normal.

- Only one MID Server for each host, and no other applications.
- Linux is enough for Linux, network and REST. **For Windows servers, you need a MID Server on Windows.**

### More than one

**MID Server** → **Clusters**, type *Load Balance* or *Failover*. All members need the same abilities, networks and firewall rules.

LDAP, JDBC imports and exports don't belong in a cluster according to ServiceNow: after a failure, the next one starts from the beginning, and records can appear twice. Use a separate MID Server for them.

## Directory

Two different tasks that are often mixed up:

| Task | Solution |
|---|---|
| **Signing in** | Single sign-on (SAML or OpenID Connect) |
| **Creating, changing and locking users** | SCIM from the identity provider, or LDAP import through a MID Server |

SSO alone doesn't lock anybody in ServiceNow. Somebody who left can't sign in anymore, but keeps their roles and appears in lists.

LDAP isn't available for signing in through a MID Server, only for the import.

## Email

- **Outgoing:** notifications. On test instances, switch sending off or redirect it to one address. Otherwise your users get test mails after a clone.
- **Incoming:** *inbound actions* create or update records. The number in the subject and the hidden reference in the text decide where an answer belongs.

## Monitoring

Don't create an incident directly for each alert. A failure of one switch would create hundreds.

1. Send alerts to *Event Management* or, without it, through the monitoring tool's official connection.
2. Combine what belongs together.
3. Create **one** incident for each cause, with the CI.
4. When the alert ends, add a note. Close automatically only if you really trust it.

Ready-made connections, for example for Dynatrace, Splunk or PagerDuty, are in the ServiceNow Store or at the vendor. Check there which version suits your release.

## Sources

- [Table API](https://www.servicenow.com/docs/r/api-reference/rest-apis/c_TableAPI.html)
- [Import Set API](https://www.servicenow.com/docs/r/api-reference/rest-apis/c_ImportSetAPI.html)
- [Identification and Reconciliation API](https://www.servicenow.com/docs/r/api-reference/rest-apis/c_IdentifyReconcileAPI.html)
- [MID Server clusters](https://www.servicenow.com/docs/r/servicenow-platform/mid-server/t_ConfigureAMIDServerCluster.html)
- [LDAP server](https://www.servicenow.com/docs/r/platform-security/ldap-integration/t_DefineAnLDAPServer.html)

## See also

- [ServiceNow — Ports and Network Requirements](../ports.md)
- [ServiceNow — CLI Reference](../../operations/cli-reference/index.md)
