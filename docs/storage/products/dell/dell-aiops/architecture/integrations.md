---
tags:
  - dell
description: "How data gets into Dell AIOps, and how mail, webhooks and the read-only REST API send it to ServiceNow, Slack, Teams, Splunk and Grafana."
---
# Dell AIOps — Integrations

<div class="kb-summary">
How data gets in, and how it reaches your other tools.

*Applies to: Dell AIOps (formerly CloudIQ)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
c: "Collector: VMware\nand switches"
g: "Secure connect gateway"
d: "Dell AIOps" {shape: cloud}
e: "E-mail"
w: "ServiceNow,\nTeams, Slack"
m: "Splunk,\nGrafana"
c -> g -> d
d -> e
d -> w: "webhook"
d -> m: "REST API"
```
## Data In

- Dell systems send their data through the **secure connect gateway**. You set it up in the tool of each system
- vCenter, Connectrix and PowerSwitch need the **Dell AIOps Collector**, a small virtual machine
- SC Series and PowerVault: on the **Connectivity** page

Steps: [Deploy](../deploy/index.md).

## Data Out

| Way | Good for | What to know |
|---|---|---|
| E-mail | people | each user subscribes alone |
| Webhook | tickets, chat, paging | Dell AIOps sends. Needs the DevOps role |
| REST API | dashboards, reports | your tool asks. **Read-only** |

### Webhooks

You make them on the **Integrations** page. They can send: a changed health issue, a ransomware incident, a wrong setting, or a changed risk score.

Each webhook has a **secret**. Dell AIOps signs each message with it. Your endpoint should check that signature, and refuse messages without it.

### REST API

Get the login data on the **Integrations** page. The token is valid for one hour, and the **login data for one year**. Put the end date in your calendar. Calls that we checked: [CLI reference](../../apex-storage-as-a-service/operations/cli-reference.md).

## Connect a Tool

| Tool | How |
|---|---|
| ServiceNow | a webhook to an endpoint that you build. See below |
| Slack | a webhook. The **Integrations** page links to a short guide |
| Teams, PagerDuty | a webhook, often with a small program between that changes the format |
| Splunk, Grafana | a script that reads the REST API |
| Ansible | read the REST API before maintenance. **A good score doesn't approve a change** |

### ServiceNow

1. In ServiceNow, build an endpoint, such as a *scripted REST API*. It takes the JSON message and makes an incident
2. Give it its own account, with only the rights that it needs. No admin account
3. In Dell AIOps, open **Integrations** and add a webhook: event, name, address, secret, login
4. Choose the systems
5. In the endpoint, match the system name with the name in your CMDB. Then the incident lands on the right system
6. Click **Test Webhook**. This message is **empty**, so your endpoint must accept one

Dell's paper doesn't describe a ready-made ServiceNow connector.

## Audit Log

Only an Admin sees the **Audit Log**. It shows who did what, and when. Dell's paper doesn't say how to export it. Ask Dell before you plan to send it to your log system.

## Check Every Month

- **Test Webhook** for each one, and look at the delivery
- When does the API login end?
- Collectors: connected, and up to date? New versions are in **Manage > System Updates > Collector**

Source: Dell's paper *Dell AIOps: A Detailed Review* (H15691.13, September 2026).

## See also

- [How It Works](how-it-works.md)
- [Design Standards](design-standards.md)
- [Alerts](../alerts/index.md)
