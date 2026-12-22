---
tags:
  - dr
description: "Daily infrastructure checks: alerts, backups, replication, disk space and certificates, with commands, what to look for, and when to raise an incident."
---
# Daily Infrastructure Health Checks

<div class="kb-summary">
A short morning routine. It doesn't look at everything. It confirms that the most important systems work, and that you could recover them today.

*Applies to: any environment. The commands are for Linux with systemd*
</div>

---

## The routine

| Check | Question | Typical limit |
|---|---|---|
| **Alerts** | Is anything open, silenced or acknowledged but not solved? | None without an owner |
| **Backups** | Did a job fail? **Is any system missing?** | Newest backup under 24 hours old |
| **Replication** | How far behind is the other site? | Well below the agreed data loss |
| **Disk space** | What's above 80%, and how fast does it grow? | 80% warning, 90% act today |
| **Services** | Is everything important up? | |
| **Changes** | What changed since yesterday? | |
| **Certificates** | What expires in the next 30 days? | 30 days. For very short-lived ones, check that automatic renewal works |

The limits are examples. Use the ones that you agreed.

---

## Commands

```bash
# Filesystems above 80%
df -hP -x tmpfs -x devtmpfs | awk 'NR==1 || $5+0 > 80'

# Failed services
systemctl --failed

# Errors since yesterday, most frequent programs first
journalctl -p err --since yesterday -o short | awk '{print $5}' | sed 's/\[.*//' | sort | uniq -c | sort -rn | head

# When does a certificate expire?
openssl s_client -connect <host>:443 -servername <host> </dev/null 2>/dev/null | openssl x509 -noout -enddate
```

If you type the same commands on ten servers each morning, let the monitoring do it.

---

## What alerts don't show

- A value that's still fine but gets worse each day
- A job that didn't run at all, so it couldn't fail either
- A backup that succeeded but is much smaller than usual
- An alert that somebody silenced last month

---

## What to do with a finding

```d2
direction: down

f: "You found something"
u: "Are users affected,\nor could data be lost?" {shape: diamond}
i: "Raise an incident now"
h: "Will it become serious\nwithin hours?" {shape: diamond}
c: "Tell the person on call now"
t: "Create a ticket with owner and date"

f -> u
u -> i: "Yes"
u -> h: "No"
h -> c: "Yes, or not sure"
h -> t: "No"
```

Write one line even when everything is fine: date, name, "all checked". At a handover, go through open points together.

## See also

- [Follow-Up](../follow-up/index.md)
- [Backup Validation](../../backup-validation/index.md)
- [Service Availability](../../service-availability/index.md)
