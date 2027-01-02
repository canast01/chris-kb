---
tags:
  - troubleshooting
  - vcenter
  - vmware
  - vsphere-8
search:
  boost: 1.5
description: "vCenter does not start, certificates expired, hosts are not responding, sign-in fails, or an update stopped: what to check first and how to fix it."
---
# vCenter Troubleshooting — Common Issues

<div class="kb-summary">
Find your problem in the table, check it with commands that only read, then fix it.

*Applies to: vCenter 9.x (VCF/VVF 9) · vCenter 8.0 U3 (EoGS 2027-10-11)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "vCenter doesn't open"
d: "1. Is a disk full?\ndf -h"
c: "2. Is a certificate\nexpired?"
s: "3. Which service\nis stopped?"
f: "4. Fix that one,\nthen start the services"
q -> d -> c -> s -> f
```

**Your machines go on running** when vCenter is down. So there's time to do it right.

| You see | Go to |
|---|---|
| *no healthy upstream*, or *503* | [vCenter Doesn't Open](#vcenter-doesnt-open) |
| A certificate warning, or sign-in hangs | [Certificates](#certificates-expired) |
| *Not responding* or *Disconnected* | [Hosts](#a-host-is-not-responding) |
| *Incorrect credentials* | [Sign-In](#sign-in-fails) |
| Port 5480 doesn't open | [Management Page](#the-management-page-port-5480-doesnt-open) |
| *No management network redundancy* | [HA Warning](#ha-warns-about-the-network) |
| An update stopped | [Update](#an-update-stopped) |
| A datastore alarm | [Datastores](#a-datastore-is-full-or-gone) |
| Too many alarms | [Alarms](#too-many-alarms) |

## Before you begin

- **SSH** to vCenter as `root`. No SSH? Use the console of the machine
- **Before every change:** a backup, or a snapshot with vCenter **off**. Several linked vCenters? Turn **all** off together, then take the snapshots ([KB 313886](https://knowledge.broadcom.com/external/article/313886))
- Write down what you change

## vCenter Doesn't Open

```bash
# 1. Is a disk full? Look for 100%
df -h
# 2. What is stopped?
service-control --status --all
# 3. Why does the main service not start?
tail -100 /var/log/vmware/vpxd/vpxd.log
```

**A disk is full:** find the large files first.

```bash
du -a /storage/log | sort -n -r | head -20
```

!!! danger "Don't just delete"
    The wrong file, and vCenter never starts again. Old log bundles (`*.tgz`) can go, after you copied them. **Never** delete anything from the database folder. Steps: [KB 318953](https://knowledge.broadcom.com/external/article/318953).

**The disks are fine:** check the [certificates](#certificates-expired). They are the second most common cause.

**Then** start the services. It takes up to 15 minutes:

```bash
service-control --stop --all
service-control --start --all
```

Source: [KB 322158](https://knowledge.broadcom.com/external/article/322158).

## Certificates Expired

Two matter most: **Machine SSL** (for the web page) and **STS** (for every sign-in).

```bash
# All stores, with the end dates. Only reading
for store in $(/usr/lib/vmware-vmafd/bin/vecs-cli store list | grep -v TRUSTED_ROOT_CRLS); do
  echo "== $store"
  /usr/lib/vmware-vmafd/bin/vecs-cli entry list --store $store --text | grep -ie "Alias" -ie "Not After"
done
```

The STS certificate isn't in this list. See it under **Administration → Certificates → Certificate Management**, or with vCert.

**Still valid?** Renew it on that page, before the end date.

**Already expired?** Use **vCert**, the tool from Broadcom:

1. Turn vCenter off, take a snapshot, and turn it on. Linked vCenters: all of them.
2. Download vCert, and copy it to vCenter ([KB 385107](https://knowledge.broadcom.com/external/article/385107)).
3. Choose **1** to see what is expired.
4. One certificate: choose **3**. Several: choose **6**, which resets all.
5. Delete the snapshot after a few days without problems.

**Your own certificates?** Option 6 replaces them with certificates from vCenter. Put yours back later.

**Scheduled tasks:** after a new STS certificate, you may have to create them again ([KB 394899](https://knowledge.broadcom.com/external/article/394899)). Source: [KB 344201](https://knowledge.broadcom.com/external/article/344201).

## A Host Is Not Responding

| State | Meaning |
|---|---|
| **Not responding** | vCenter heard nothing for 60 seconds. It comes back by itself when the cause is gone |
| **Disconnected** | It stays like this, until you choose **Connect** |

Do these steps in this order ([KB 344682](https://knowledge.broadcom.com/external/article/344682)):

1. **Is the server on?** Look in iDRAC or iLO. A purple screen? [Go here](../../../topics/scenarios/psod-esxi-kernel-panic.md).
2. Right-click the host → **Connection → Connect**.
3. Test the network from vCenter: `ping <host>`, and the name in DNS.
4. **Goes away every 60 seconds?** Then a firewall blocks **UDP 902 from the host to vCenter** ([KB 318647](https://knowledge.broadcom.com/external/article/318647)).
5. On the host, restart the two services. Machines go on running:

    ```bash
    /etc/init.d/hostd restart
    /etc/init.d/vpxa restart
    ```

**Don't use** `services.sh restart` with vSAN, NSX, LACP or vGPU ([KB 320280](https://knowledge.broadcom.com/external/article/320280)). More help: [Host disconnected](../../../topics/scenarios/esxi-host-disconnected.md).

## Sign-In Fails

**Who can't sign in?**

| Who | Probably |
|---|---|
| Nobody | The STS certificate, or a stopped service |
| Only people from Active Directory | The connection to AD, its certificate, or the service password |
| Only `administrator@vsphere.local` | The account is locked. Wait 5 minutes, or unlock it as another administrator |
| One person | Their account, or they have [no permission](../../../internals/vsphere-permissions/index.md) |

```bash
service-control --status vmware-stsd
date
tail -100 /var/log/vmware/sso/vmware-identity-sts.log
# Does the domain controller answer, with its certificate?
openssl s_client -connect <domain-controller>:636 </dev/null | openssl x509 -noout -dates
```

**The password of `administrator@vsphere.local` is lost?** On vCenter, as `root`, start `/usr/lib/vmware-vmdir/bin/vdcadmintool`. Choose **3**, and change the new password at once ([KB 326186](https://knowledge.broadcom.com/external/article/326186)).

## The Management Page (Port 5480) Doesn't Open

```bash
service-control --status applmgmt
service-control --start applmgmt
tail -50 /var/log/vmware/applmgmt/applmgmt.log
```

Still nothing? Look for a full disk, or a firewall between you and port 5480.

## HA Warns About the Network

*This host currently has no management network redundancy* means: **one** cable fails, and HA can't see the host any more.

1. Give the switch of the management network a **second network card**. Both active, or one standby. Best on another physical switch.
2. Right-click the host → **Reconfigure for vSphere HA**.

A second adapter in the **same** port group doesn't help. Source: [KB 317612](https://knowledge.broadcom.com/external/article/317612).

## An Update Stopped

| When | Do |
|---|---|
| During the check | Nothing has changed. Fix what it says, often a full disk |
| During the installation | **Don't restart.** Read the log, and open a [case](escalation.md) |
| It's broken, and work must go on | Go back to the snapshot or backup. [All steps](../../../topics/scenarios/vcenter-upgrade-failure.md) |

```bash
df -h
tail -200 /var/log/vmware/applmgmt/software-packages.log
```

## A Datastore Is Full or Gone

```powershell
Get-Datastore | Sort-Object FreeSpaceGB | Select-Object Name, State, CapacityGB, FreeSpaceGB
```

- **Full:** look for old snapshots first. Then move machines away. [All steps](../../../topics/scenarios/datastore-full-capacity-alarm.md)
- **Gone on one host:** look at the cables and paths of this host
- **Gone on all hosts:** look at the storage, or the network to it. [All steps](../../../topics/scenarios/storage-apd-datastore-inaccessible.md)

More: [ESXi — Common Issues](../../esxi/troubleshooting/common-issues.md).

## Too Many Alarms

**Never acknowledge all alarms with a script.** Nobody sees the real ones then.

| Alarm | Often harmless when | Better |
|---|---|---|
| Memory of a host | It's shortly above the limit | Look if it [swaps](../../../internals/vsphere-resource-management/index.md#when-the-memory-is-short) |
| Datastore usage | A backup makes snapshots | Warn at 80%, and look at the trend |
| SSH is on | Somebody works there | Turn SSH off afterwards |

Change them at vCenter → **Configure → Alarm Definitions**.

??? info "PowerCLI: find alarms and events"

    ```powershell
    # Machines with alarms
    Get-VM | Where-Object { $_.ExtensionData.TriggeredAlarmState.Count -gt 0 } |
      Select-Object Name, @{N='Alarms';E={$_.ExtensionData.TriggeredAlarmState.Count}}
    # Errors of the last 24 hours
    Get-VIEvent -Start (Get-Date).AddHours(-24) -Types Error -MaxSamples 500 |
      Select-Object CreatedTime, UserName, FullFormattedMessage
    # What happened to one host
    Get-VIEvent -Entity (Get-VMHost "esxi01.example.com") -MaxSamples 50 |
      Select-Object CreatedTime, FullFormattedMessage
    ```

## Verify resolution

- [ ] `service-control --status --all` shows nothing important under *Stopped*
- [ ] You can sign in, also with an account from Active Directory
- [ ] All hosts are *Connected*
- [ ] The next backup of vCenter works
- [ ] No snapshot of vCenter is left over

## See also

- [vCenter Is Down](../../../topics/scenarios/vcenter-down.md)
- [vCenter — Diagnostics](diagnostics.md)
- [vCenter — Escalation](escalation.md)
- [Certificate Chain](../../../internals/certificate-chain/index.md)
