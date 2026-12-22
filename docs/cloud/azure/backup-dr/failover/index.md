---
tags:
  - azure
  - disaster-recovery
description: "Azure Site Recovery failover: decide, test without disturbing anybody, planned move, emergency, choose the right recovery point, commit, and check."
---
# Failover

<div class="kb-summary">
Failover means: the servers start in the second region. First practise it with a test, so that it works in an emergency.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

p: "Problem"
q: "Longer than\nallowed?"
f: "Failover"
c: "Check"
k: "Commit"
r: "Re-protect"

p -> q
q -> f: "yes, person decides"
f -> c -> k -> r
```

## Test

A test starts copies in a **separate** network. The real servers and the replication keep running.

1. Create a test network with no connection to the real one.
2. The vault → **Recovery Plans** → the plan → **Test failover** → choose point and test network.
3. Check: do the servers start? In the right order? Can you sign in? Does the application work?
4. Write down how long it took. That's your real RTO, without the time for deciding.
5. **Cleanup test failover**. Write a note about the result. Until you clean up, the test servers cost money.

## Should we do it?

Decide this **before** an emergency, and write it down:

| Question | Example |
|---|---|
| Who may decide? | Head of IT, or their deputy |
| How long do we wait? | One hour without news from Microsoft |
| How much data may be lost? | 15 minutes |

A failover has a price: some data is lost, and [going back](../failback/index.md) is work. If the problem is solved in 20 minutes, waiting is often better. Look first: **Service Health** in the portal, and [Azure status](https://azure.status.microsoft/).

Is only **your application** broken? Then the copy is broken too. Restore a backup or an older point.

## Planned: nothing is lost

For example, because a region is to be left, or for a real exercise:

1. Tell the users, stop the applications.
2. The VM or the plan → **Failover** → point **Latest processed** → **Shut down machine before beginning failover**.
3. Site Recovery stops the server, copies the rest, and starts it there.

## Emergency

1. The person who may decide says yes. Write down the time.
2. The vault → **Recovery Plans** → **Failover**.
3. Choose the point:

| Point | Data | Time |
|---|---|---|
| **Latest** | Least loss | Slower: everything received is processed first |
| **Latest processed** | A little more loss | Fast |
| **Latest app-consistent** | More loss | Database starts cleanly |
| **Custom** | You choose | For example before the damage, with ransomware |

4. Leave "Shut down machine" selected. If the region doesn't answer, it goes on anyway.
5. Do what the plan doesn't do: DNS, firewall, certificates, partners who only allow certain addresses.

!!! danger "Never let both run"
    If the first region comes back, the old servers can start again. Then two servers with the same name write to different databases. Make sure that the old ones stay off.

## Check

- Do names point to the new addresses?
- Can users sign in?
- How old is the newest entry in the database? Tell the owner.
- Do jobs, mail and interfaces work?
- **Is backup running** for the new servers? They're new to the vault.
- Is monitoring running?

## Commit

Is everything right? Then **Commit**. After that, you can't choose another point any more. If the application has errors, first try **Change recovery point**.

Then turn on **Re-protect** as soon as the first region works. Until then, you have **no** copy.

## Common problems

| Problem | Cause | Solution |
|---|---|---|
| Server isn't created | Quota or size | Other size under **Compute**, or ask for quota |
| Server starts, but isn't reachable | No security group, no route, no address | Settings under **Network** |
| Windows starts, but RDP doesn't work | Firewall in the server | [Serial Console](../../compute/serial-console/index.md) |
| Sign-in doesn't work | No domain controller there | Must be in group 1 of the plan |
| Test cleanup fails | Somebody changed or locked something in the test network | Remove it by hand, then clean up again |

## Sources

- [Test failover](https://learn.microsoft.com/azure/site-recovery/azure-to-azure-tutorial-dr-drill)
- [Failover](https://learn.microsoft.com/azure/site-recovery/azure-to-azure-tutorial-failover-failback)
- [Recovery points](https://learn.microsoft.com/azure/site-recovery/site-recovery-failover)

## See also

- [Failback](../failback/index.md)
- [Azure Site Recovery](../azure-site-recovery/index.md)
