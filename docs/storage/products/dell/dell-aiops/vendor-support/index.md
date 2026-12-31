---
tags:
  - dell
  - troubleshooting
description: "When and how to open a Dell case for Dell AIOps (formerly CloudIQ) or the gateway, what to collect, and what not to do while you wait."
---
# Dell AIOps — Vendor Support

<div class="kb-summary">
When to open a Dell case, what to collect, and what not to do while you wait.

*Applies to: Dell AIOps (formerly CloudIQ), Secure Connect Gateway 5.x*
</div>

```d2
direction: down
q1: "Does the storage itself have a fault?" {shape: diamond}
arr: "Open a case for the STORAGE system"
mon: "Collect the details below"
case: "Open a case for the gateway or Dell AIOps"
w: "Watch the systems directly until fixed"
q1 -> arr: "Yes"
q1 -> mon: "No, just the monitoring"
mon -> case -> w
arr -> w
```

!!! danger "Is it the storage, or just the monitoring?"
    If a storage system has a real fault, open a case for **that system**, by phone if it's urgent. **Don't wait for Dell AIOps to work again.**

!!! danger "Check for secrets before you share anything"
    Logs and screenshots can contain passwords, keys, customer data and details about your systems. Check **all** of it, get approval, and use only Dell's official upload. If you find a secret, **don't send the file. Contact the security team.**

## Before you begin

- **Access:** a Dell support account linked to the right contract
- **Gather first:** serial numbers, times in UTC, and how many systems are affected
- **Check:** Dell's status page, and the steps in [Diagnostics](../troubleshooting/diagnostics.md)

## How Urgent Is It?

| Situation | How to treat it |
|---|---|
| A storage system has a fault | Follow **that system's** escalation page |
| No system reports, so nobody would be told about a fault | Urgent. Watch every system directly |
| One system doesn't report | Normal. Watch that system directly |
| A screen or report looks wrong | Low |

Dell agrees the severity with you. **Response times depend on your contract**, so check it.

## What to Collect

| Item | Where |
|---|---|
| System name, type and serial number | Dell AIOps or the system itself |
| Last Contact Time | Dell AIOps, **Monitor > Infrastructure** |
| Gateway version, and the system's status and heartbeat | Gateway web page, port 5700 |
| Results of the network checks | [Diagnostics](../troubleshooting/diagnostics.md#3-check-the-network) |
| What changed, and when | Your change records |
| Gateway logs | **Only if Dell asks.** They'll tell you how |

## Where to Go

| Need | Where |
|---|---|
| Open a case | [dell.com/support](https://www.dell.com/support), or by phone if it's urgent |
| See your open cases | **Monitor > Service Requests** in Dell AIOps |
| Get gateway updates | Dell's support site, under Secure Connect Gateway |
| Get security notices | Sign up for Dell Security Advisories on the support site |
| Let Dell see your Dell AIOps pages | **Admin > Settings > Customer Support**. You can allow or block it for each site or system |

## Write a Clear Summary

```text
Problem:       <system> has not sent data since <time, UTC>
Affected:      <one system / all systems behind one gateway>
Gateway:       <version>; status shown: <Connected / Disconnected>
Changed:       <firewall, proxy, certificate, nothing known>
Checked:       <ports 443, 8443 and 9443; test alert result>
Storage state: <checked directly at (time): healthy / fault>
```

Leave out passwords, keys and internal details Dell doesn't need.

## While You Wait

| Don't | Why |
|---|---|
| Delete and rebuild the gateway | You could lose its settings and the evidence |
| Remove the system and add it again | Ask Dell first what history you'd lose |
| Update the gateway in the middle of the problem | It adds a second change, so the cause is harder to find |
| Turn off certificate checks | It hides the cause and opens a security hole |
| Assume no alerts means no faults | Nothing is being reported |

## Verify resolution

- Every affected system has a Last Contact Time after the fix
- A test alert reached Dell and your team
- You checked each system for faults that happened during the gap
- The cause is written in the case and the change record

## See also

- [Diagnostics](../troubleshooting/diagnostics.md)
- [Troubleshooting](../troubleshooting/index.md)
- [Gateway operations](../../secure-connect-gateway/operations/index.md)
