---
tags:
  - troubleshooting
  - vcenter
  - vmware
  - vsphere-8
description: "Common vCenter problems and how to fix them: it does not start, expired certificates, hosts not responding, sign-in and updates."
---
# vCenter Troubleshooting — Common Issues

<div class="kb-summary">
vCenter is down, or something in it is red. The usual reasons, and what to do.

*Applies to: vCenter 9.x and vCenter 8.0 U3*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "vCenter opens?" {shape: diamond}
a: "Disk full?\nCertificate expired?\nService stopped?"
b: "Look for your\nproblem below"
q -> a: "no"
q -> b: "yes"
```
## Before you begin

- **The VMs go on running** without vCenter. HA works too. So take the time to look first
- **Access:** SSH to vCenter as root, then type `shell`
- **Before you change something:** a good [backup](../operations/backup-restore.md). With Linked Mode, switch off **all** linked vCenters before you make a snapshot

## vCenter Doesn't Open

*503*, *no healthy upstream*, or nothing at all. Check these three, in this order.

**1. Is a disk full?**

```bash
df -h
# What is large? This only reads
du -a /storage/log | sort -n -r | head -20
```

Full? **Don't just delete.** The wrong file can stop vCenter for good. Read [KB 313077](https://knowledge.broadcom.com/external/article/313077).

**2. Did a certificate expire?**

```bash
for store in $(/usr/lib/vmware-vmafd/bin/vecs-cli store list | grep -v TRUSTED_ROOT_CRLS); do
  echo "Store: $store"
  /usr/lib/vmware-vmafd/bin/vecs-cli entry list --store $store --text | grep -iE "Alias|Not After"
done
```

A date is in the past? See [Certificates](#certificates-expired).

**3. Is a service stopped?**

```bash
service-control --status --all
tail -100 /var/log/vmware/vpxd/vpxd.log
```

Disk and certificates are good? Then start the services. It takes 10 minutes or more:

```bash
service-control --stop --all
service-control --start --all
```

Is it still down? [Get help](escalation.md), or [restore the backup](../operations/backup-restore.md).

## Certificates Expired

Broadcom recommends its tool **vCert**. The old `certificate-manager` has known problems with version 8 ([KB 385107](https://knowledge.broadcom.com/external/article/385107)).

1. Backup or snapshot, see above.
2. Load vCert from the KB to vCenter, and start it.
3. Option **1** shows what expired.
4. One certificate: option **3**. Several: option **6**.
5. Does your company use its **own** certificates? Option 6 replaces them with those of vCenter. Ask first.

- **The sign-in certificate (STS) also expires.** See it under **Administration → Certificates → Certificate Management**. Renew it when less than 6 months are left ([KB 318968](https://knowledge.broadcom.com/external/article/318968))
- **From 8.0 U3h and 9.0.2 on,** vCenter can renew its own web certificate, 5 days before the end. `vpxd.certmgmt.mode` must be `vmca`
- Afterwards, backup, monitoring and NSX may have to **trust the new certificate**

## Host Is Not Responding

Hosts send a sign of life every 10 seconds, over **UDP 902**. After 60 seconds without one, vCenter shows *Not responding*. The VMs usually go on running.

| You see | Often the reason |
|---|---|
| It comes back, and goes again after 60 seconds | a firewall blocks UDP 902 from the host to vCenter |
| It stays away, and SSH works | `hostd` or `vpxa` hangs |
| It stays away, and doesn't answer | host or network is down |
| *Disconnected* | somebody did it by hand, or the password or certificate changed |

Do the packets arrive? On vCenter:

```bash
tcpdump src <host-address> and udp port 902 -nn
```

Something must come within 10 seconds. `nc -u` **doesn't** help: it always says that it works. Next: [ESXi — Diagnostics](../../esxi/troubleshooting/diagnostics.md#5-not-connected-to-vcenter). Source: [KB 323612](https://knowledge.broadcom.com/external/article/323612).

## Nobody Can Sign In

1. Does `administrator@vsphere.local` work? Then it's the connection to your directory: DNS, time, its password or its certificate.
2. It doesn't work either? Check the time (`date`), and the [certificates](#certificates-expired).
3. Read the log: `tail -100 /var/log/vmware/sso/vmware-identity-sts.log`

**Password lost, or account locked?** Another admin can unlock it: **Administration → Users and Groups**. There's nobody else? [KB 326186](https://knowledge.broadcom.com/external/article/326186) shows how to set a new one.

## Port 5480 Doesn't Open

```bash
service-control --status applmgmt
service-control --start applmgmt
```

## "No Management Network Redundancy"

HA wants two ways for the management network. Add a **second network card** to that switch. You don't need a second vmk.

Already done? Right-click the host → **Reconfigure for vSphere HA** ([KB 317612](https://knowledge.broadcom.com/external/article/317612)).

## Update Failed

- **Failed in the check, before it began?** Nothing changed. Read the message. Often a disk is too full
- **Failed in the middle?** Don't restart, and don't try again. Save `/var/log/vmware/applmgmt/`, and [open a case](escalation.md). Or go back to the backup
- **Moved to a new version, and it failed?** The old vCenter still exists. Switch the new one off, then the old one on. Never both at once

## Too Many Alarms

Only acknowledge an alarm when somebody looked at it, one by one. This shows all that are open:

```powershell
Get-VMHost | Where-Object { $_.ExtensionData.TriggeredAlarmState } | Select-Object Name
Get-VIEvent -Start (Get-Date).AddHours(-24) -Types Error | Select-Object CreatedTime, FullFormattedMessage
```

An alarm comes every day for nothing? Change its limit, and write down why. **Don't** switch off the SSH alarm.

## Verify resolution

- You can sign in, and all hosts are *Connected*
- `service-control --status --all`: nothing important is stopped
- The next backup works

## See also

- [vCenter — Diagnostics](diagnostics.md)
- [vCenter — Escalation](escalation.md)
- [vCenter Down, step by step](../../../topics/scenarios/vcenter-down.md)
