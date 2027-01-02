---
tags:
  - architecture
  - dell
description: "Plan a Dell Unity XT: dynamic or traditional pool, RAID, how much space to keep free, FAST Cache, data reduction, names and a handover checklist."
---
# Unity — Standards

<div class="kb-summary">
Which pool type, how much space to keep free, names, and a checklist for the handover.

*Applies to: Unity XT, OE 5.5*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "Only flash drives?" {shape: diamond}
a: "Dynamic pool\nData reduction on"
b: "Hybrid pool:\nflash + disks"
c: "At least 10% flash\nFAST Cache helps"
q -> a: "yes"
q -> b: "no"
b -> c
```
!!! warning "Think before you buy a new one"
    The all-flash models aren't sold any more. Planning something new? Look at [PowerStore](../../powerstore/index.md) first. Dates: [Unity](../index.md).

**Where this comes from:** the `uemcli` commands were checked with Dell's command guide for 5.5.5. The numbers come from Dell's best-practice guides, read as search excerpts.

## Pools

| | Dynamic | Traditional |
|---|---|---|
| Spare drives | space on **all** drives | whole drives that wait |
| Repair after a failure | usually much faster | slower |
| Make it bigger | often one drive at a time | a whole RAID group at a time |
| Use it for | the normal choice | older systems and special cases |

**RAID in a traditional pool:** RAID 5 for flash and SAS, RAID 6 for the large, slow NL-SAS drives. Better 4+2 or 6+2 than 14+2.

**In an all-flash pool**, use one drive size only.

## Keep Space Free

| Free in the pool | What happens |
|---|---|
| less than 30 % | Unity warns by default |
| less than 10 % | less than Dell recommends. Act now |
| **less than 5 %** | Unity makes **snapshots and replication invalid**. You lose your way back |

With thin LUNs you can promise more than you have. So watch the space that's really used **and** how fast it grows.

## Data Reduction

- Needs thin LUNs or thin file systems
- In a hybrid pool: only Unity XT from OE 5.2, and at least 10 % of the pool must be flash
- Processor near 70 % or higher? Don't switch it on for more
- Writes smaller than 8 KB? Then it isn't useful

## FAST Cache

Only for **hybrid** pools, and only with *SAS Flash 2* drives, in pairs. It helps with many small, random reads. It doesn't help with backups. Dell advises putting flash **in the pool** first.

## Names

| Object | Example |
|---|---|
| LUN | `prod-oracle-lun01` |
| Pool | `pool-flash`, `pool-capacity` |
| NAS server | `nas-prod-01` |
| File system | `fs-oracle-prod` |
| Snapshot schedule | `sched-prod-lun01-daily` |
| Host | exactly as in DNS: `esxi-prod-04` |

The pattern doesn't matter much. **One** pattern everywhere does.

## Checklist Before You Hand It Over

**System**

- [ ] Both storage processors are healthy: `uemcli /env/sp show`
- [ ] Health check is clean: `uemcli /sys/general healthcheck`
- [ ] Two time servers: `uemcli <switches> /net/ntp/server show`
- [ ] Logs go to another server: `uemcli <switches> /sys/rlog show`, and a test message arrived
- [ ] Mail alarms, and a test mail arrived
- [ ] Dell gets the calls for help (SupportAssist)

**Security**

- [ ] Default password changed, and saved in the password safe
- [ ] Sign-in with AD or LDAP works, and a local emergency account too
- [ ] Encryption (D@RE): it must be there **from the start**. Key backup saved outside the array. See [Encryption](../security/encryption.md)

**Data**

- [ ] Every server sees its LUNs through both storage processors. Pull one path as a test
- [ ] Snapshots run, and you restored a file from one
- [ ] Replication runs, and you tested a failover
- [ ] Alarm for free space in each pool

## See also

- [Unity — How It Works](how-it-works.md)
- [Unity — Integrations](integrations.md)
- [Unity — Deploy](../deploy/index.md)
