---
tags:
  - reference
  - vmware
description: "Where the ESXi and vCenter logs are, what each one tells you, and how to search and collect them."
---
# Logs Quick Reference

<div class="kb-summary">
Which log to open, how to search it, and how to collect logs for support.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "When did it happen?\nConvert to UTC"
b: "Where is the problem?" {shape: diamond}
v: "vCenter:\n/var/log/vmware"
h: "Host:\n/var/run/log"
g: "One VM:\nvmware.log"

a -> b
b -> v
b -> h
b -> g
```

**Logs use UTC time.** Convert it before you compare it with what users say.

## ESXi

They are in `/var/run/log`:

| Log | Look here for |
|---|---|
| `vmkernel.log` | Storage, network and hardware |
| `vobd.log` | Short list of important events, such as lost paths |
| `hostd.log` | The host, and starting or changing VMs |
| `vpxa.log` | The link to vCenter |
| `fdm.log` | HA |
| `auth.log` | Logins |
| `shell.log` | Commands that people typed |

For one VM, open `vmware.log` in the folder of that VM.

```bash
grep -iE "error|fail|lost" /var/run/log/vmkernel.log | tail -50
```

**On some hosts, the logs are lost after a restart.** Send them to a log server.

## vCenter

They are in `/var/log/vmware`:

| Folder | Look here for |
|---|---|
| `vpxd/` | vCenter itself: tasks, hosts, migrations |
| `sso/` | Logins |
| `vmware-updatemgr/`, or `updatemgr/` | Host updates |
| `vsphere-ui/` | The vSphere Client |
| `applmgmt/` | Backup, updates and the page on port 5480 |

## Find the cause

1. Write down the time of the problem, and convert it to UTC.
2. Look at the **minutes before** it.
3. Find the **first** error. Later ones often just follow from it.
4. Compare with another host that works. Many errors are always there and harmless.

## Collect logs for support

!!! danger "Logs can contain secrets"
    Read the [rules for sharing](escalation-checklist.md) first. Only use the vendor's own secure upload.

| | How |
|---|---|
| **vCenter** | vSphere Client: right-click vCenter → **Export System Logs**. Or port 5480 → **Actions → Create Support Bundle**. Or `vc-support -l` ([KB 330178](https://knowledge.broadcom.com/external/article/330178)) |
| **Host** | vSphere Client: right-click the host → **Export System Logs** |
| **Host, over SSH** | `vm-support -w /vmfs/volumes/<datastore>`. Copy the file away, then delete it |

Do it soon. Old logs are overwritten.

## See also

- [Evidence collection](../../operations/runbooks/evidence-collection.md)
- [Escalation checklist](escalation-checklist.md)
