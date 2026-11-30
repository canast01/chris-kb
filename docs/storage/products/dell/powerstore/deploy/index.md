---
tags:
  - dell
  - deployment
search:
  boost: 1.5
---
# Dell PowerStore — Initial Deployment

<div class="kb-summary">
How to plan and set up PowerStore, connect the first host, and check it without overwriting data.

*Applies to: PowerStoreOS 5.x. Check the guides for your version.*
</div>

```d2
direction: down

s1: "Check the exact model and design" {shape: rectangle}
s2: "Follow the hardware guide" {shape: rectangle}
s3: "Complete first setup" {shape: rectangle}
s4: "Check health and network paths" {shape: rectangle}
s5: "Protect access and support" {shape: rectangle}
s6: "Connect one host to a new test volume" {shape: rectangle}
s7: "Set up and test recovery" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
s5 -> s6
s6 -> s7
```

## Before you begin

Use the hardware, planning, network and setup guides for your **exact model and version**
from Dell's [Info Hub](https://www.dell.com/support/kbdoc/en-us/000130110/powerstore-info-hub-product-documentation-videos). Any CLI details come from Dell's 5.x CLI guides. The rest is
general safety advice, and nothing here was run on a real array.

!!! danger "Don't write to a disk to test it"
    The old page used `dd` to write zeros straight to a disk, which **can destroy live
    data**. If it was run, **stop using that disk**. Don't repair or format it. Contact its
    owner and Dell Support.

<!-- video-link -->
!!! tip "Video Walkthrough"
    [:fontawesome-brands-youtube: Dell PowerStore Initial Configuration](https://www.youtube.com/watch?v=_zbJH90Muc4){ .md-button }
<!-- /video-link -->

The video is extra help. **If it's different from Dell's guide for your model, follow the
guide.** Don't use its example addresses or passwords.

## 1. Plan the Setup

1. Check the model, what was ordered, support contract, location, power, cooling and
   network connections. **Models aren't all the same.**
2. Choose a supported version from the
   [matrix](https://www.dell.com/support/kbdoc/en-us/000175213). Check that your hosts,
   switches, VMware, backup tools and replication work with it.
3. Reserve the right names and addresses. Check DNS, time servers, VLANs, gateways,
   firewalls and packet sizes (MTU). **Don't copy example addresses.**
4. Agree on storage, access, encryption, protection, capacity and recovery with the owners.
5. If it will join a cluster, check Dell's list of supported setups **before you turn it
   on**. Get approval for changes to existing systems.

## 2. Install the Hardware

Have trained people follow Dell's instructions for that **exact model**. Check the service
tag, rack position, power feeds and every cable. **Don't guess the power-on order**, and
don't treat a light or a wait time as proof that it's ready. If anything looks wrong, stop
and contact Dell Support.

## 3. Complete First Setup

1. Follow the first sign-in and discovery steps supplied for that model. Make sure it's the
   **right array**. Don't accept a certificate until you've checked it another way.
2. Check every name, address and network setting before you apply it. Some choices may be
   **hard to change later**.
3. Follow Dell's current instructions for licenses and support. **Don't assume it needs a
   license file.**
4. Set strong, unique passwords and keep them in an approved vault. Set up
   [safe sign-in and emergency access](../security/authentication.md).
5. Check [encryption](../security/encryption.md). If keystore backup applies, **download and
   protect the current archive** before production use.

## 4. Check the Array and Network

1. Run the [health checks](../operations/health-checks.md), and fix every problem. **A
   failed or empty check doesn't mean healthy.**
2. Check both nodes, every appliance and every port against the design.
3. Check each storage network end to end, including switches, VLANs, packet sizes and
   redundant paths. Don't set up LACP or larger packets unless the **whole path** supports
   them.
4. Get approval before you test a path failure. Make sure the array isn't used by
   production, and agree when you'll stop the test.
5. Check the alerts, logs, time, support connection and [security
   settings](../security/hardening.md).

## 5. Connect the First Host

1. Use an approved test host and a **new volume with no data you need**.
2. Follow the [host](../operations/procedures.md#add-or-remove-a-host) and
   [volume](../operations/procedures.md#create-and-attach-a-volume) steps. Attach it only to
   the right host or host group.
3. Use the host and multipath guides. Match the disk's **WWN and size**. Check that it has
   the paths it should to **both nodes**, and that they all work.
4. **Never format or write to a disk just to test its connection.** If you need a write or
   performance test, use an approved plan, the new test volume and an approved tool. Have a
   second person check the disk.
5. Check the host and array logs, then test a restart if it's approved.

## 6. Set Up Protection

1. Agree how much data each app can afford to lose and how long it can be down.
2. Set up [snapshots and a separate backup](../operations/backup-restore.md). Then restore
   the **whole app** away from production, and check it.
3. Check how long the [Recycle Bin](../operations/backup-restore.md#recycle-bin) keeps
   items. **Don't rely on it as a backup.**
4. If you use replication, follow the [setup
   steps](../operations/procedures.md#set-up-replication). For asynchronous replication,
   run an approved [failover test](../operations/procedures.md#test-asynchronous-failover).
5. If you use Metro, use Dell's host and witness guides. Agree how to **block the other
   site** before anyone promotes one. Test failures only with an approved plan.

## Verify

- The model, version, names, addresses and cables match the approved design
- No health check failed or left anything out, and there are no unexplained alerts
- Hosts have the paths they should to **both nodes**, and can only reach the right storage
- Emergency access, alerts, support, backups and any replication have been tested
- Nobody used a production disk for a write test
- The owners have approved it for production

---

## See also

- [Powerstore — Procedures](../operations/procedures/)
- [Powerstore — Common Issues](../troubleshooting/common-issues/)
- [Powerstore — How It Works](../architecture/how-it-works/)
