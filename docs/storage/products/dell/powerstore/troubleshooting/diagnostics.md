---
tags:
  - dell
  - troubleshooting
  - powerstore
search:
  boost: 1.5
description: "How to collect PowerStore evidence without changing storage or hiding a failed check."
---
# PowerStore — Diagnostics

<div class="kb-summary">
How to collect PowerStore evidence without changing storage or hiding a failed check.

*Applies to: PowerStoreOS 5.x. Check the guides for your version.*
</div>

```d2
direction: down

s1: "Check that apps and hosts are safe" {shape: rectangle}
s2: "Save the error and time" {shape: rectangle}
s3: "Collect read-only status" {shape: rectangle}
s4: "Check every array and host" {shape: rectangle}
s5: "Get a support bundle" {shape: rectangle}
s6: "Share evidence securely" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
s5 -> s6
```

## Before you begin

Command names, actions and limits come from Dell's **PowerStore CLI guides for 5.x** on the
[Info Hub](https://www.dell.com/support/kbdoc/en-us/000130110/powerstore-info-hub-product-documentation-videos), unless another source is linked. The rest is general safety advice.
Check the guides for your version. Nothing here was run on a real array.

!!! danger "Don't change anything just to collect evidence"
    Don't restart nodes, change host access, pause or resume replication, or write to a
    volume. If apps are down, **contact Dell Support now**. Don't wait to finish this page.

Use a read-only account if your version supports one. Keep certificate checks on, and don't
put passwords, tokens or cookies in commands or shared temporary files.

## Step 1: Record What Happened

- The exact array name, model, service tag and version
- The exact error, when it started, and the time zone
- Affected apps, hosts, volumes and sites
- Recent changes, and what has been done since

Save evidence before it's overwritten. If it could be an attack, **involve security before
you change or collect anything else**.

## Step 2: Collect Status

Run the [read-only status check](../operations/health-checks.md#collect-status). It gets
information about the cluster, appliances, hardware, alerts, replication and software.

**`CHECK FAILED` or `CHECK INCOMPLETE` means part of the array's health is unknown.** If a
list could have more than 2,000 items, make sure none are missing. Save the time with every
result.

For the affected area, use the [CLI reference](../operations/cli-reference.md#check-status)
and the guide for your version. **Use exact IDs.** Don't use filters that show nothing after
an error.

## Step 3: Check the Hosts

On **every affected host**, save its storage errors and path details using the operating
system's guide. Compare its paths, WWNs and initiators with your approved records. One
working host **doesn't prove** the others are healthy.

## Step 4: Check Replication and Metro

Check **both arrays**. Save the session IDs, types, roles, states and latest copy times. For
Metro, also check the witness from both sites, and which hosts can write. **Don't change
anything.** Use [common issues](common-issues.md#metro-has-a-problem).

## Step 5: Get a Support Bundle

1. Ask Dell Support which bundle they need, and follow the guide for your version. Don't
   use old API commands.
2. Check its time, the appliances it covers and that it finished.
3. It can include **private system details**, so limit who can open it. Only upload it to
   the correct support case, using the secure method Dell gives you.
4. Keep a copy for as long as your company's rules say.

Continue with [escalation](escalation.md).

---

## See also

- [PowerStore — Common Issues](../common-issues/)
- [PowerStore — Escalation](../escalation/)

## Verify resolution

- The apps and data are correct, and the **app owners agree**
- **Every host** has the paths it should to both nodes, and they all work
- Replication and Metro are healthy on **every array involved**
- There are no new alerts, and no check failed or left anything out
- Separate backups still work, and the changes have been recorded

**Don't mount or write to a volume just to prove that a fix worked.** It could be in use, or
be the wrong copy. If a test is needed, use an approved test volume.
