---
tags:
  - troubleshooting
  - dr-operations
  - backup
  - known-issues
description: "Problems during a failover or DR test, and how to solve them: DNS, sign-in, IP addresses, load balancers, start order, storage and time."
---
# DR Operations — Failover Problems

<div class="kb-summary">
Problems that often appear during a failover or a DR test, with the cause and the solution. Most of them come from something that quietly depends on the main site.

*Applies to: all platforms*
</div>

```d2
direction: down

s: "The application doesn't work\nat the other site"
n: "Can you reach the server\nby IP address?" {shape: diamond}
nf: "Network: routes, firewall,\nVLAN, address"
d: "Does its name give\nthe new address?" {shape: diamond}
df: "DNS: record, cache, TTL"
a: "Can it sign in to\nthe domain and database?" {shape: diamond}
af: "Domain controller, time,\npasswords, start order"
q: "Look at the application log"

s -> n
n -> nf: "No"
n -> d: "Yes"
d -> df: "No"
d -> a: "Yes"
a -> af: "No"
a -> q: "Yes"
```

## Before you begin

- Decide with the incident lead whether you repair it here or stop.
- Write down each change. You need the list for the way back.
- **Don't start the old copy** to compare something. Two active copies can destroy data.

---

## Network and DNS

| Problem | Cause | Solution |
|---|---|---|
| Users still reach the old address | The old DNS answer is cached | Wait until the TTL ends, or clear the cache on important servers. Use shorter TTLs from now on |
| Names don't resolve at all | The servers ask DNS servers at the main site | Change the DNS servers in DHCP and on the servers, or in the recovery plan |
| A server has the right address but no connection | The gateway, VLAN or firewall rule doesn't exist here | Compare it with a working server in the same network |
| Two machines use the same address | The old machine still runs, or the test network isn't isolated | **Stop at once.** Find out which one is right before you go on |
| The application has a fixed address in its settings | It was never tested with a new address | Change it now, then use names instead |
| The load balancer doesn't answer | Its virtual address, certificate or server list wasn't prepared here | Check whether it sees the servers as healthy |

## Sign-in and time

| Problem | Cause | Solution |
|---|---|---|
| Nobody can sign in | There's no domain controller at this site, or it's still waiting for its partners | Check `dcdiag` and `repadmin /replsum`. Keep a running domain controller at **each** site |
| Kerberos errors | The clocks differ by more than five minutes | Correct the time source first, then the rest |
| The administrators' password safe isn't available | It only runs at the main site | Use the offline emergency accounts |

## Start order and applications

| Problem | Cause | Solution |
|---|---|---|
| Services fail after the start | They started before their database | Start in this order: DNS and domain, database, middleware, application. Add checks between the steps |
| The application shows old data | Replication was behind, or the test uses an old copy | Compare the newest record with the time of the failover. Tell the data owner |
| A test system sends real mail or orders | The test network can reach the outside | Disconnect it. Block outgoing traffic before the next test |

## Storage

| Problem | Cause | Solution |
|---|---|---|
| The volume isn't visible | It isn't mapped to these hosts, or it's still the read-only target | Check its state in the storage system. Don't break replication outside the [runbook](../runbooks/failover/index.md) |
| A Linux filesystem is read-only | Linux found errors and protected it, or the volume itself is still read-only | See below |
| The database wants to recover | The copy looks like after a power failure. That's normal | Let it finish. Don't interrupt it |

!!! danger "Don't force a filesystem to be writable"
    `mount -o remount,rw` on a damaged filesystem can make the damage worse. First check whether the **volume** is still a read-only replica. If it's writable, take a snapshot, unmount the filesystem, and check it without changes: `fsck -n <device>` for ext4, `xfs_repair -n <device>` for XFS. On Windows, `chkdsk <drive>:` without options only reads. Repair only after that, and only with a copy.

## See also

- [Failover](../runbooks/failover/index.md)
- [Backup Failures](backup-failures/index.md)
- [VMware SRM — Known Issues](../../../virtualization/vmware/products/srm/troubleshooting/known-issues.md)
