---
tags:
  - architecture
  - srm
  - vmware
description: "What to agree before you build or change a Site Recovery Manager (SRM) setup, and how to prove it works."
---
# SRM — Design Standards

<div class="kb-summary">
What to agree before you build or change a Site Recovery Manager (SRM) setup, and how to prove it works.

*Applies to: VMware Live Site Recovery 9.0 (formerly SRM). Check the guide for your version.*
</div>

```d2
direction: down

s1: "Agree recovery targets with app owners" {shape: rectangle}
s2: "Choose replication and check versions" {shape: rectangle}
s3: "Design networks, keys and startup order" {shape: rectangle}
s4: "Plan who can test and run recoveries" {shape: rectangle}
s5: "Prove it with an approved safe test" {shape: rectangle}

s1 -> s2
s2 -> s3
s3 -> s4
s4 -> s5
```

This is general design advice. Product facts come from Broadcom's [Live Site Recovery 9.0 guide](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/live-recovery/live-recovery/live-site-recovery/vmware-live-site-recovery-installation-and-configuration.pdf). The names and
targets are examples, **not product limits or guarantees**.

## Agree the Recovery Targets

1. Ask each app owner how much data they can afford to lose (**RPO**) and how long the app
   can be down (**RTO**).
2. Check that the product, version, network and storage can meet those targets.
3. **Never promise zero data loss**, even with synchronous replication. A failure, a paused
   copy or a wrong choice during recovery can still lose data.
4. Measure the results. **A test is usually not as hard as a real outage.**

## Choose the Replication

| Question | Why it matters |
|---|---|
| Is it vSphere Replication or array-based? | vSphere Replication copies VMs. Array-based replication needs a storage adapter (SRA) |
| Does it use vSAN? | vSAN can't use array-based replication |
| Are all the versions compatible? | Check SRM, vCenter, ESXi, replication, the array and the SRA **together** |
| Which VMs share storage? | With array-based replication, VMs on the same datastore may be recovered together |

Use the [Interoperability Matrix](https://interopmatrix.vmware.com/Interoperability) and the
SRA vendor's guide. **Don't rely on minimum SRA versions from old pages.**

## Design Both Sites

- Check [networks, NSX and firewall rules](integrations.md#networks-and-nsx) at both sites.
  Don't assume that rules follow a VM
- Keep the connection between the sites private, and **don't use NAT**
- Use mappings in both directions, and placeholder datastores at **both sites**
- Check that [encryption keys](../security/encryption.md#encrypted-vms) are available if the
  protected site is down
- Plan for DNS, sign-in, time, backups and monitoring. Recovered apps may depend on them
- Check that the recovery site has enough capacity, even during busy times

## Design Recovery Plans

1. Start the services others depend on first, such as DNS, sign-in and databases.
2. Use what the app owners know to set startup order and delays. **There's no single delay
   that suits every app.**
3. Keep custom steps to a minimum. **A test can run them**, so follow the
   [custom step rules](../operations/procedures.md#add-custom-steps-to-a-recovery-plan).
4. Only use a message prompt when someone needs to decide something. It **pauses the plan**
   until someone responds.
5. Limit who can [run real recoveries](../security/access-control.md#assign-roles).
6. Don't use special characters in plan names. They can make IP changes fail.

Clear names help people choose the right plan under pressure. For example, `PG-DB-DC1-DC2`
could be a protection group and `RP-P1-DB-DC1-DC2` a recovery plan. **Always check the sites
and VMs too**, because the direction changes after reprotect.

## Prove That It Works

1. Agree how often to test with the app owners, using your company's rules.
2. Get approval, then follow every
   [safe test step](../operations/procedures.md#safe-recovery-test).
3. Record the data age, recovery time, failures, owners and due dates.
4. Make sure cleanup succeeds, then fix and retest each problem.
5. Review the design after changes to apps, networks, storage, keys or versions.

A real migration moves production. **Don't use one as a drill** unless the business has
approved it.

---

## See also

- [SRM — How It Works (VMware Platform)](../how-it-works/)
- [SRM — Deploy](../../deploy/)
