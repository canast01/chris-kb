---
tags:
  - scenarios
  - vmware
description: "A vMotion fails: use the error to find the cause, then check compatibility, network and storage."
---
# vMotion Failing

<div class="kb-summary">
A VM does not move to another host. Read the error first. It tells you which part to check.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

A failed vMotion almost never harms the VM. It keeps running on the old host. So take your time.

```d2
direction: down

a: "vMotion fails"
b: "When?" {shape: diamond}
c: "Before it starts:\ncompatibility check"
d: "While it copies:\nnetwork or storage"
c1: "CPU, connected device,\nnetwork or datastore missing"
d1: "Test the vMotion network:\nping, port 8000, MTU"

a -> b
b -> c: "at once"
b -> d: "after a while"
c -> c1
d -> d1
```

## Step 1: Read the error

Select the failed task in **Recent Tasks**, and open the error details.

| Error contains | Cause | Go to |
|---|---|---|
| *CPU ... incompatible*, *current hardware requirements* | The processors differ | [CPU](#cpu-doesnt-match) |
| *Currently connected device ... uses backing ... not accessible* | A CD image or other device is connected | [Device](#a-device-is-connected) |
| *The VMotion interface is not configured* | No vMotion adapter on a host | [Network](#network) |
| *did not receive data from the source host on the vMotion network* | Network, but also lost storage ([KB 411637](https://knowledge.broadcom.com/external/article/411637)) | [Network](#network) |
| *exceeded the maximum switchover time* | Network or storage too slow | [Too slow](#its-too-slow) |

The full list of compatibility errors: [KB 310835](https://knowledge.broadcom.com/external/article/310835).

**Does it fail for one VM, or for all VMs on one host?** One VM: look at the VM. All: look at the host and its network.

## CPU doesn't match

vMotion needs the same processor features on both sides. **EVC** hides the differences between generations of the **same vendor**. It can't mix Intel and AMD ([KB 313545](https://knowledge.broadcom.com/external/article/313545)).

- **EVC is off:** switch it on with a mode that **all** hosts support. VMs that use newer features must be **powered off** first
- **EVC is on, and one VM fails:** it was started with a higher mode. Shut it down and power it on again. A restart inside the guest isn't enough ([KB 390403](https://knowledge.broadcom.com/external/article/390403))
- **It's urgent:** shut the VM down, and move it while it's off
- **Same processors, but still an error:** the hosts may have different patch levels ([KB 425015](https://knowledge.broadcom.com/external/article/425015))

EVC is in **Cluster → Configure → VMware EVC**. Plan it as a change.

## A device is connected

In **Edit Settings**, disconnect the CD drive, or set it to *Client Device*. Also check floppy, serial, parallel and USB devices ([KB 324829](https://knowledge.broadcom.com/external/article/324829)).

These also stop or limit a vMotion:

- PCI passthrough devices
- Disks on a local datastore. Move the storage too
- CPU affinity
- Clustered VMs with shared disks. These have special rules, so ask the owner

## Network

Find the vMotion adapter on **both** hosts: **Host → Configure → VMkernel adapters**. Then test from one host to the other ([KB 321012](https://knowledge.broadcom.com/external/article/321012)):

```bash
esxcli network ip interface ipv4 get
vmkping -I <vmk> -d -s 1472 <vmotion-ip-of-the-other-host>
nc -z <vmotion-ip-of-the-other-host> 8000
```

- With jumbo frames (MTU 9000), use `-s 8972`
- If the adapter uses the vMotion TCP/IP stack, add `-S vmotion` to `vmkping`

| Result | Likely cause |
|---|---|
| No ping at all | Wrong VLAN, cable, switch port or route |
| Small ping works, large one fails | MTU differs on the path |
| Ping works, port 8000 fails | A firewall blocks TCP 8000 |
| It works only sometimes | Two hosts with the same IP address, or a bad cable ([KB 328814](https://knowledge.broadcom.com/external/article/328814)) |

The network must also give each vMotion at least **250 Mbps** ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf)).

Is the VM's own network or datastore missing on the other host? The compatibility check names it. On an NSX segment, check that the host is prepared: [transport node](nsx-transport-node-prep-failed.md).

## It's too slow

A VM that changes its memory very fast is hard to copy.

1. Try again at a quiet time.
2. Move fewer VMs at once. The rest waits by itself: a host moves up to **4** at a time with 1 GbE, and **8** with 10 GbE.
3. Check the storage. Slow or lost storage gives the same error ([KB 314376](https://knowledge.broadcom.com/external/article/314376)).
4. Give vMotion more bandwidth: a faster card, or a second adapter.

## Verify

- [ ] The VM moved to the other host **and** back
- [ ] The application still answers
- [ ] vMotion works between **all** hosts, not only these two
- [ ] DRS has no open errors

## See also

- [Storage vMotion](storage-vmotion-datastore-migration.md)
- [Host Evacuation](../../operations/runbooks/host-evacuation.md)
- [Network validation](../../operations/runbooks/network-validation.md)
- [Scenarios](index.md)
