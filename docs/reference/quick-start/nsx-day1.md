---
tags:
  - vmware
  - nsx
  - quick-start
description: "Your first hour with an NSX environment that you take over: version, health, routing, firewall and backups, using read-only checks."
---
# NSX Day 1 — New Environment Checklist

<div class="kb-summary">
Your first hour with an NSX that you take over: what is it, is it healthy, and what does the firewall really do?

*Applies to: NSX 4.2 · NSX 9.x*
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

**In the first hour, only look.** A small change in NSX can cut off many VMs at once.

## Before you begin

- **Access:** your own account with the *Auditor* role. It can read everything, and change nothing
- **CA file:** the CA certificate that signed the NSX Manager's certificate
- **People:** who looked after it before? Which changes are planned?

## 1. What Is It?

| Question | Where |
|---|---|
| Version, and how many managers? | **System → Appliances**. Three is normal in production |
| Which hosts and Edge nodes? | **System → Fabric** |
| Which gateways? | **Networking → Tier-0 Gateways** and **Tier-1 Gateways** |
| Which networks? | **Networking → Segments** |
| Is it part of VCF? | Ask. In VCF, updates and passwords go through VCF, not by hand |

Is the version [still supported](../../virtualization/vmware/products/nsx/operations/install-upgrade.md)?

## 2. Is It Healthy?

Run the [NSX health check](../../virtualization/vmware/products/nsx/operations/health-checks.md). It looks at the managers, nodes, alarms, BGP, certificates and backups. Write down everything that it shows, **also the old problems**.

An empty answer doesn't mean "healthy". Check that you can see any nodes and backups at all.

## 3. Who Uses It?

**The firewall is the most important part.** Open **Security → Distributed Firewall**:

- What does the **last rule** do? If it allows everything, the rules above it may protect less than people think
- Which VMs are on the **exclusion list**? The firewall doesn't protect them
- Which rules have no name, no owner or no hits?

Then the way out: does the Tier-0 gateway use BGP or static routes? Who looks after the router on the other side?

## 4. Could You Get It Back?

- When was the last good backup? Is it on **another** system?
- Do you have the **passphrase** of the backup? Without it, the backup is worthless
- When do the certificates end?

More: [NSX backup and restore](../../virtualization/vmware/products/nsx/operations/backup-restore.md).

## 5. Write It Down

| What | Why |
|---|---|
| Managers, their shared address, version | You need them for every support case |
| Edge nodes, and on which hosts they run | Two Edge nodes on one host fail together |
| BGP neighbors, with a contact | The other side belongs to another team |
| Where the `admin` password and the passphrase are | Password store |
| Every open alarm, with a ticket | So that nobody is surprised later |

## Verify

- You can say which apps stop if the Edge nodes stop
- You know what the last firewall rule does
- Each problem from step 2 has a ticket

## See also

- [NSX procedures](../../virtualization/vmware/products/nsx/operations/procedures.md)
- [Network map](../interaction-map/network.md)
- [vSphere Day 1](vsphere-day1.md)
