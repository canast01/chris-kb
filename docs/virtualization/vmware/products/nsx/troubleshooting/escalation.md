---
tags:
  - troubleshooting
  - nsx
  - vmware
  - networking
search:
  boost: 1.5
description: "How to get help from Broadcom for NSX: what not to touch, which logs to collect, how to open the case, and what to do when it is slow."
---
# NSX — Escalation

<div class="kb-summary">
What to leave alone, what to collect, and how to open an NSX case that gets answered fast.

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
s: "1. Stop changing things"
c: "2. Collect logs,\nbefore any restart"
o: "3. Open the case"
p: "Production down?\nAlso call"
r: "Too slow?\nRaise Concern"
s -> c -> o -> p -> r
```

## Before you begin

- **A login** at support.broadcom.com that is linked to your **Site ID**. A new login can take up to 48 hours, so make it before you need it ([KB 142884](https://knowledge.broadcom.com/external/article/142884))
- **Rights:** the local `admin` of NSX, and *Administrator* in vCenter
- **VxRail?** Call Dell first, not Broadcom

!!! danger "Logs can contain secrets"
    Bundles can hold passwords, keys and customer data. Ask your security team what you may send. Use only the upload of the case, never email or chat. Was a password sent by mistake? Tell the security team at once, and change it.

## 1. Don't Make It Worse

**If only the managers are down, the network goes on.** Machines keep their connections and firewall rules. You just can't change anything.

| Don't | Do |
|---|---|
| Restart several managers at once | One after the other, and only if support says so |
| Restart both Edge nodes | That cuts the connection to the outside |
| Change many firewall rules to try things | [Undo the last change](../operations/procedures.md#undo-a-firewall-change), if it caused the problem |
| Start a failed upgrade again | Save the error first, then ask |
| Delete a host or Edge node from NSX | It loses its network. Ask first |

## 2. Collect

1. **Traffic is blocked?** Run [Traceflow](../operations/procedures.md#test-with-traceflow), and save the picture. It shows where the packet stops.
2. On a manager, as `admin`:

    ```text
    get version
    get cluster status
    get transport-nodes status
    ```

3. For a problem with the outside, on each Edge node. First find the number of the Tier-0 service router:

    ```text
    get logical-routers
    vrf <number>
    get bgp neighbor summary
    ```

4. [Collect the support bundle](../operations/procedures.md#collect-logs-for-support): all managers, plus the Edge nodes and hosts with the problem.
5. Take a picture of **System → Alarms**.

**Write down the story.** This saves the most time:

```text
Product and build:
Problem, in one sentence:
Started at (with time zone):
Last time it worked:
What changed in the 24 hours before:
What we tried, and what happened:
How many machines and people are affected:
```

## 3. Open the Case

1. Sign in at [support.broadcom.com](https://support.broadcom.com/), and open **My Cases**.
2. Describe the problem, with the product name. Then choose **Create Case**. Is production down? Choose **Log a Production Down Issue**.
3. Product: **VMware NSX**. Enter the exact build.
4. Title: what is broken, and for how many. Example: *NSX 4.2: both Edge nodes lost BGP, no traffic to the outside*
5. Choose the severity from the table, and paste your story.
6. Upload the bundles in the case ([KB 140731](https://knowledge.broadcom.com/external/article/140731)). For very large files, use [supportftp.broadcom.com](https://knowledge.broadcom.com/external/article/385549).

| Severity | Meaning | Example | First answer |
|---|---|---|---|
| **1** | Production is down, or data is at risk, and there is no way around it | All machines lost the connection to the outside | 30 minutes |
| **2** | An important function is badly broken | An upgrade is stuck, but the traffic works | 2 business hours |
| **3** | A small effect | One segment has a problem | 4 business hours |
| **4** | A question | How do we plan the firewall? | 8 business hours |

**Severity 1:** also **call**. The numbers are on the [contact page](https://knowledge.broadcom.com/external/article/206567). Say that production is down, and ask for **continuous efforts**. Without that request, or if nobody on your side is available, work stops at the end of the business day ([Broadcom handbook](https://docs.broadcom.com/doc/broadcom-maintenance-policy-handbook)).

Source for the times: [KB 140745](https://knowledge.broadcom.com/external/article/140745). They are for the first answer, not for the repair.

## 4. It Goes Too Slowly

1. Write in the case what the delay costs: how many machines, people or orders.
2. Did it get worse? Raise the **severity** in the case, or call.
3. Use the button **Raise Concern**. A manager contacts you in about 24 hours. The button appears after 12 hours for severity 1, 24 hours for severity 2, and 48 hours for the others ([KB 142527](https://knowledge.broadcom.com/external/article/142527)).

One case for one problem. A second case only splits the information.

## Verify resolution

- [ ] The manager cluster is *Stable*, and all nodes show *Success*
- [ ] BGP is `Established` on both Edge nodes
- [ ] The same Traceflow now arrives
- [ ] You have looked at every open alarm
- [ ] The cause is written down, and who prevents it next time

## See also

- [NSX — Diagnostics](diagnostics.md)
- [NSX — Common Issues](common-issues.md)
- [NSX — Commands](../operations/cli-reference.md)
