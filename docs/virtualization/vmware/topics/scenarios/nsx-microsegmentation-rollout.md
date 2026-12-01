---
tags:
  - nsx
  - nsx-4
  - scenarios
  - vmware
description: "Microsegmentation applies DFW firewall rules to east-west VM traffic at the hypervisor level — without requiring network re-architecture or physical..."
---
# NSX Microsegmentation Rollout

<div class="kb-summary">
Microsegmentation applies DFW firewall rules to east-west VM traffic at the hypervisor level —
without requiring network re-architecture or physical firewall changes. The rollout follows a
safe order: watch real traffic without changing the rules, and ask every owner what's missing.
Test the rules in a separate test area. Then change one small approved group at a time.
**Watching traffic doesn't prove that a rule is safe.**

*Applies to: vSphere 7.x / 8.x*
</div>

!!! danger "Don't rely on the old monitor mode steps"
    **We couldn't confirm that NSX has a "Monitor" mode for a whole firewall policy.** The old steps relied on it when adding a rule that blocked all other traffic. **If that mode doesn't exist, publishing the rule could block live traffic straight away.** The log check and rollback relied on it too, and **a blank result could look like a pass**. The page also promised to restore access in seconds. That hasn't been confirmed either.

    **If someone used these steps, contact the network and security teams, app owners and Broadcom support straight away.** If people or services have lost access, **treat it as an emergency**. Say what was changed and when. Keep any working admin session open, and use only approved emergency access. Don't make more changes, add an Any-to-Any rule, turn off the firewall, or restart systems. Let the teams use a tested plan. Keep the logs. **If protection was removed or someone may have got in without permission, let the security team lead.** Even if everything seems to work, check the rules and test every app. Include access that should be blocked. This is general safety guidance. It wasn't checked against a Broadcom guide.

```d2
direction: down

watch: "Watch traffic without changing rules\nAsk every owner what's missing" {shape: rectangle}
ready: "Are emergency access and a separate\nway to undo the change tested?" {shape: diamond}
test: "Test allow and block rules\nin a separate test area" {shape: rectangle}
pass: "Did every test and owner check pass?" {shape: diamond}
allow: "Get approval, then add and test\nallow rules for one small group" {shape: rectangle}
works: "Are the allow rules active,\nand is all needed traffic working?" {shape: diamond}
block: "Get separate approval before\nadding a limited block rule" {shape: rectangle}
after: "Test every app, plus traffic\nthat should be blocked" {shape: rectangle}
stop: "Stop and get help\nUse only the tested plan" {shape: rectangle}
good: "Did everything work as expected?" {shape: diamond}
done: "Keep watching\nStart again for the next group" {shape: rectangle}

watch -> ready
ready -> stop: "No or not sure"
ready -> test: "Yes"
test -> pass
pass -> stop: "No or not sure "
pass -> allow: "Yes "
allow -> works
works -> stop: "No or not sure  "
works -> block: "Yes  "
block -> after
after -> good
good -> stop: "No or not sure   "
good -> done: "Yes   "
```

*This is a general safety plan, not a Broadcom procedure.*

## Products Involved

| Product | Role in This Scenario |
|---|---|
| Aria Operations for Networks | IPFIX flow collection and analysis; rule recommendations from observed traffic |
| NSX | DFW policy and group management; enforces rules at the hypervisor on each ESXi host |
| vCenter Server | VM inventory and tag source; NSX groups use vCenter tags for dynamic membership |
| Aria Operations | Post-enforcement application health monitoring; alert on blocked traffic anomalies |

---

## 1. Enable IPFIX Flow Collection

Configure IPFIX to export VDS flow records to Aria Networks before any rules are written.

NSX Manager → **Networking** → **IPFIX** → **Flows** → **Add Collector** → enter the Aria Networks proxy node IP and port (default: UDP 2055). Then: **Switch IPFIX** → select the VDS → **Enable**.

Look for: flows appearing in Aria Networks → **Network Map** → VM group → **Flows** tab within 15 minutes. Allow at least 24 hours before analysis to separate regular traffic from noise.

---

## 2. Observe Traffic Flows (Phase 1: 2-4 Weeks)

Record the traffic you see, but **don't allow it just because you saw it**. It may be unsafe. Check each connection with its owner and the security team, and ask them about connections you didn't see.

Aria Networks → **Network Map** → select the application or VM group being segmented → **Flows**.

Document every observed flow pattern:

| Source group | Destination group | Protocol | Port | Flow type |
|---|---|---|---|---|
| WebTier VMs | AppTier VMs | TCP | 8080 | East-West |
| AppTier VMs | DBTier VMs | TCP | 3306 | East-West |
| Monitoring server | All VMs | TCP | 5672 | North-South |
| All VMs | AD servers | TCP/UDP | 389, 53 | North-South |

**Even several weeks of data can miss rare traffic**, such as quarterly jobs, failover and recovery. Ask every owner, and include management, DNS, sign-ins, backups, storage and monitoring.

---

## 3. Create NSX Security Groups

**Group changes can change live access.** First, find every rule that uses each group. Check its members with the owners, and get approval. If VMs join automatically, plan how to spot mistakes.

NSX → **Security** → **Inventory** → **Groups** → **Add Group**.

Preferred membership criteria (in order of preference):

| Criteria type | Example | When to use |
|---|---|---|
| VM tag | Tag: `Environment:Production`, Tag: `Tier:Web` | Best — works across clusters and folders |
| VM folder | `/Production/WebServers` | Use if tags are not in use |
| IP address range | `10.10.1.0/24` | Last resort — IPs change; tags do not |
| Static VM list | Individual VM objects | Avoid — new VMs are never included automatically |

Example groups for a three-tier application:

```text
Group: WebTier       — Membership: VM Tag = "Tier:Web"
Group: AppTier       — Membership: VM Tag = "Tier:App"
Group: DBTier        — Membership: VM Tag = "Tier:DB"
Group: Monitoring    — Membership: VM Tag = "Role:Monitoring"
```

Check each group by name. **Every expected VM must be there, with no unexpected ones.** Missing VMs could be blocked, and unexpected ones could get access they shouldn't have.

---

## 4. Tag VMs in vCenter

**Adding a tag can put a VM in a live firewall group straight away.**

1. Check each VM's exact name, ID, owner, tags and groups with a second person. Find every rule that uses them.
2. Save the current settings. Plan how to undo each change, and get approval.
3. Test one VM that isn't in use. Check its exact groups and rules.
4. **Stop if a VM is missing, unexpected or in more than one group.** Test access that should work **and** access that should be blocked after each change.

---

## 5. Test the Rules Safely

**Don't put draft rules on a live system, even if they look like they'll only watch traffic.**

1. Check which options your exact NSX version supports. **Don't assume that a saved, disabled or new rule can't affect traffic.**
2. In a separate test area, test the exact groups, services, scope and rule order. Check every other rule that could apply first, and the built-in default rule.
3. Test every needed connection **and** ones that should be blocked. Include admin access, DNS, sign-ins, backups, storage, monitoring, failover and recovery.
4. Test emergency access and the plan for undoing the change from a **separate** session.
5. Get the owners and the security team to approve every result. **Don't use wide rules such as "Any" to every sign-in server.** Use only the exact systems and services that need access.

---

## 6. Check What the Tests Missed

**A blank log or a zero count doesn't prove that nothing is missing.** Logging may be off, the search may be wrong, or the connection may not have happened yet.

1. Check that the right rules and hosts are logging. Use a **known test connection** to make sure the log records it.
2. Match each test to the right rule and time on every host that can run the VMs.
3. Ask every owner about jobs that run rarely, backups, failover and recovery.
4. **If a result is old, blank, incomplete or unexpected, the test failed.** Find out why before any live change.
5. Don't add an allow rule just to clear a log entry. Check whether the security team wants that traffic blocked.

---

## 7. Review Aria Networks Suggestions

**Don't export suggested rules straight to a live system.** They're based on traffic that was seen, so they can allow unsafe access or miss rare connections.

1. Check the exact source, destination, service, scope and order of each suggestion with its owner and the security team.
2. Test approved rules in a separate test area. Include access that should be blocked.
3. Check whether an export publishes rules or changes existing ones. **If you aren't sure, don't export them.**
4. Get approval for each live change.

---

## 8. Make One Small Change at a Time

**Keep allow rules and block rules in separate changes.**

1. Get approval for one small group. Have the app, network and security teams ready, with Broadcom support contacts.
2. Save the exact rules and order. Make sure the team can reach the tested recovery plan if the network fails.
3. Follow Broadcom's guide for your exact version. Add the allow rules, then confirm that they're active and tested. **Don't add a block rule yet.**
4. Get separate approval for a limited block rule with an exact scope. **Never use an Any-to-Any rule to test or undo a change.**
5. Test every app, admin access and needed service, plus access that should be blocked. If anything is blank, unexpected or wrong, **stop and follow only the tested plan**.
6. **Don't promise how quickly access will return.** Keep watching, and don't start the next group until every owner agrees.

---

## Post-Task Validation

| Check | What must be true |
|---|---|
| Rules | The exact approved rules, order, groups, services and scope are active on every host |
| Groups | Every expected VM is included, and no unexpected VMs are |
| Apps | Each owner has tested the app, including scheduled jobs, backups and failover |
| Admin access | Normal and emergency access work from a separate session |
| Security | Access that should be blocked is blocked by the **right rule** |
| Logs | A recent, known test appears on each host that should log it |

**A total, a hit count, a health score or a blank log isn't enough.** If any check is missing or unclear, get help before making another change.

---

## Common Mistakes

- **Trusting a setting you haven't checked.** Make sure it exists in your version, and test what it does in a separate test area.
- **Allowing everything you see.** Traffic may be unsafe, and rare connections may be missing.
- **Letting VMs join groups automatically without checking.** One wrong tag can open or block access. A missing one can leave a VM without the right protection.
- **Adding allow and block rules together.** If the allow rules fail, a block rule could still cause an outage.
- **Treating a blank log as a pass.** Use a known test to check that logging works.
- **Relying on an untested rollback.** Test recovery and emergency access before every change.

---

## Key Terms

| Term | Definition |
|---|---|
| DFW | Distributed Firewall — the NSX stateful firewall implemented in the ESXi hypervisor kernel on every host; enforces rules on VM traffic at the vNIC level before it enters or leaves the virtual switch |
| Microsegmentation | A security model that applies granular east-west firewall rules between workloads at the hypervisor level, without requiring physical firewall changes or network re-architecture |
| IPFIX | IP Flow Information Export — the protocol NSX uses to send VDS flow records to Aria Networks; each record describes a traffic flow between two endpoints with protocol, port, and byte count |
| NSX security group | A logical container for VMs used as DFW rule source or destination; membership can be dynamic (by tag, folder, or IP range) so new VMs inherit rules automatically |
| Dynamic membership | Adds or removes VMs from a group when they match, or stop matching, its settings. This can change live access straight away |
| Policy priority | The order in which DFW policies are evaluated top-to-bottom; a rule in a higher-priority policy overrides matching rules in lower-priority policies |
| East-west traffic | VM-to-VM traffic flowing within the same data centre, typically between application tiers; DFW intercepts this traffic at the hypervisor before it reaches any physical switch |
| Aria Networks | VMware Aria Operations for Networks — the network observability product that collects IPFIX flows, maps application dependencies, and generates DFW rule recommendations based on observed traffic |
| Application discovery | The Aria Networks process of building a traffic-flow map for an application by analysing IPFIX data; used to identify all east-west connections before writing microsegmentation rules |
| Rule recommendation | A suggestion based on traffic that was seen. It can miss rare traffic or include unsafe access, so it must be reviewed and tested |
| dfwpktlogs | A firewall log on ESXi hosts. Only use it after a known test shows that the right rule is being logged |

## Related Scenarios

- NSX Edge Failure / BGP Down
- NSX Connectivity Broken
- Add ESXi Host to Cluster
- VM Performance Degraded

---

## See also

- [NSX Data Plane — Internals](../../../internals/nsx-data-plane/)
- [Scenarios — NSX DFW Blocking](../nsx-dfw-blocking-application-traffic/)
- [NSX — Deploy](../../../products/nsx/deploy/)
