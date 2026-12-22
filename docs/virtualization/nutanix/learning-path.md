---
tags:
  - nutanix
  - learning-path
  - getting-started
description: "Learn Nutanix step by step: what to read, what to practise on a test cluster, and how to check that you're ready for the next step."
---
# Nutanix — Learning Path

<div class="kb-summary">
Five steps from first concepts to solving hard problems. Each step has something to practise, because reading alone isn't enough.

*Applies to: AOS 7.x · AHV 10.x and 11.x*
</div>

---

```d2
direction: right

a: "1. Understand"
b: "2. Operate"
c: "3. Secure"
d: "4. Troubleshoot"
e: "5. Design"

a -> b -> c -> d -> e
```

**Practise safely:** use a test cluster, never production. Nutanix also offers online test drives and a free Community Edition for your own hardware.

---

## Step 1: understand it

1. [How It Works](../architecture/how-it-works/): the Controller VM, and what happens on a write and a read
2. [Design Standards](../architecture/design-standards/): copies of data, node counts, usable space
3. [Deploy](../deploy/): read it even if you never build one

**Practise:** find the CVMs, hosts, storage pool and containers of a cluster in Prism.

**You're ready when you can explain:** why VMs keep running when one CVM stops, and why you must not stop a second one.

---

## Step 2: operate it

4. [Health Checks](../operations/health-checks/): the most important page for daily work
5. [CLI Reference](../operations/cli-reference/): try the commands marked safe
6. [Procedures](../operations/procedures/): maintenance, upgrades, nodes and disks
7. [Backup & Restore](../operations/backup-restore/): recovery points, policies, recovery plans

**Practise:** create a VM, move it, clone it from a recovery point, and put a host in and out of maintenance mode.

**You're ready when you can say:** whether a cluster can lose a node right now, and how you know.

---

## Step 3: secure it

8. [Authentication](../security/authentication/)
9. [Access Control](../security/access-control/)
10. [Hardening](../security/hardening/)
11. [Encryption](../security/encryption/): read the warnings before you try it

**Practise:** give a test user rights on the VMs of one category only, and check that other VMs aren't available.

**You're ready when you can name:** three ways to lock yourself out, and how to get back in.

---

## Step 4: troubleshoot it

12. [Common Issues](../troubleshooting/common-issues/)
13. [Diagnostics](../troubleshooting/diagnostics/)
14. [Alerts and KB Articles](../troubleshooting/known-issues/)
15. [Escalation](../troubleshooting/escalation/)

**Practise:** turn off a host of the test cluster. Follow the alerts, the restart of the VMs and the rebuild. Then collect the logs of that hour.

**You're ready when you can decide:** in a few minutes, whether to open a priority 1 case.

---

## Step 5: design it

16. [Internals](../internals/): metadata, Curator, rebuilds
17. [Integrations](../architecture/integrations/) and [Ports](../architecture/ports/)
18. [Release Notes](../release-notes/): support dates and upgrade planning

**Practise:** size a cluster for a given number of VMs. It must still run everything after it loses a node, and have room to rebuild.

---

## More sources

- [Nutanix Cloud Bible](https://www.nutanixbible.com/): how it all works, in depth
- [Nutanix portal](https://portal.nutanix.com/): official guides, KB articles, compatibility lists
- [Nutanix University](https://www.nutanix.com/university): courses
- [Nutanix community](https://next.nutanix.com/): questions and answers

---

## See also

- [Nutanix — How It Works](../architecture/how-it-works/)
- [Nutanix — Health Checks](../operations/health-checks/)
