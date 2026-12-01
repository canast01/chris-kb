---
tags:
  - nsx-t
  - nsx
  - active-directory
  - microsegmentation
  - distributed-firewall
  - identity-firewall
  - vcenter
  - security
  - runbook
description: "Cross-product runbook for deploying NSX-T microsegmentation backed by Active Directory identity. Covers AD LDAP integration, security group creation from..."
---

# NSX-T Microsegmentation with Active Directory Integration

*Applies to: Storage (multi-vendor)*

<div class="kb-summary">
Cross-product runbook for deploying NSX-T microsegmentation backed by Active Directory identity. Covers AD LDAP integration, security group creation from AD groups, Distributed Firewall (DFW) tier rules, Identity Firewall (IDFW) for user-based policies, and full connectivity validation with rollback steps.
</div>

![NSX-T Microsegmentation with Active Directory Integration — Diagram](../../assets/storage-runbooks-nsxt-microsegmentation-ad-integration-diagram.svg)

!!! danger "Firewall commands, rollbacks and tests removed"
    **Don't use saved copies of this runbook.** One block added a few allow rules, then a rule to **drop all other traffic the firewall handled, from anywhere to anywhere**. It could have affected admin access, DNS, sign-ins, backups and storage. The allow rules also used a service the page hadn't created yet. **If NSX rejected those rules but accepted the drop rule, traffic could have been blocked.** We worked this out from the commands and didn't test it.

    **The rollbacks weren't safe either.** One looked for a rule ID that the setup never set. Another allowed **all** traffic. The third said it turned off the firewall for one network, but its command set `urpf_mode` to `NONE` instead. **That setting may control a check for fake source addresses.** Other commands put passwords in commands and skipped certificate checks. The image showed allow rules that the commands didn't create.

    **If someone used these steps, contact the network and security teams, app owners and Broadcom support straight away.** If people or services have lost access, **treat it as an emergency**. Say what was run and when. Keep any working admin session open, and use only approved emergency access. Don't run another command, use an old rollback, add an Any-to-Any rule, turn off the firewall, or restart systems. Let the teams use a tested plan. **If protection may have been removed or someone may have got in without permission, let the security team lead.** Don't share or suddenly replace any exposed passwords. Keep the logs. This is general safety guidance. It wasn't checked against a Broadcom or Microsoft guide.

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

## Before You Begin

**Prerequisites:**

| Component | Requirement |
|---|---|
| NSX Manager | NSX-T 3.1+ deployed (cluster or single node), admin credentials |
| vCenter | Integrated with NSX-T via Compute Manager |
| Active Directory | Domain functional level 2008 R2+; service account with read access to OU |
| LDAP connectivity | NSX Manager → AD over LDAPS (normally TCP 636). **Don't use unencrypted LDAP** |
| ESXi hosts | NSX-T kernel modules installed and host transport nodes prepared |
| VM tagging | vCenter tags created: `tier=web`, `tier=app`, `tier=db` |
| Horizon (IDFW only) | Windows Desktop VMs joined to domain; Guest Introspection deployed |

**Accounts needed:**

```text
nsx_ldap_svc@corp.local — service account, Domain Users, read-only LDAP bind
NSX admin credentials
vCenter administrator credentials
```

---

## Phase 1: Connect NSX Manager to Active Directory

**Keep directory changes separate from firewall changes.** Use Broadcom's and Microsoft's guides for your versions.

1. Get the directory and security teams to approve an account with the least access it needs. **Don't put its password in a command, file or ticket.**
2. Use an encrypted connection and check the server's certificate. **Don't use plain LDAP or skip the check.**
3. Keep another tested admin sign-in open. Check the directory servers, domains, groups, DNS and time settings.
4. Test known users **and** users who shouldn't have access. **A connection test doesn't prove that group membership is right.**

---

## Phase 2: Create NSX Security Groups

**Tags and groups can decide which firewall rules apply, so changing them can change live access.** Don't tag VMs by matching part of a name.

1. Check each VM's exact name, ID, owner and existing tags and groups with a second person. Find every rule that uses them.
2. Save the current settings, and plan how to undo each change.
3. Get approval and test one VM that isn't in use. Check its exact group membership and every rule that affects it.
4. **Stop if a VM is missing, unexpected or in more than one group.** Check access again after each change.

---

## Phase 3: Distributed Firewall Rules

**Never put new allow rules and a rule that blocks everything else in the same change.**

1. List all traffic with each system owner. Include vCenter, NSX, hosts, DNS, time, sign-ins, backup, storage, replication, monitoring, load balancers, recovery and admin access. **Traffic logs may not show connections that are only needed sometimes.**
2. Check every service, group, category, priority and scope. Find every other rule that could apply first. **Don't assume that a higher or lower number wins. Check Broadcom's guide for your version.**
3. Protect management and emergency access in an approved way, and test it from a **separate** session.
4. Test the rules, rule order and recovery plan in a separate test area. Check connections that should work **and** ones that should be blocked.
5. Get approval for one small group. Confirm that the exact allow rules are active and tested **before anyone considers a limited block rule**. Don't use an Any-to-Any rule.
6. A block rule needs its own approval, exact scope and tested way to undo it. **Stop if any result is blank, unexpected or wrong.** Check every app again before moving to another group.

---

## Phase 4: Identity-Based Firewall Rules (IDFW)

**A signed-in user isn't always linked to the right IP address.** This can open access for the wrong person or block the right one.

1. Check that this is supported on every NSX, host, Windows, Horizon and VMware Tools version you use. Follow Broadcom's guide.
2. In a separate test area, test users signing in and out, shared computers, address changes, reconnections and moved VMs. Include missing and old sign-in data.
3. Check what happens if the identity service or directory is unavailable. Test allowed **and** blocked users.
4. Get the app, directory, network and security teams to approve the results before using this for live access. **Don't rely on a list of users and addresses alone.**

---

## Phase 5: Validation

**One open or blocked port doesn't prove that the firewall is working.** A timeout could mean that the server is down.

1. Check that both systems are healthy. Use approved tools to test the exact source, destination, protocol and port.
2. Match the result with the **right rule and recent log entry**. Check every host that can run the VMs.
3. Test access that should work **and** access that should be blocked. Include admin access, DNS, sign-ins, backups, storage, monitoring and recovery.
4. Test every app with its owner, including scheduled jobs and failover. **A list of rules, an old counter or a blank result isn't a pass.**
5. If anything is missing or wrong, stop and contact the network and security teams. Keep watching live traffic after the change.

---

## Rollback

**Don't use a rollback until it's been tested for this exact change.**

1. Before you start, save the exact rule IDs, order, groups, services and scope. Protect the approved copy, and make sure the team can still reach it if the network fails.
2. Agree who can undo the change, when they should stop, and how to get emergency access. Test this from a **separate** session. Have Broadcom support contacts ready.
3. If needed traffic stops, use only the approved plan. Contact the network and security teams, app owners and Broadcom support. **Treat lost access as an emergency.**
4. **Don't add an Any-to-Any rule, turn off the firewall, remove protection, or guess a rule's name or ID.** Don't keep making changes to see what helps.
5. After the change is safely undone, check access that should work **and** access that should be blocked. Check the logs for unwanted connections. **If someone may have got in without permission, let the security team lead.**

---

## See Also

- [NSX-T Overview](../../../virtualization/vmware/products/nsx/)
- [NSX-T Troubleshooting](../../../virtualization/vmware/products/nsx/troubleshooting/)
- [VMware vCenter](../../../virtualization/vmware/products/vcenter/)
- [DR Failover: SRM + SnapMirror](../dr-failover-vmware-srm-snapmirror/)
- [vSAN Stretched Cluster Setup](../vsan-stretched-cluster-setup/)
