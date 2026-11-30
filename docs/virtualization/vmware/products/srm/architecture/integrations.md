---
tags:
  - architecture
  - srm
  - vmware
description: "How SRM works with storage adapters, vSphere Replication, vSAN, NSX, vCenter roles and custom scripts, with the safety checks for each."
---
# SRM — Integrations

<div class="kb-summary">
How Site Recovery Manager (SRM) works with storage arrays, vSphere Replication, NSX, vCenter roles, vSAN and custom scripts, and what to check before you rely on each one.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

```d2
direction: down

s1: "Check versions at both sites" {shape: rectangle}
s2: "Set up storage adapters or replication" {shape: rectangle}
s3: "Check network and firewall rules" {shape: rectangle}
s4: "Review every custom step" {shape: rectangle}
s5: "Run an approved safe test" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

Unless another guide is linked, the product details on this page come from Broadcom's
[Live Site Recovery 9.0 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf).

## Storage Replication Adapters

With array-based replication, SRM uses a **storage replication adapter (SRA)** from your
array vendor. You need the right SRA on the SRM servers at **both sites**. If you use more
than one type of array, install the SRA for each type at both sites.

!!! danger "Don't delete or recreate an account SRM may be using"
    Deleting an array account that SRM uses could cut off its access to the array. If the
    account already exists, find out what uses it before you change it.

Before you add or replace an SRA:

1. Make sure no recovery, test, cleanup or reprotect is running at either site.
2. Check that the SRA is certified for your SRM version, and read the vendor's SRA guide.
3. Make sure the array can take snapshots of the replicated devices.
4. Get the required array permissions from the vendor's guide. Don't give the account
   full administrator access just to make it work.

To add an SRA to the appliance:

1. Sign in to the SRM Appliance Management Interface as `admin`.
2. Select **Storage Replication Adapters**, then **New Adapter**.
3. Select **Upload**, choose the vendor's `.tar.gz` file, and wait for it to finish.
   Select **Close**, then check that the adapter is listed.
4. In the vSphere Client, open **Site Recovery** > **Open Site Recovery**. Select the site
   pair, then **View Details**.
5. On the **Site Pair** tab, go to **Configure** > **Array Based Replication** > **Storage
   Replication Adapters**. Select **Rescan Adapters**.
6. Do the same at the other site, then check that both sites show the expected adapter.

Use the array vendor's SRA guide for array settings, permissions, and how tests and
reprotect work on that array. These can differ between vendors and versions.

## vSphere Replication

vSphere Replication copies individual VMs and doesn't need an SRA. Use these pages:

- [Ports and traffic direction](../../vsphere-replication/architecture/ports.md#replication-traffic)
- [Procedures](../../vsphere-replication/operations/procedures.md)

## vSAN

The 9.0 guide says you can use vSphere Replication with vSAN, but **not array-based
replication**. Check that your SRM, vSphere Replication and vSAN versions work together in
the [Interoperability Matrix](https://interopmatrix.vmware.com/Interoperability).

## Networks and NSX

!!! danger "Don't assume firewall rules follow a VM to the other site"
    The 9.0 guide doesn't say that Distributed Firewall rules or group membership carry
    over. Without the right rules, recovered VMs could be **unprotected or cut off**.

Before you rely on a recovery plan:

1. Check the network mapping for **every** protected VM. Don't rely on matching names.
2. Use a test network that can't reach production. Don't assume a stretched network is
   isolated.
3. Compare the NSX groups, tags and firewall rules at both sites. Ask the network and
   security teams to confirm which rules will apply to the recovered VMs.
4. Agree who will change routing, DNS and IP addresses, and how to undo those changes.

The 9.0 guide's NSX section covers **NSX Data Center for vSphere** and its Universal
Logical Switches. It lists these limits:

- VM protection groups need **explicit network mapping** to stay on the same network.
- Automatic mapping only works for a **full recovery**. **Test failover must be done
  manually**.

Don't assume this section applies to NSX-T or newer NSX versions. Check the NSX and SRM
guides for yours.

## vCenter Roles

SRM adds roles to vCenter. Assign them at **both sites**, and give each group only the
access it needs:

| Role | What it allows |
|---|---|
| SRM Administrator | All SRM configuration and administration |
| SRM Protection Groups Administrator | Manage protection groups and set up VM protection |
| SRM Recovery Plans Administrator | Create, change and test recovery plans |
| SRM Recovery Administrator | Run **real recoveries** and tests |
| SRM Recovery Test Administrator | Test recovery plans |

A test can still change production through custom steps, so approve every test, even for
people who only have the test role. Check where each role applies before you select
**Propagate to Children**, because it also gives access to the objects below.

## Runbook Integration

!!! danger "A test can change production"
    Recovery plan tests can run custom steps. A script that changes DNS, turns off
    monitoring or sends webhooks could affect **live systems during a test**, even when
    the test VMs are on an isolated network.

Before you add a custom step or test a plan:

1. Read the [custom step rules](../operations/procedures.md#add-custom-steps-to-a-recovery-plan).
2. Check the plan's steps and every VM's steps before and after power-on.
3. A script must make no live changes unless it knows for certain that this is a real
   recovery. If it can't tell, it must do nothing. Check this away from production first.
4. Follow the [safe test steps](../operations/procedures.md#safe-recovery-test). If you're
   not sure what a step does, **don't start the test**.

Treat DNS updates, monitoring changes and notifications as **production changes**. Get
approval for them, and write down how to undo them.

See Broadcom's [custom steps guide](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/protection-and-recovery/9-1/about-vmware-live-site-recovery-installation-and-configuration/how-do-i-protect-my-environment/configuring-a-recovery-plan/creating-custom-recovery-steps.html) for how to create them.

## See also

- [SRM — How It Works (VMware Platform)](../how-it-works/)
- [SRM — Deploy](../../deploy/)
