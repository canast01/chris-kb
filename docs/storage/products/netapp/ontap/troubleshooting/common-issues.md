---
tags:
  - netapp
  - troubleshooting
search:
  boost: 1.5
description: "Common ONTAP problems: full volumes and local tiers, NFS, SMB and iSCSI access, slow storage, failed disks, network and takeover."
---
# ONTAP — Common Issues

<div class="kb-summary">
Common ONTAP problems, what to check first, and how to fix them without losing data.

*Applies to: ONTAP 9.18.1–9.20.1*
</div>

```d2
direction: down
q: "What's wrong?" {shape: diamond}
h: "Run the first checks"
s: "Out of space"
a: "Can't connect"
p: "Slow"
d: "Disk or node fault"
f: "Find the cause. Change ONE thing. Test."
n: "Not sure, or data at risk: call NetApp Support" {shape: hexagon}
q -> h
h -> s: "full"
h -> a: "access"
h -> p: "latency"
h -> d: "alerts"
s -> f
a -> f
p -> f
d -> n
f -> n: "didn't help"
```

## Before you begin

- **Access:** use your own account, with only the access you need
- **Names:** the names and addresses are examples. Replace them, and check the cluster name in the prompt before each command
- **Changes:** get approval, and save the current settings before you change anything
- **Testing:** these steps follow NetApp's guides, but **weren't run on a real cluster**

!!! danger "Two rules for a bad day"
    - **Don't delete snapshots just to free space.** One may be the only good copy, or SnapMirror or a backup may need it
    - **Don't run `break`, `resync`, `initialize`, `delete` or `release` on SnapMirror to clear an error.** Some of them replace or remove data

    Old versions of this page had a flowchart and blocks of commands that did several fixes at once. **Don't use saved copies.**

## First checks

These only show information:

```bash
system health alert show
cluster show
storage failover show
storage aggregate show -fields state,raidstatus,percent-used
volume show -state !online
network interface show -status-oper down
event log show -severity ERROR -time >1d
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/system-health-alert-show.html
```

Ask what changed today. Then use the section below that fits.

## A volume is full

**What you see:** writes fail with "no space left", or the event `monitor.volume.nearlyFull` (95%) or `monitor.volume.full` (98%).

```bash
volume show -percent-used >90 -fields size,used,available,percent-used,autosize-mode,max-autosize
volume snapshot show -vserver svm1 -volume vol1
volume show -vserver svm1 -volume vol1 -fields files,files-used,snapshot-space-used
storage aggregate show -fields availsize,percent-used
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/volume-show.html
```

| Cause | What to do |
|---|---|
| Real growth | Make the volume bigger, **if the local tier has room** |
| Automatic growth stopped at its limit (`wafl.vol.autoSize.fail`) | Raise the limit, if the local tier has room |
| Snapshots use too much | Find out why: a change in data, a policy, or an old SnapMirror snapshot. Change the policy with the data owner |
| No free files (`wafl.vol.outOfInodes`) | There can be free space and still no room for new files. See NetApp's [file limit guide](https://docs.netapp.com/us-en/ontap/volumes/display-file-inode-usage-task.html) |

To make a volume 100 GB bigger:

```bash
volume size -vserver svm1 -volume vol1 -new-size +100GB
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/volume-size.html
```

## A local tier (aggregate) is full

**This is more serious.** Every volume in it can stop writing, and the tier can go offline.

```bash
storage aggregate show -fields size,usedsize,availsize,percent-used
storage aggregate show-space
volume show -aggregate aggr1_node1 -fields size,used,space-guarantee
storage aggregate show-spare-disks
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/volumes/aggregate-fullness-overallocation-alerts-concept.html
```

Choose **one** action with the storage team:

- **Move a volume** to another tier. Users can keep working, but it adds load
- **Add disks.** Look first with `-simulate true`. **You can't take them out again**
- **Delete data that nobody needs,** with the owner's approval

Above 95%, get help straight away. NetApp [explains the risk at each level](https://docs.netapp.com/us-en/ontap/volumes/aggregate-fullness-overallocation-alerts-concept.html).

## NFS doesn't work

Ask ONTAP what the server is allowed to do:

```bash
vserver export-policy check-access -vserver svm1 -volume vol1 -client-ip 192.0.2.50 -authentication-method sys -protocol nfs3 -access-type read-write
vserver nfs show -vserver svm1 -fields access,v3,v4.0,v4.1
network interface show -vserver svm1
volume show -vserver svm1 -fields junction-path,junction-active,policy
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/vserver-export-policy-check-access.html
```

| What you see | Likely cause |
|---|---|
| `denied` on `/` | The SVM's **root volume** has no rule for this server. It needs read access there too |
| `denied` on the volume | Its rule doesn't include this address |
| Allowed, but `Permission denied` | The file permissions, or `root` isn't allowed (`-superuser none`) |
| The mount hangs | The address, the route or a firewall. See [Ports](../architecture/ports.md) |
| Hangs after a takeover | Wait a few minutes. NFSv4 has to get its locks back. Check that the address is `up` |
| `Stale file handle` | The volume was moved in the folder tree, restored or replaced. Mount it again |

**Don't use `umount -f -l` on a busy server** without its owner. Programs can lose data that they haven't written yet.

## SMB (Windows shares) doesn't work

```bash
vserver cifs show -vserver svm1
vserver cifs check -vserver svm1
vserver cifs domain discovered-servers show -vserver svm1
vserver services name-service dns check -vserver svm1
cluster date show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/vserver-cifs-check.html
```

- **DNS and time cause most sign-in problems.** The clock must be close to the domain's clock (normally within 5 minutes)
- Check the share's permissions **and** the file permissions
- If the computer account in Active Directory is broken, work with that team. `vserver cifs domain password reset` can repair it, and it needs a domain account

!!! danger "Don't delete and create the CIFS server again"
    If it can't join the domain again, everyone stays locked out. If an SVM is stopped, find out why before you start it: it may be a **disaster recovery copy that must stay off**.

## A server lost its iSCSI or FC disk

```bash
lun show -vserver svm1 -fields state,mapped,size
lun mapping show -vserver svm1
lun igroup show -vserver svm1
network interface show -vserver svm1 -fields status-oper,curr-node,curr-port
vserver iscsi session show -vserver svm1
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/lun-show.html
```

| What you see | What to do |
|---|---|
| LUN is `offline` | **Find out why first.** A full volume can cause it. Fix the space, then bring the LUN online |
| Not mapped, or a wrong IQN or WWPN | Correct the igroup. Check that no other server uses this LUN |
| Some paths are missing | Check each port, cable, switch and zone. On FAS and AFF, iSCSI addresses normally **don't move** to another node, so missing paths during a takeover are normal |
| No paths | Check that iSCSI or FC runs on the SVM, then the network |

## Storage is slow

Compare with a normal day. ONTAP shows **where** the time goes:

```bash
qos statistics volume latency show -iterations 5
qos statistics volume performance show -iterations 5
volume move show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/qos-statistics-volume-latency-show.html
```

| High column | Means |
|---|---|
| `Network` | Waiting for the server or the network |
| `Cluster` | Data travels between nodes. The address and the volume are on different nodes |
| `N-Blade` | The node is busy with network and file requests |
| `D-Blade` | The node is busy with storage work |
| `Disk` | The disks are busy, or a disk is being rebuilt |
| `QoS Max` | **A limit that someone set.** Check the QoS policy |
| `QoS Min` | Other work has guaranteed speed. After an upgrade from before 9.14.1, see [known issues](known-issues.md) |

Look at one volume, one server and one time. Don't change several settings at once.

## A disk failed

```bash
storage disk show -broken
storage aggregate show-status -aggregate aggr1_node1
storage aggregate show-spare-disks
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/disks-aggregates/remove-failed-disk-task.html
```

ONTAP starts to rebuild onto a spare by itself.

1. Check that a rebuild is running and that a spare is left
2. If the disk isn't in the broken list yet, ONTAP may still be copying from it. **Wait**
3. Order the part from NetApp. Light its LED (`storage disk set-led`) and **check the shelf and slot twice** before you pull it

**Don't use `storage disk unfail`** unless NetApp Support asks. If more than one disk failed in a group, **stop and call NetApp Support now**. Don't pull, move or assign disks.

## An address is down or in the wrong place

```bash
network interface show -is-home false
network interface show -status-oper down
network port show -fields link,health-status,mtu
network interface failover-groups show
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/network-interface-show.html
```

Repair the port, cable or switch first. Then send the address home:

```bash
network interface revert -vserver svm1 -lif nfs_lif1
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/network-interface-revert.html
```

Moving an address can break SMB sessions for a moment, so do it at a quiet time.

## A node was taken over

Its partner now does the work of both. Users keep working, but there's **no second safety net**.

```bash
storage failover show
storage failover show-giveback
system node show -fields uptime,health
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/storage-failover-show.html
```

Find out **why** first, and repair it. If the state says that the node is waiting for giveback:

```bash
storage failover giveback -ofnode node2
storage failover show-giveback
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap/high-availability/ha_manual_giveback.html
```

!!! danger "If giveback refuses, don't force it"
    ONTAP refuses for a reason. NetApp warns that `-override-vetoes true` can leave volumes **offline**, and users can lose data in open files. Telling ONTAP not to wait for the partner can cause a longer outage. Read the event log, fix the cause, or call Support.

## SnapMirror is late or broken

Use [SnapMirror — Common Issues](../../snapmirror/troubleshooting/common-issues.md). Keep the data at **both** sites until you know which copy is right.

## AutoSupport doesn't arrive

```bash
system node autosupport history show -node node1
system node autosupport check show-details -node node1
```

```text title="Expected output"
Output varies. See: https://docs.netapp.com/us-en/ontap-cli/system-node-autosupport-check-show.html
```

Check DNS, the proxy, and TCP 443 to the internet. Use HTTPS, not mail.

## Verify

- The user's own test works, not only your command
- `system health alert show` is empty, and all addresses are home
- You wrote down the cause and the change

## See also

- [ONTAP — Diagnostics](diagnostics.md)
- [ONTAP — Known Issues](known-issues.md)
- [ONTAP — Escalation](escalation.md)
