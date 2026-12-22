---
tags:
  - nutanix
  - operations
  - backup
  - disaster-recovery
description: "Back up and restore Nutanix VMs: recovery points, protection policies and recovery plans, test failovers, older protection domains, backup products, and Prism Central."
---
# Nutanix — Backup & Restore

<div class="kb-summary">
Protect VMs on a Nutanix cluster, copy them to a second site, restore them, and test that it works.

*Applies to: AOS 7.x · Prism Central pc.7.x*
</div>

---

## Before you begin

!!! danger "A snapshot on the same cluster isn't a backup"
    If the cluster is lost, its snapshots are lost too. Keep at least one copy on **other storage**, with separate administrator accounts, and make one copy immutable.

| Method | Protects against | Doesn't protect against |
|---|---|---|
| Recovery points on the same cluster | Mistakes, a bad update | Losing the cluster |
| Replication to a second cluster | Losing a site | A stolen administrator account that can reach both |
| Backup product with its own storage | All of these, when set up well | Untested restores |

```d2
direction: right

vm: "VMs"
rp: "Recovery points\non the cluster"
dr: "Second Nutanix\ncluster"
bk: "Backup storage\nother accounts"
im: "Immutable\ncopy"

vm -> rp: "minutes to hours"
rp -> dr: "protection policy"
vm -> bk: "backup product"
bk -> im
```

**Consistency:** a normal recovery point is **crash-consistent**, as if the power went off. For databases, use **application-consistent** ones, which need Nutanix Guest Tools in the VM, or the database's own backup.

---

## Protect VMs with a policy

Prism Central has two parts: a **protection policy** makes and copies recovery points, and a **recovery plan** starts VMs at the other site.

| Type | Data loss at most | Needs |
|---|---|---|
| Asynchronous | 1 hour or more | — |
| NearSync | 1 to 15 minutes | NCI Ultimate, or Pro with the Advanced Replication add-on |
| Synchronous | None | The same license, and a fast link |

**Before you start:** both sites run supported, compatible versions, the [replication ports](../../architecture/ports/) are open in both directions, and the second cluster has enough space and memory.

**Create the policy:**

1. In Prism Central, go to **Infrastructure → Data Protection → Protection Policies → Create Protection Policy**.
2. Choose the primary and recovery locations and clusters. You can add up to three recovery clusters.
3. Set the replication schedule and how many recovery points to keep at each site.
4. Add the **categories** to protect. Every VM with that category is then protected, including new ones.
5. Choose **Create Policy**.

**Check:** open a protected VM and look at its **Recovery Points** tab. A VM without the category isn't protected, and nothing warns you.

---

## Create and test a recovery plan

1. Go to **Data Protection → Recovery Plans** and create a plan.
2. Choose the primary and recovery locations.
3. Add the VMs in groups, in the order they must start: domain controllers and DNS, then databases, then applications.
4. Connect each network to one at the other site. Choose a **separate test network** that can't reach production.
5. Run **Validate** after every change.

### Test it

A test doesn't touch production. It makes copies of the VMs, with names that start with `Nutanix-Test-`.

1. Select the plan, then **Actions → Test**.
2. Check that the VMs start, that applications work, and note how long it took.
3. Choose **Actions → Clean Up test Entities**. Don't delete the copies by hand. You can't use the plan for anything else before the cleanup.

Don't delete categories while a test runs. Test at least twice a year, and after big changes.

---

## Fail over

| | Planned | Unplanned |
|---|---|---|
| When | Both sites work: maintenance, a move | The primary site is lost |
| Where you start it | At the recovery site | At the recovery site |
| Data loss | None, because the last changes are copied first | Everything after the last recovery point |

1. Make the decision with the application owners. **For an unplanned failover, make sure the primary site is really down.** Otherwise the same VMs can run at both sites.
2. In Prism Central at the recovery site, select the plan, then **Actions → Failover**.
3. Choose **Planned** or **Unplanned**. For an unplanned failover, use the latest recovery point, or an earlier one if the newest data is damaged or encrypted.
4. Check the clusters, choose **Failover**, and type `Failover` to confirm.
5. Follow the tasks, then test the applications and DNS.

**Live Migrate Entities** only works for VMs with synchronous replication.

**Going back:** when the primary site works again, wait until replication has caught up, then do a **planned** failover in the other direction.

---

## Restore one VM

In Prism Central, go to **Compute → VMs**, open the VM, choose **Recovery Points**, and select one.

| Action | Result |
|---|---|
| **Clone** | A new VM next to the original. **Use this one first** |
| **Revert** | The VM's current data is **replaced**. The VM is off afterwards |

After a clone, start it without a network connection, check the data, and copy what you need. It has the same name and address inside as the original.

**Only one file?** With Self Service Restore from Nutanix Guest Tools, you can connect a snapshot's disk to the VM and copy the file. Most backup products can restore files too.

---

## Older method: protection domains

Protection domains live in Prism Element. For new setups, use policies in Prism Central.

```bash
# See what's there
ncli protection-domain list
ncli protection-domain ls-schedules name=<domain>
ncli protection-domain list-snapshots name=<domain>
ncli protection-domain list-replication-status

# Create one, add VMs, and take a snapshot now
ncli protection-domain create name=<domain>
ncli protection-domain protect name=<domain> vm-names=<vm1>,<vm2>
ncli protection-domain add-one-time-snapshot name=<domain> remote-sites=<site> retention-time=<seconds>
```

**Restore a VM next to the original**, in another folder and with another name:

```bash
ncli protection-domain restore-snapshot name=<domain> snap-id=<id> vm-names=<vm> path-prefix=/restore vm-name-prefix=restored-
```

!!! danger "Commands that move or replace production"
    - `migrate` is a planned failover: it **shuts down the VMs here** and starts the domain at the other site.
    - `activate` is for a lost site. If the first site still runs, the VMs become active **twice**.
    - `rollback-pd` replaces all VMs of the domain with an old version.

**Move to policies:** Prism Central can convert protection domains with **Protection Policies → Migrate Protection Domains**. You need AOS 7.6 and pc.7.6. A command-line tool works from AOS 7.3 and pc.7.5. **Existing snapshots don't move along**, so keep the old ones until the new policy has enough recovery points. Domains with more than one schedule, or more than two remote sites, can't be converted.

---

## Backup products

See [Integrations](../../architecture/integrations/) for the list and how they connect. For each one:

- Check the support list before you upgrade AOS or Prism Central.
- Use a separate account for the backup software, not `admin`.
- Keep the backup server and its database off the cluster it protects, or protect them elsewhere.
- Look for old snapshots that failed jobs left behind. They use space.

---

## Back up Prism Central

Clusters and VMs keep running without Prism Central, but policies, plans, roles and categories live there.

In Prism Central, go to **Settings → General → Prism Central Backups**.

| Type | Goes to | Restore to |
|---|---|---|
| **Continuous** | Up to three registered clusters, every 30 minutes | The latest state only |
| **Point in time** | One S3-compatible bucket, every 1 to 24 hours | Any point of the last 30 days |

Use both if you can. Nutanix gives two hours as the restore time. Don't rely on a snapshot of the Prism Central VM.

Also keep a list outside the cluster: IP addresses, versions, network settings, [encryption key backups](../../security/encryption/), and the support contract number.

---

## Verify

- [ ] Every important VM has the right category and a recent recovery point.
- [ ] Replication isn't behind.
- [ ] Last test restore: less than a month ago.
- [ ] Last test failover: less than six months ago, with the time it took.
- [ ] Prism Central backup shows a recent time.

---

## Sources

- [Create a protection policy](https://portal.nutanix.com/page/documents/details?targetId=Disaster-Recovery-DRaaS-Guide-vpc_7_6:ecd-ecdr-create-asynchronous-protectionpolicy-pc-t.html)
- [Test a recovery plan](https://portal.nutanix.com/page/documents/details?targetId=Disaster-Recovery-DRaaS-Guide-vpc_7_6:ecd-ecdr-testfailover-recoveryplan-pc-t.html) and [clean up](https://portal.nutanix.com/page/documents/details?targetId=Disaster-Recovery-DRaaS-Guide-vpc_7_6:ecd-ecdr-cleantestvm-pc-t.html)
- [Planned failover](https://portal.nutanix.com/page/documents/details?targetId=Disaster-Recovery-DRaaS-Guide-vpc_7_6:ecd-ecdr-plannedfailover-recoveryplan-pc-t.html) and [unplanned failover](https://portal.nutanix.com/page/documents/details?targetId=Disaster-Recovery-DRaaS-Guide-vpc_7_6:ecd-ecdr-unplannedfailover-recoveryplan-pc-t.html)
- [Recovery point actions](https://portal.nutanix.com/page/documents/details?targetId=Disaster-Recovery-DRaaS-Guide-vpc_7_6:ecd-ecdr-recoverypoints-ui-pc-r.html)
- [Convert protection domains](https://portal.nutanix.com/page/documents/details?targetId=Disaster-Recovery-DRaaS-Guide-vpc_7_6:ecd-ecdr-migrate-protectiondomaintoprotectionpolicy-ui-pc-t.html)
- [Prism Central backup](https://portal.nutanix.com/page/documents/details?targetId=Prism-Central-Guide:mul-cluster-pcdr-introduction-pc-c.html)

## See also

- [Nutanix — Procedures](../procedures/)
- [Nutanix — Integrations](../../architecture/integrations/)
