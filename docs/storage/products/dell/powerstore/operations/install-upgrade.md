---
tags:
  - dell
  - operations
description: "How to prepare PowerStore for an upgrade, choose a supported path and check every host before and after."
---
# PowerStore — Install & Upgrade

<div class="kb-summary">
How to prepare PowerStore for an upgrade, choose a supported path and check every host before and after.

*Applies to: PowerStore T, Q and X models. Check Dell's guides for your model and version.*
</div>

```d2
direction: down

s1: "Check the model and current version" {shape: rectangle}
s2: "Choose a supported upgrade path" {shape: rectangle}
s3: "Read every release note on the path" {shape: rectangle}
s4: "Check every host path and replication session" {shape: rectangle}
s5: "Run Dell's health check and get approval" {shape: rectangle}
s6: "Upgrade, then check everything again" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
s5 -> s6
```

## Before you begin

The versions and paths come from Dell's [PowerStoreOS matrix](https://www.dell.com/support/kbdoc/en-us/000175213), last changed on **20
November 2026**. **Check the live matrix again before you upgrade.** The rest is general
safety advice. Use the Software Upgrade Guide from the [Info Hub](https://www.dell.com/support/kbdoc/en-us/000130110/powerstore-info-hub-product-documentation-videos).

!!! danger "PowerStore X doesn't support 3.5 or later"
    Check the **exact model** first. Don't use a T or Q model's path for an X model.

!!! danger "Non-disruptive doesn't mean risk-free"
    Nodes restart during an upgrade. If a host doesn't have a working path to the **other
    node**, it could lose its storage. Check **every host before you start**.

## Choose a Version

| Model | Recommended in the 20 November 2026 matrix |
|---|---|
| **T and Q** | **4.3.1.3 LTS2026**. Q models need 4.0 or later |
| **X** | **3.2.1.6** |

The newest release isn't always the recommended one. Make sure the version works with your
hosts, multipath software, replication partners, backup tools and VMware. For **newer
models**, use the Info Hub, because these tables may not cover them.

## Check the Upgrade Path

### T and Q Models

Q models start at 4.0, so only the **4.x** row applies to them.

| From | To 4.x | To 5.x |
|---|---|---|
| **1.0.x** | 2.1.x → 3.x → 4.x | 2.1.x → 3.x → 4.x → 5.x |
| **2.0.x or 2.1.x** | 3.x → 4.x | 3.x → 4.x → 5.x |
| **3.0.x, 3.2.x, 3.5.x or 3.6.x** | 4.x | **4.x → 5.x** |
| **4.x** | 4.x | 5.x |

This table is a summary. Check the exact release for **each step**. **Don't go straight
from 3.x to 5.x.**

### X Models

| From | To 3.2.x | To 3.5 or later |
|---|---|---|
| **1.0.x** | 2.0.x → 2.1.x → 3.2.x | **Not supported** |
| **2.0.x** | 2.1.x → 3.2.x | **Not supported** |
| **2.1.x or 3.2.x** | 3.2.x | **Not supported** |
| **3.0.x** | **Not supported**, so contact Dell Support | **Not supported** |

X models also need the right pre-upgrade package and ESXi build. Check both in the
[matrix](https://www.dell.com/support/kbdoc/en-us/000175213).

## Check for Special Instructions

Read Dell's article **before** you upgrade if any of these apply:

| Situation | Read first |
|---|---|
| Going directly from 3.0.x or 3.2.x to 4.x | [KB 000228564](https://www.dell.com/support/kbdoc/en-us/000228564) |
| Upgrading three or more appliances to 4.1 | [KB 000286668](https://www.dell.com/support/kbdoc/en-us/000286668) |
| Running 4.1.0.0 on a cluster installed with 3.x or older | [KB 000351171](https://www.dell.com/support/kbdoc/en-us/000351171) |
| Target is 4.1.0.1 or 4.1.0.2, and the Metro cluster was installed with 3.x | [KB 000328976](https://www.dell.com/support/kbdoc/en-us/000328976) |
| Target is 4.1.0.2 or 4.2.0.0, and you'll update drive firmware | [KB 000361501](https://www.dell.com/support/kbdoc/en-us/000361501) |
| Target is 4.2.0.0, from 4.0 or earlier with NVMe expansion enclosures | [KB 000365743](https://www.dell.com/support/kbdoc/en-us/000365743) |
| Target is 4.2.0.0, using Metro with Windows or Linux clusters | [KB 000377100](https://www.dell.com/support/kbdoc/en-us/000377100) |
| Target is 4.4.0.0, and STIG is turned on | [KB 000441131](https://www.dell.com/support/kbdoc/en-us/000441131) |
| Target is 4.4.0.0, and you use Metro | [KB 000458042](https://www.dell.com/support/kbdoc/en-us/000458042) |
| Upgrading a multi-appliance cluster to 4.4.x or 5.0.x | [KB 000486105](https://www.dell.com/support/kbdoc/en-us/000486105) |

**This isn't a full list.** Read the release notes for every version on your path.

!!! warning "Check these fixes before you choose a 4.x version"
    Dell lists these as **fixed in 4.3.1.3**. See the [4.3.1.x notes](https://www.dell.com/support/kbdoc/en-us/000427228):

    - **PSSLDF-71414:** after going from 4.0 or earlier straight to 4.3 or later, host
      access could fail on volumes whose **Metro or synchronous replication** was set up
      before the upgrade.
    - **PSSLDF-59616:** going from 3.x or 4.0 to 4.1, 4.2 or 4.3 could **pause replication
      and fracture Metro sessions**.

    Don't assume another release has these fixes. Check its notes or ask Dell Support.

## Prepare for the Upgrade

1. Check the model, version, support contract and upgrade path on **every appliance**.
2. Run Dell's current **Pre-Upgrade Health Check**. Fix every problem, and don't skip a
   failed check.
3. Check **every host**. Make sure it has the paths it should, that they all work, and
   that they reach **both nodes**. Use the host and multipath guides. **One working path
   isn't enough.**
4. Check every replication and Metro session on **all arrays**, including any Metro
   witness. Get the right Dell steps for your setup.
5. Check the hardware, alerts, space, network, time, DNS and support connection.
6. Make sure backups **on another system** can be restored. **Snapshots on the array aren't
   a software rollback.**
7. Get approval. Agree who can stop the upgrade, when to contact Dell, and how to keep apps
   safe if storage access is lost.

Don't clear alerts, delete data or restart nodes just to pass a check.

## Upgrade

1. Get the **right package for your model** from Dell, and check it with Dell's published
   checksum or signature.
2. Follow the Software Upgrade Guide for your exact path. **Don't use old REST upload or
   install commands.**
3. Do one supported step at a time. Check everything before the next step.
4. Watch the appliance, host paths, apps, replication and Metro **throughout the upgrade**.
5. If anything unexpected happens, **stop and contact Dell Support**. Don't restart a node,
   force the upgrade, or promote or change Metro to see if it helps.

Don't rely on fixed upgrade times. They can vary.

## Install PowerStore

Use Dell's site preparation, hardware and first setup guides for your **exact model**.
Follow the sign-in instructions supplied with it. **Don't use IP addresses or passwords
from old pages.** Set a strong, unique password before production use, and follow the
[host checks](procedures.md#add-or-remove-a-host).

## Add or Remove an Appliance

Check Dell's list of supported clusters first. Before you **remove** one, make sure all its
volumes, NAS servers and other data have moved, every host still works, and backups can be
restored. Follow Dell's guide with Support. **Only erase an appliance after its data owner
and a second person confirm it's the right one.**

## Replace a Drive

Follow the instructions for your model or from Dell Support. Check the appliance, slot,
serial number and drive status. **Don't remove a drive just because of a light or an old
alert.** Check that it's safe first, and watch the repair until it finishes. Don't rely on
fixed rebuild times.

## Verify

- Every appliance runs the planned version, with no new alerts
- **Every host** has the paths it should to both nodes, and they all work
- Replication and Metro are healthy on **every array involved**, and the copies are recent
  enough
- App owners have checked their apps and data
- Backups and monitoring still work, and the change has been recorded

---

## See also

- [Powerstore — Procedures](../procedures/)
- [Powerstore — Health Checks](../health-checks/)
- [Powerstore — Deploy](../../deploy/)
