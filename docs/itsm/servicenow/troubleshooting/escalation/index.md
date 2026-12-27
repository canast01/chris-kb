---
tags:
  - servicenow
  - troubleshooting
search:
  boost: 1.5
description: "ServiceNow escalation: when to call Now Support, what to check and collect first, a template for the case, and what not to do in the meantime."
---
# ServiceNow — Escalation

<div class="kb-summary">
A good case has a time, an effect and the last change. For an outage: open the case, then call.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: down

f: "Problem with\nServiceNow"
o: "Is it on our side?\nNetwork, single sign-on, MID Server"
i: "Our own teams"
q: "Can people work?"
h: "Open a case\nand CALL"
n: "Open a case"
r: "Report regularly\nto users"

f -> o
o -> i: "yes"
o -> q: "no, or not sure"
q -> h: "no"
q -> n: "yes, limited"
h -> r
```

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

Prepare this **today**, not during an outage:

- [ ] At least two people can sign in to [Now Support](https://support.servicenow.com/) and are allowed to open cases
- [ ] The phone number for your region is written down **outside** ServiceNow
- [ ] The names of the instances, and a list of contacts, are there too
- [ ] There's a way to handle tickets if ServiceNow is down: a form, a shared mailbox, a phone list

## Is it on our side?

Five minutes, while someone else opens the case:

| Check | Result points to |
|---|---|
| Sign-in page from a phone, without company network and VPN | Opens there, but not in the office: your network or proxy |
| A test instance | Works, but production doesn't: only this instance |
| Emergency account without single sign-on | Works: single sign-on |
| Only Discovery, imports or interfaces | [MID Server](../diagnostics/index.md#mid-server) |
| Changes in the last 24 hours | Update set, plugin, property, certificate, firewall |

```bash
date -u; curl -sS -o /dev/null -w 'HTTP %{http_code}, %{time_total} s\n' https://<instance>.service-now.com/
```

In Now Support you also see the state of your instances, and planned maintenance.

## How urgent?

The exact levels and response times are **in your contract** and in Now Support. As a guide:

| Situation | What to do |
|---|---|
| Production can't be used, or data is being lost | Highest priority, **and call** |
| An important process doesn't work, no workaround | High priority. Call if it gets worse |
| Limited, but there's a workaround | Normal |
| Question, test instance | Low |

Describe the **effect** honestly: how many people, which work isn't getting done. If everything is urgent, nobody believes it anymore.

## What to collect

- [ ] Instance and build, from `stats.do`
- [ ] Beginning and end with time zone, best in UTC
- [ ] One example: user, record number, address, exact message
- [ ] Steps that show the problem, and whether it also happens on a test instance
- [ ] What was changed before
- [ ] For slowness: a few lines from *System Logs > Transactions*
- [ ] For a MID Server: `agent0.log.0` and `wrapper.log`, for the right period

Support usually has access to the logs of the instance itself. So don't collect everything, but what they can't see: the time, the example and your changes.

## Open the case

1. Sign in to Now Support, and create a case for the **right instance**.
2. Title: effect, not a guess. *Production: incidents can't be saved since 09:00 UTC*
3. Fill in the template.
4. Attach only checked files, see above.
5. For an outage: write down the case number and **call**.

```text
Instance: <instance>, production, build: <from stats.do>
Since: 2027-01-08 09:00 UTC, still happening
Effect: 400 people in the service desk can't save incidents. Workaround: paper form
Example: user <name>, 09:12 UTC, INC0012345, message: "..."
Steps: 1. open incident  2. save  3. message appears. Not on the test instance
Changed: 08:40 UTC update set "ITSM January" committed
Already checked: network, single sign-on, MID Server: OK
Question: how can we go back safely, without losing incidents since 08:40?
Contact: <name>, <phone>, until 18:00 UTC, then <name>, <phone>
```

## While you wait

- One person speaks with support, and writes everything down with the time.
- Update the users regularly, even if there's nothing new: [Communications](../../incident-management/communications/index.md).
- No answer in the agreed time, or it's getting worse? Call, give the case number, and ask for the duty manager. Inform your ServiceNow contact too.
- **One** case per problem. Several make it slower.

## Don't do this

| Don't | Why |
|---|---|
| Restart the MID Server again and again | Interrupts running work, and the log rolls over. Once, after you've saved it |
| Roll back without asking support | A rollback deletes data, also evidence of the cause |
| Set ECC errors to *processed* | Hides the failure |
| Switch off business rules on suspicion | They may protect or calculate something |
| Switch off a certificate check | Opens the door for others, and doesn't solve the cause |
| Start an upgrade, hoping it will help | A second unknown on top of the first |
| Give support your password | They don't need it. Create a separate account with an end date if they ask for access |

## Afterward

- [ ] Users have confirmed that it works
- [ ] Data entered in the meantime has been added
- [ ] Access for support is removed again
- [ ] Cause and permanent solution from support are in the case, and in your [RCA](../../templates/rca-template/index.md)
- [ ] What would have made it faster? Change this page

## Sources

- [Now Support](https://support.servicenow.com/)
- [Roll back and delete recovery](https://www.servicenow.com/docs/r/platform-administration/table-administration-and-data-management/rollback-delete-recovery.html)
- [Resolving MID Server issues](https://www.servicenow.com/docs/r/servicenow-platform/mid-server/r_MIDServerTroubleshooting.html)

## See also

- [ServiceNow — Diagnostics](../diagnostics/index.md)
- [Incident Escalation](../../incident-management/escalation/index.md)
