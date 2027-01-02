---
tags:
  - ceph
  - security
description: "Handle Ceph keys safely: which commands show them, how to replace a key without an outage, and what to do when one leaked."
---
# Ceph — Authentication

<div class="kb-summary">
Which commands show keys, how to replace a key without an outage, and what to do when one leaked.

*Applies to: Ceph Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "1. New key,\nold one still works"
b: "2. Give it to\nthe program"
c: "3. Test"
d: "4. Old key off"
a -> b -> c -> d
```
## Before you begin

- **Access:** a node with the admin key
- **Way back:** a second admin can sign in too
- **Try it** with a test account first

## Commands that show keys

| Command | Shows |
|---|---|
| `ceph auth ls` | **all** keys |
| `ceph auth get`, `export`, `get-key`, `print-key` | one key |
| `ceph auth get-or-create`, `rotate` | They return the new key |
| `ceph config-key dump` | keys of the disk encryption, and others |

- Add `-o <file>` after `umask 077`. Then the key is in the file, not on the screen
- The key of the **monitors** is as powerful as that of the admin

**Did a key get out,** in a log, a chat, a ticket or a recording? Tell the security team now. Then [replace it](#replace-a-key-safely). Old versions of this page had commands that showed keys. Did you use them in a recorded session? Check that too.

## Store and share key files safely

- Each program gets [its own account](../access-control/index.md)
- Set the rights of the file **before** the key is in it
- Never in `/tmp`, on a command line, in Git, in a chat or in a ticket
- No admin key on servers that run programs
- Encrypt backups that contain keys

## Replace a key safely

**The old and the new key can work at the same time.** So there's no outage.

1. List every server and program that uses this account.
2. Make a **pending** key: `rotate-pending`, from versions 20.2.6 and 21.2.1 on. Before that, it's `get-or-create-pending`. The old key still works.
3. Bring the new key to **all** these servers. In the output, it's the line `pending key`.
4. Only then restart the programs, one after the other, and test.
5. Make the new key final: `commit-pending`. Now the old one stops working.

The exact commands: [Ceph, Key Rotation](https://docs.ceph.com/en/latest/rados/operations/user-management/#key-rotation).

!!! warning "The old key can end earlier"
    It works until the new key is **used for the first time**. That's why step 3 comes before step 4. Something wrong before that? `clear-pending` removes the new key again

- Plain `rotate` ends the old key **at once**. Only use it when a key leaked, together with the security team
- Keys of Ceph's **own services** (`osd.`, `mgr.`, `mon.`) work differently. Read Ceph's page first

## Change permissions safely

!!! danger "`ceph auth caps` replaces everything"
    What you leave out is gone. If that happens with `client.admin`, **you lock yourself out**.

1. A Ceph admin writes down **all** rights that the account has now, without the key.
2. Write the complete new list: the old rights that are still needed, **and** the new ones.
3. Let a second person read it.
4. Change it with [Ceph's steps](https://docs.ceph.com/en/latest/rados/operations/user-management/#modifying-user-capabilities).

Then test the program. Locked out as admin? Don't try around. [Get help](../../troubleshooting/escalation/index.md).

## Change encryption and connection settings safely

Ceph has two ways to connect: the new one (port 3300, can encrypt) and the old one (port 6789, can't).

1. Which clients are there? `ceph features` shows how old they are.
2. Test the change on a test cluster.
3. Change one setting, and check all programs. Then the next one.
4. Switch the old way off **last**, when nobody uses it any more.

The settings are in [Encryption](../encryption/index.md).

## "Access denied": what to check

1. Is the right account used, with the right key file?
2. Can the program read the file? Check as the account that runs it.
3. Is the time right, on the client and on **all** monitors?
4. Was a key replaced lately?
5. Only then look at the rights. Don't just give `allow *`.

## See also

- [Ceph — Access Control](../access-control/index.md)
- [Ceph — Hardening](../hardening/index.md)
- [Ceph's page about accounts](https://docs.ceph.com/en/latest/rados/operations/user-management/)
