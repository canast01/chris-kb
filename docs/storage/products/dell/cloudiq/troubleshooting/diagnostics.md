---
tags:
  - dell
  - troubleshooting
search:
  boost: 1.5
description: "Find out why a system is missing or out of date in CloudIQ (Dell AIOps), step by step, from the storage system to the gateway to Dell."
---
# CloudIQ — Diagnostics

<div class="kb-summary">
Find out why a system is missing or out of date in CloudIQ, one step at a time.

*Applies to: CloudIQ (Dell AIOps), Secure Connect Gateway 5.x*
</div>

!!! danger "Don't use the gateway commands from old versions of this page"
    We couldn't find those commands, log folders or API addresses in Dell's guides, so they were removed. **Use the gateway's web page instead**, and ask Dell Support before you change anything from a command line.

!!! warning "Check the storage system directly first"
    While data isn't arriving, **Dell and CloudIQ may not see a real fault**. Sign in to the system itself and read its alerts.

```d2
direction: down
sys: "Check the storage system itself"
q1: "Are all systems out of date?" {shape: diamond}
gw: "Gateway: is it up, and can it reach Dell?"
q2: "Does the gateway show it Connected?" {shape: diamond}
net: "Check port 9443, DNS and address"
on: "Is cloud monitoring on? Contract valid?"
case: "Open a Dell case"
sys -> q1
q1 -> gw: "Yes"
q1 -> q2: "No"
q2 -> net: "No"
q2 -> on: "Yes"
gw -> case: "still failing"
net -> case: "still failing"
on -> case: "still failing"
```

## Before you begin

- **Access:** an account on CloudIQ, on the gateway's web page (`https://<gateway>:5700`) and on the storage system
- **Gather first:** the systems affected, their serial numbers, and each one's Last Contact Time
- **Changes:** ask what changed: firewall, proxy, DNS, address, certificate, password or contract

## 1. How Many Systems?

In CloudIQ, go to **Monitor > Infrastructure** and compare the list with your own.

| What you see | Look at |
|---|---|
| All systems behind one gateway are out of date | The gateway, or its way out to Dell |
| One system is out of date | That system, or its network path to the gateway |
| A system isn't there at all | Its contract, the cloud monitoring option, and your account's access |
| The web page doesn't open | Your network, then Dell's status page |

## 2. Check the Gateway

1. Check that the virtual machine is on and has free disk space
2. Open the web page on port 5700, and go to **Devices**
3. Select a system. Look for **Connected** and a recent heartbeat
4. Read any warning in the inventory validation status

## 3. Check the Network

From the gateway's network. If you use a proxy, these don't test it.

```bash
nslookup esrs3-core.emc.com
nc -vz esrs3-core.emc.com 443
nc -vz esrs3-core.emc.com 8443
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

From the storage network:

```bash
nc -vz <gateway> 9443
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

If they work but data still doesn't arrive, ask whether a proxy or firewall is **decrypting** the traffic. The gateway doesn't allow that.

## 4. Check the System's Own Settings

- Is support connectivity on, with the right gateway address?
- Is the **cloud monitoring** option on? It can be separate
- Is the support contract valid?
- Does a **test alert** from the system arrive?

## 5. Collect Data for Dell

!!! danger "Check for secrets before you share anything"
    Logs and screenshots can contain passwords, keys, customer data and details about your systems. Check **all** of it, get approval, and use only Dell's official upload. If you find a secret, **don't send the file. Contact the security team.**

- Screenshots of the gateway's Devices page and the system's support settings
- The times in UTC, and the results of the network checks
- Gateway logs, **if Dell Support asks**. They'll tell you how to collect them for your version

## Verify resolution

- The Last Contact Time is **after** the fix, and keeps moving
- A test alert reached Dell and your team
- Every system on your list is there

## See also

- [Common Issues](common-issues.md)
- [Escalation](escalation.md)
- [Ports](../architecture/ports.md)
- [Health Checks](../operations/health-checks.md)
