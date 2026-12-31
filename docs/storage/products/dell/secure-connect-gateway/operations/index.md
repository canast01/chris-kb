---
tags:
  - dell
  - operations
description: "Daily gateway checks, how to fix a system that stopped reporting, and how to update the gateway safely."
---
# Secure Connect Gateway — Operations

<div class="kb-summary">
Daily gateway checks, how to fix a system that stopped reporting, and how to update the gateway safely.

*Applies to: Secure Connect Gateway 5.x (virtual edition)*
</div>

!!! danger "Don't use the gateway commands from old versions of this page"
    We couldn't find those commands, log folders or API addresses in Dell's guides, so they were removed. **Use the gateway's web page instead**, and ask Dell Support before you change anything from a command line.

## Before you begin

- **Access:** your own admin account on the gateway's web page, `https://<gateway>:5700`
- **List:** an approved list of every system that should report through this gateway
- **Approval:** get change approval before an update, a restart or a settings change
- **Watching without it:** know how you'll spot faults while the gateway is down

## Daily Checks

| Check | Where | Good result |
|---|---|---|
| Every system is there | **Devices** page | It matches **your own list**. A missing system won't raise an alarm |
| Each one was checked successfully | **Devices** page, inventory validation status | **Success**. Read the reason for any warning |
| Each one is connected | Select the system to open its overview | **Connected**, with a recent heartbeat. Some types show **Remote access not supported** |
| Data reaches Dell | Dell AIOps (CloudIQ), **Last Contact Time** | It's recent for every system |
| The virtual machine is healthy | Your hypervisor | Enough disk, memory and CPU |

**A green gateway doesn't mean your storage is healthy.** Check the storage itself too.

## A System Stopped Reporting

```d2
direction: down
q1: "Do all systems have the problem?" {shape: diamond}
gw: "Check the gateway, then its way out to Dell"
q2: "Can the system reach the gateway?" {shape: diamond}
net: "Fix the network, port 9443 or DNS"
set: "Check the support settings on the system"
ok: "Check the Last Contact Time again"
q1 -> gw: "Yes"
q1 -> q2: "No, just one"
q2 -> net: "No"
q2 -> set: "Yes"
gw -> ok
net -> ok
set -> ok
```

1. **Check the storage system directly first.** It may have a real fault, and Dell may not have been told
2. Find out what changed: firewall, proxy, DNS, address, certificate or password
3. **All systems affected:** check the virtual machine, then the ports out to Dell. See [Ports](../../dell-aiops/architecture/ports.md)
4. **One system affected:** check that it can reach the gateway on port 9443. Then check its own support settings
5. Don't delete the system and add it again as a first step. Ask Dell Support what you'd lose
6. When it's fixed, send a test alert **from the storage system** and check that it arrives

## Update the Gateway

1. Read the release notes for the new version. Check that your systems are still supported
2. Tell the people who rely on Dell's automatic cases. **Alerts may not reach Dell during the update**
3. Make a backup the way Dell's guide says. If you use a snapshot, check that Dell supports it, and delete it afterwards
4. Update one gateway at a time, if you have two
5. Follow the steps in Dell's guide for your version
6. Do the daily checks again, and compare with your list

## Verify

- Every system on your list is there, with a recent heartbeat
- A test alert reached Dell and the right person in your team
- Any snapshot or paused alert from the change has been cleaned up
- The change record says what was done

## See also

- [FAQ](faq.md)
- [Ports](../../dell-aiops/architecture/ports.md)
- [Dell AIOps — Diagnostics](../../dell-aiops/troubleshooting/diagnostics.md)
