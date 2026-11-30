---
tags:
  - dell
  - security
description: "How to make PowerStore more secure without cutting off hosts, administrators or support."
---
# PowerStore — Hardening

<div class="kb-summary">
How to make PowerStore more secure without cutting off hosts, administrators or support.

*Applies to: PowerStoreOS 5.x. Check the guides for your version.*
</div>

```d2
direction: down

s1: "Record the current settings and who uses them" {shape: rectangle}
s2: "Choose one approved change" {shape: rectangle}
s3: "Test it away from production" {shape: rectangle}
s4: "Plan how to get back in" {shape: rectangle}
s5: "Make the change, then check everyone" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

## Before you begin

CLI names, roles and version details come from Dell's **PowerStore CLI Reference Guide 5.x
(Rev. A14)** on the [Info Hub](https://www.dell.com/support/kbdoc/en-us/000130110/powerstore-info-hub-product-documentation-videos). The rest is general safety advice. Use the Security
Configuration Guide for your version. Nothing here was run on a real array.

!!! danger "Security changes can cause an outage"
    The wrong sign-in, certificate or firewall change can cut off administrators, hosts,
    replication or support. Make **one approved change at a time**. Plan how you'll get
    back in, and check whether the change can be undone.

## Protect Administrator Access

1. Use the [least access](access-control.md#choose-a-role) each person or tool needs, and
   review accounts regularly.
2. Plan [multi-factor sign-in](authentication.md#choose-a-sign-in-method) and emergency
   access. **CAC/PIV can't be turned off.**
3. In 4.3 and later, consider [multiparty
   authorization](access-control.md#require-a-second-approval) for critical actions.
4. Use your company's password, lockout and session rules, if your version supports them.
   Don't use fixed values from old pages. Check that a lockout rule **can't block emergency
   access**.

## Limit Network Access

!!! danger "Don't copy firewall rules from an old page"
    The old rules blocked port 443 for one firewall zone. That could cut off administrators,
    backups, monitoring, VMware or replication, and they may be on the wrong firewall.

1. List **every** connection that's needed, including its source, target, port and
   direction. Check Dell's guide and your real traffic. Include both replication sites.
2. Allow only the systems that need it. Have the network team check the **right firewall**.
3. Add and test the new access first. Find out what uses an old rule before you remove it,
   and keep a separate way in.
4. Test administrators, tools, replication and support. Then check that other systems
   **can't connect**.

## Protect Hosts and Files

- Check the zoning, networks, initiators and volume attachments for **every host**. Follow
  the [host access rules](access-control.md#control-host-access).
- Only change the network packet size (MTU) if **every device** on the path supports it.
  Test every path. Larger packets **don't add security**.
- Check every export and share against its approved users. Follow the [file access
  rules](access-control.md#control-file-access).

## Keep Software Secure

1. Read Dell's **security advisories** for your exact model and version.
2. Check whether you're affected, how urgent it is, and whether there's a safe workaround.
3. Use the [upgrade checks](../operations/install-upgrade.md). **Don't skip host path,
   replication or Metro checks** to save time.
4. Check the version and the advisory again afterwards.

## Log and Monitor

- Send the right audit events to a **separate, protected log server**. Check which events
  your version can send, and encrypt them if it can.
- Set the clocks on every system correctly, so you can compare events.
- Alert on failed sign-ins, new accounts, role changes, deletions and changes to
  encryption, replication or logs. **Test that the alert reaches someone.**
- Check that logs keep arriving. **No events doesn't mean nothing happened.**

## Use Dell Support Connections Safely

Check what data is sent, where it goes, and whether your company allows it. Limit and
record remote access. Have an approved administrator watch remote sessions. **Don't turn
support off** without checking how it affects alerts and parts delivery. Get the network
rules for your version from Dell, **not from an old page**.

## Verify

- Every change was approved, worked, and has an owner
- Administrators, emergency access, **every host**, replication, backups and support still
  work
- Blocked users and systems **can't get in**
- Security alerts reach the right people, and logs arrive at a protected server

---

## See also

- [Powerstore — Authentication](../authentication/)
- [Powerstore — Access Control](../access-control/)
- [Powerstore — Encryption](../encryption/)
