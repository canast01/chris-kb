---
tags:
  - nsx
  - active-directory
  - microsegmentation
  - distributed-firewall
  - identity-firewall
  - security
  - runbook
description: "Plan NSX firewall rules for apps and for signed-in Active Directory users, without locking yourself out of vCenter or NSX."
---
# NSX Firewall Rules with Active Directory

<div class="kb-summary">
Limit traffic between VMs with NSX, and use Active Directory groups in the rules. How to plan it, test it and undo it safely.

*Applies to: VMware NSX 4.2 (firewall now called vDefend). Check the guide for your version*
</div>

!!! danger "Firewall commands, rollbacks and tests removed"
    **Don't use saved copies of this runbook.** One block added a few allow rules, then a rule to **drop all other traffic the firewall handled, from anywhere to anywhere**. It could have affected admin access, DNS, sign-ins, backups and storage. The allow rules also used a service the page hadn't created yet. **If NSX rejected those rules but accepted the drop rule, traffic could have been blocked.** We worked this out from the commands and didn't test it.

    **The rollbacks weren't safe either.** One looked for a rule ID that the setup never set. Another allowed **all** traffic. The third said it turned off the firewall for one network, but its command set `urpf_mode` to `NONE` instead. **That setting may control a check for fake source addresses.** Other commands put passwords in commands and skipped certificate checks. The image showed allow rules that the commands didn't create.

    **If someone used these steps, contact the network and security teams, app owners and Broadcom support straight away.** If people or services have lost access, **treat it as an emergency**. Say what was run and when. Keep any working admin session open, and use only approved emergency access. Don't run another command, use an old rollback, add an Any-to-Any rule, turn off the firewall, or restart systems. Let the teams use a tested plan. **If protection may have been removed or someone may have got in without permission, let the security team lead.** Don't share or suddenly replace any exposed passwords. Keep the logs. This is general safety guidance, not a Broadcom procedure.

```d2
direction: down

map: "Map all traffic with every owner\nInclude management, backup and storage" {shape: rectangle}
safe: "Is there tested emergency access\nand a separate way to undo the change?" {shape: diamond}
test: "Test allowed and blocked traffic\nin a separate test area" {shape: rectangle}
ok: "Did every test and owner check pass?" {shape: diamond}
small: "Get approval, then change one\nsmall group of systems" {shape: rectangle}
watch: "Is all needed traffic working,\nand everything else still blocked?" {shape: diamond}
stop: "Stop and get the network and security teams\nDon't add a wider rule" {shape: rectangle}
more: "Are there more systems to change?" {shape: diamond}
done: "Record the rules\nKeep watching all systems" {shape: rectangle}

map -> safe
safe -> stop: "No or not sure"
safe -> test: "Yes"
test -> ok
ok -> stop: "No or not sure "
ok -> small: "Yes "
small -> watch
watch -> stop: "No or not sure  "
watch -> more: "Yes  "
more -> map: "Yes, start the checks again"
more -> done: "No"
```

*This is a general safety plan, not a Broadcom procedure.*

!!! note "What was checked"
    The NSX facts with links come from published excerpts of Broadcom's guides, read in December 2026. Broadcom now calls this firewall **vDefend**. **Nothing was run on a real system.** For apps only, without user rules, use the step-by-step [NSX Microsegmentation Rollout](../../virtualization/vmware/topics/scenarios/nsx-microsegmentation-rollout.md).

## Before you begin

| What | You need |
|---|---|
| NSX | A supported version, and a licence that includes these firewall features. Ask Broadcom if you aren't sure |
| vCenter and hosts | vCenter is connected to NSX, and the hosts are prepared |
| Active Directory | Reachable from **every** NSX Manager node. Windows 2008 [isn't supported](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/common-security.html) |
| Directory connection | LDAPS, TCP 636, straight to a domain controller. **Not through a load balancer**: Broadcom [doesn't support that](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/common-security.html) |
| Tags | **NSX** tags. NSX groups [can't see vCenter tags](https://knowledge.broadcom.com/external/article/446869) |
| User rules only | A [supported Windows version](https://techdocs.broadcom.com/us/en/vmware-security-load-balancing/vdefend/vdefend-atp/4-2/identity-firewall-supported-configurations.html), and VMware Tools with the NSX drivers |

**Accounts:** a separate directory account that can only read, your own named NSX admin account, and tested emergency access.

### Don't Lock Yourself Out

- **vCenter:** NSX leaves its own Manager and Edge VMs out of the firewall, but Broadcom's list of these doesn't name vCenter. Its [NSX guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/nsx/nsx/vmware-nsx-4-0-ditamap.pdf) says to add vCenter to the exclusion list yourself
- **First NSX Manager:** you must [add the first node by hand](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/manage-a-firewall-exclusion-list.html)
- **Where:** **Security → Distributed Firewall → Settings**. Check both tabs: **System Excluded VMs** and **User Excluded Groups**
- **The cost:** a VM on this list has **no** protection from this firewall. Keep the list short, and protect those VMs another way

## Phase 1: Connect NSX Manager to Active Directory

**Keep directory changes separate from firewall changes.** Use Broadcom's and Microsoft's guides for your versions.

1. Get the directory and security teams to approve an account with the least access it needs. **Don't put its password in a command, file or ticket.**
2. Use an encrypted connection and check the server's certificate. **Don't use plain LDAP or skip the check.**
3. Keep another tested admin sign-in open. Check the directory servers, domains, groups, DNS and time settings.
4. In NSX, this is under [**System → Identity Firewall AD**](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/administration-guide/operations-and-management/configuring-active-directory-and-event-log-scraping.html). Choose LDAPS. NSX suggests a certificate thumbprint: **compare it with the real certificate** before you accept it.
5. Run the first full sync at a quiet time. Later changes in the directory [show up only after the next sync](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/administration-guide/operations-and-management/configuring-active-directory-and-event-log-scraping.html). **So a person you remove from a group may keep access until then.**
6. Test known users **and** users who shouldn't have access. **A connection test doesn't prove that group membership is right.**

## Phase 2: Create NSX Security Groups

**Tags and groups can decide which firewall rules apply, so changing them can change live access.** Don't tag VMs by matching part of a name.

Add the tags in NSX, under **Inventory → Virtual Machines**. Tags made in vCenter don't work here.

1. Check each VM's exact name, ID, owner and existing tags and groups with a second person. Find every rule that uses them.
2. Save the current settings, and plan how to undo each change.
3. Get approval and test one VM that isn't in use. Check its exact group membership and every rule that affects it.
4. **Stop if a VM is missing, unexpected or in more than one group.** Check access again after each change.

## Phase 3: Distributed Firewall Rules

**Never put new allow rules and a rule that blocks everything else in the same change.**

1. List all traffic with each system owner. Include vCenter, NSX, hosts, DNS, time, sign-ins, backup, storage, replication, monitoring, load balancers, recovery and admin access. **Traffic logs may not show connections that are only needed sometimes.**
2. Check every service, group, category, priority and scope. Find every other rule that could apply first. NSX reads the categories [from left to right](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/distributed-firewall.html): **Ethernet, Emergency, Infrastructure, Environment, Application**. Inside each one, it reads from top to bottom.
3. Protect management and emergency access in an approved way, and test it from a **separate** session.
4. Test the rules, rule order and recovery plan in a separate test area. Check connections that should work **and** ones that should be blocked.
5. Get approval for one small group. Confirm that the exact allow rules are active and tested **before anyone considers a limited block rule**. Don't use an Any-to-Any rule.
6. A block rule needs its own approval, exact scope and tested way to undo it. **Stop if any result is blank, unexpected or wrong.** Check every app again before moving to another group.

## Phase 4: Identity-Based Firewall Rules (IDFW)

*Identity Firewall* (IDFW) uses the signed-in person's directory group in a rule. **NSX can link the wrong person to a computer.** This can open access for the wrong person or block the right one.

| Fact | What it means for you |
|---|---|
| A user group works only as the [**source**](https://techdocs.broadcom.com/us/en/vmware-security-load-balancing/vdefend/vdefend-firewall/4-2/security-administration-guide/security/identity-firewall/identity-firewall-workflow/use-case-configuration-examples.html) of a rule | You can't use it as the destination |
| Two ways to see sign-ins: the agent in VMware Tools, or the domain controllers' event logs | Broadcom [recommends the agent for VMs](https://knowledge.broadcom.com/external/article/436006/steps-to-troubleshooting-els-event-log-s.html), and the logs for physical computers |
| A local administrator can [fake who they are](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/common-security.html) | Users mustn't be able to stop or remove the agent. **Don't use this as your only protection** |
| With the agent, set **Applied To** to the [**destination** group](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-0/administration-guide/security/identity-firewall/identity-firewall-workflow.html) | It's easy to get wrong |
| A user rule also needs a [matching rule for the computers](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-0/administration-guide/security/identity-firewall/identity-firewall-workflow.html) | Without it, the user is still blocked |

1. Check that this is supported on every NSX, host, Windows, Horizon and VMware Tools version you use. Turn it on for one test cluster only.
2. In a separate test area, test users signing in and out, shared computers, address changes, reconnections and moved VMs. Include missing and old sign-in data.
3. Check what happens if the identity service or directory is unavailable. Test allowed **and** blocked users.
4. Get the app, directory, network and security teams to approve the results before using this for live access. **Don't rely on a list of users and addresses alone.**

## Phase 5: Validation

**One open or blocked port doesn't prove that the firewall is working.** A timeout could mean that the server is down.

1. Check that both systems are healthy. Use approved tools to test the exact source, destination, protocol and port.
2. Match the result with the **right rule and recent log entry**. Check every host that can run the VMs. The log on each host is `/var/log/dfwpktlogs.log`. Log only the rules you need: too much logging can [cut a host off from NSX and vCenter](https://knowledge.broadcom.com/external/article?articleId=396587).
3. Test access that should work **and** access that should be blocked. Include admin access, DNS, sign-ins, backups, storage, monitoring and recovery.
4. Test every app with its owner, including scheduled jobs and failover. **A list of rules, an old counter or a blank result isn't a pass.**
5. If anything is missing or wrong, stop and contact the network and security teams. Keep watching live traffic after the change.

## Rollback

**Don't use a rollback until it's been tested for this exact change.**

1. Before you start, save the exact rule IDs, order, groups, services and scope. Protect the approved copy, and make sure the team can still reach it if the network fails.
2. Agree who can undo the change, when they should stop, and how to get emergency access. Test this from a **separate** session. Have Broadcom support contacts ready.
3. If needed traffic stops, use only the approved plan. Contact the network and security teams, app owners and Broadcom support. **Treat lost access as an emergency.**
4. **Don't add an Any-to-Any rule, turn off the firewall, remove protection, or guess a rule's name or ID.** Don't keep making changes to see what helps.
5. **Be careful with firewall drafts.** NSX saves one after each change, but publishing a draft [replaces the whole firewall configuration](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/firewall-drafts.html). It would also undo other people's newer changes. Compare it first.
6. After the change is safely undone, check access that should work **and** access that should be blocked. Check the logs for unwanted connections. **If someone may have got in without permission, let the security team lead.**

## Verify

- [ ] Each group has the right members, and no others
- [ ] You can still reach vCenter and NSX Manager
- [ ] Every app works, including backups, scheduled jobs and failover
- [ ] Traffic that should be blocked **is** blocked, by the right rule
- [ ] A person removed from a group loses access after the next sync
- [ ] Each rule has an owner and a review date

## See also

- [NSX Microsegmentation Rollout](../../virtualization/vmware/topics/scenarios/nsx-microsegmentation-rollout.md)
- [A Firewall Rule Blocks an App](../../virtualization/vmware/topics/scenarios/nsx-dfw-blocking-application-traffic.md)
- [NSX Procedures](../../virtualization/vmware/products/nsx/operations/procedures.md)
- [NSX Hardening](../../virtualization/vmware/products/nsx/security/hardening.md)
- [NSX Common Issues](../../virtualization/vmware/products/nsx/troubleshooting/common-issues.md)
- [Storage Runbooks](index.md)
