---
tags:
  - ceph
  - security
description: "How to protect Ceph keys, and plan key, permission and connection changes safely."
---
# Ceph — Authentication

<div class="kb-summary">
How to protect Ceph keys, and plan key, permission and connection changes safely.

*Applies to: Ceph Reef / Squid*
</div>

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Before you run a command

```d2
direction: down

need: "Do you need to check or change\na Ceph account or key?" {shape: rectangle}
exposed: "Could a key have been shown,\nsaved or copied?" {shape: diamond}
security: "Contact the security and Ceph teams now\nKeep the logs, and don't share the key" {shape: rectangle}
shows: "Could the command show a key\nor change access?" {shape: diamond}
plan: "Is there an approved plan on a secure computer,\nwith a tested way to restore access?" {shape: diamond}
stop: "Don't run it\nGet help from the Ceph team" {shape: rectangle}
go: "Use the guide for your exact version\nMake one change at a time" {shape: rectangle}
check: "Check every app and service\nDon't save or share any keys" {shape: rectangle}

need -> exposed
exposed -> security: "Yes or not sure"
exposed -> shows: "No"
shows -> go: "No"
shows -> plan: "Yes or not sure"
plan -> stop: "No or not sure"
plan -> go: "Yes"
go -> check
```

*This is a general safety rule, not a Ceph procedure.*

## Commands that show keys

!!! danger "Some commands that look safe show secret keys"
    **Don't use the old commands from this page or saved copies of them.** One showed the **monitor's key**. Others showed the main admin key, and bootstrap, storage device and app keys. Stop automation that uses them before its next run. If one is already running, **don't stop it suddenly**. Contact the Ceph team.

    Protect the monitor's key **as carefully as the main admin key**. Ceph's *User Management* page (latest docs, for a **development** version) uses it to repair the main admin account. **Use that recovery method only with your Ceph support provider.**

| Command | What the latest Ceph docs say |
|---|---|
| `ceph auth ls` | The sample output includes **each account's key** |
| `ceph auth get`, `ceph auth export` | They return an account's **key** and permissions |
| `ceph auth get-or-create`, `ceph auth get-or-create-key` | They return the account's **key** |
| `ceph auth print-key` | It shows **only the key** |

The old page also used `ceph auth get-key`. It isn't on the Ceph page we checked, but **treat it as showing a key**. Hiding lines with `grep` doesn't make these commands safe.

**If a key may have been exposed, contact the security and Ceph teams straight away:**

1. Let the security team lead. Bring in your Ceph support provider.
2. Keep the logs. Check the screen, terminal history, recordings, backups and saved files. **Don't copy or share the key.**
3. Find **everything** that uses the key, then plan and test the replacement. **Don't change or delete a monitor's key yourself.** That could stop the monitors working.

---

## Store and share key files safely

- Give each app its own account, with only the access it needs. **Never give an app the main admin key.**
- Limit who can read each key file **before** you put a key in it. The service that uses it must still be able to read it, and that service might not run as `root`.
- Don't put keys in `/tmp`, command options, environment variables, logs, chats or tickets.
- Send keys through an approved, encrypted method. **Check that you have the right server, and never turn off SSH host key checks.**
- Keep admin and monitor keys off app servers. Encrypt any backup that contains keys, and limit who can read it.
- **A failed check doesn't prove that a key isn't on a server.** The old check could say "absent" when it failed. Use **UNKNOWN**, and check that server by hand.

---

## Change permissions safely

!!! danger "`ceph auth caps` replaces all of an account's permissions"
    Ceph's *User Management* page (latest docs, for a **development** version) says this command **replaces all of the account's current permissions**. Anything you leave out is removed. In its example, the main admin account loses most of its access. **Don't use it to clear an "access denied" error or to check permissions.** That includes bootstrap accounts.

1. Find out what uses the account, and exactly what access it needs.
2. Have an approved Ceph administrator review its current permissions on a secure admin computer. **The command they use may also show the key.**
3. Keep an approved record of **all** the current permissions, without the key. Include every permission that's still needed in the plan.
4. Get approval from the Ceph, app and security teams. Agree how to restore access, and make sure another approved administrator can sign in.
5. Make one change using the guide for your version, then test the app.

**If access has already been lost,** don't keep guessing at permissions or recreate the account. Keep the logs, and contact your Ceph support provider. If apps or administrators have lost access, treat it as an outage.

---

## Replace a key safely

!!! danger "Don't use the old key replacement steps"
    They deleted an account that the steps **never created**, and didn't list every app that used it. They also suggested deleting an account first. **If the wrong account is deleted, its apps can lose access.**

1. If the key may have been exposed, **let the security team lead straight away**. Don't wait for a routine change.
2. List **every** app, server, backup and service that uses the key. Agree with their owners how you'll replace it and restore access.
3. Check whether your version lets you move each app to a **separate new account** first. If you use this method, test every app with the new account.
4. The latest docs also list `ceph auth rotate`, but the page we checked **doesn't say whether apps need the new key afterwards**. Don't use it without a tested plan for your version.
5. Keep the old account until you know that **nothing** uses it. Get approval before deleting it, then check every app again.

---

## Change encryption and connection settings safely

!!! danger "Don't paste the old encryption commands"
    One block turned on secure connections across the cluster, checked the settings, then **turned off the older connection method (msgr1)**. A failed check **didn't stop the last command**, so older apps and services could lose access. Another block showed the sign-in ticket settings, then **changed two of them**.

1. Find every app, service and Ceph version that connects to the cluster. Check each one using the guide for its exact version.
2. Test each change away from live systems. Get approval, choose a safe time and agree how to undo it.
3. Change one setting at a time, then check cluster health and every app. **Don't turn off msgr1 until you've confirmed that nothing uses it.**

**If something stops working,** don't keep switching settings, or restart monitors or storage services. Keep the logs, and contact your Ceph support provider.

## Check sign-in problems safely

1. Check cluster health, and read the full error message. **"Access denied" isn't a reason to give an account more access.**
2. Check that the app uses the right account, cluster and key file. Make sure the service can read the file, **but don't show what's in it**.
3. Check the time on the app server and **every** monitor.
4. Sign-in debug logs can contain sensitive information. Only turn them on if your Ceph support provider asks you to, protect the logs, and turn them off afterwards.

```bash
# Show cluster health (this doesn't check sign-in)
ceph health detail
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```

**Source:** Ceph's *User Management* page (latest docs, for a **development** version) covers the key commands, permission warning, recovery method and `ceph auth rotate`. A page-reading tool checked it on 1 December 2026, and **your version may be different**. The other advice is general safety guidance. The commands weren't run on a real system. The old page also had unconfirmed technical details, so they were removed.

---

## See also

- [Ceph — Access Control](../access-control/)
- [Ceph — Hardening](../hardening/)
