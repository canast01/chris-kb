---
tags:
  - storage
  - pure
  - quick-start
description: "Your first hour with a FlashArray that you take over: version, health, connected hosts, snapshots, SafeMode and replication, using read-only commands."
---
# Pure FlashArray Day 1 — New Environment Checklist

<div class="kb-summary">
Your first hour with a FlashArray that you take over: what is it, is it healthy, and are its snapshots protected?

*Applies to: Everpure (formerly Pure Storage) FlashArray, Purity//FA 6.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
w: "1. What is it?"
h: "2. Is it healthy?"
u: "3. Who uses it?"
r: "4. Could you get\nit back?"
n: "5. Write it down"
w -> h -> u -> r -> n
```

**In the first hour, only look.** All commands on this page read, and change nothing.

## Before you begin

- **Access:** your own account with the role *readonly*. Don't share `pureuser`
- **Sign in** with SSH, or open the array's address in a browser
- **Pure1:** ask for access. It shows all arrays of your company, with support cases

## 1. What Is It?

```bash
purearray list
purearray list --controller
purearray list --space
purearray list --connect
```

You see the name and version, both controllers, the used space, and the arrays that it's connected to. One controller is primary and one is secondary. That's normal.

## 2. Is It Healthy?

```bash
purealert list
purehw list
puredrive list
pureport list
```

What's good and what isn't: [Health checks](../../storage/products/pure/flasharray/operations/health-checks.md). Write down **old problems** too.

## 3. Who Uses It?

```bash
purevol list --space
pureaudit list
```

In the browser, look at the hosts and their connections. Each host needs paths to **both** controllers. Otherwise it stops during an update.

## 4. Could You Get the Data Back?

```bash
purevol list --snap
purepod list
```

- **Which volumes aren't in a protection group?** They have no scheduled snapshots. Ask the owner whether that's right
- **Is SafeMode on?** Without it, somebody with the admin password can delete the snapshots for good
- **Who may ask Everpure to change SafeMode?** Check that these people still work here
- **ActiveCluster** writes to both arrays at once. **ActiveDR** is a little behind. They aren't the same

A copy on another array isn't a backup: deleted or encrypted data is copied too. More: [Backup and restore](../../storage/products/pure/flasharray/operations/backup-restore.md).

## 5. Write It Down

| What | Where from |
|---|---|
| Name, address, version | `purearray list` |
| Used space | `purearray list --space`. Do it again in a month, and you know how fast it grows |
| Important volumes, with their owner | Ask. The array doesn't know |
| Who gets the alerts | The array's settings, and Pure1 |
| Support contract and SafeMode contacts | Pure1, or your Everpure contact |

## Verify

- You can say which apps stop if this array stops
- You get a test alert yourself
- Each problem from step 2 has a ticket

## See also

- [FlashArray CLI reference](../../storage/products/pure/flasharray/operations/cli-reference.md)
- [FlashArray procedures](../../storage/products/pure/flasharray/operations/procedures.md)
- [ONTAP Day 1](ontap-day1.md)
