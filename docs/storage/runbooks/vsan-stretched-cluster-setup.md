---
tags:
  - vsan
  - vmware
  - stretched-cluster
  - high-availability
  - runbook
description: "Set up a vSAN 8 stretched cluster: network limits, witness size, the wizard, DRS and HA, storage policy, and safe failure tests."
---
# vSAN Stretched Cluster Setup

<div class="kb-summary">
Set up one vSAN cluster across two sites, with a witness at a third, and test that it survives losing a site.

*Applies to: vSphere 8.0 · vSAN 8.0*
</div>

!!! danger "Older copies of this page are unsafe"
    They had a "force" command for emergencies and a failover test that turned off a firewall rule. **We found no Broadcom source for either.** Another script changed the storage policy on every VM at once. Don't use saved or printed copies.

!!! note "What was checked"
    The facts come from published excerpts of Broadcom's vSAN 8.0 guides, read in December 2026. **Nothing was run on a real cluster.** Try it in a test environment first.

```d2
direction: down
a: "Site A\n(preferred)\nfull copy of the data"
b: "Site B\n(secondary)\nfull copy of the data"
w: "Site C\nwitness\nonly votes, no VM data"
a <-> b: "less than 5 ms\n10 Gbps or more"
a <-> w: "less than 200 ms"
b <-> w: "less than 200 ms"
```

If the sites lose contact, the side that can still reach the witness carries on. If only the link between A and B fails, **the preferred site wins**.

## Before you begin

- **Access:** administrator in vCenter, and root on the hosts for the network checks
- **Backups:** a tested backup of every VM. A stretched cluster copies deletions and damage to both sites, so **it isn't a backup**
- **Health:** no open vSAN health problems, and no data still resyncing
- **Space:** every mirrored VM needs room for a full copy at **each** site
- **Licence:** check that yours covers stretched clusters
- **Change window:** agreed with the network team and the VM owners

### Network Limits

| Between | Bandwidth | Round trip |
|---|---|---|
| Site A and site B | 10 Gbps or more | Less than 5 ms |
| Each site and the witness, 1 host per site | 2 Mbps per 1,000 components | Less than 500 ms |
| Each site and the witness, up to 10 hosts per site | 2 Mbps per 1,000 components | Less than 200 ms |
| Each site and the witness, 11 to 15 hosts per site | 2 Mbps per 1,000 components | Less than 100 ms |

Source: [Broadcom's bandwidth and latency requirements](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-network-design/understanding-vsan-networking/network-requirements-for-vsan/bandwidth-and-latency-requirements.html). 10 Gbps is the minimum. How much you need depends on how much your VMs write.

- The path to the witness must be **separate** from the path between the sites. Otherwise one fault can cut both
- The VM network must reach both sites, so that a VM keeps its IP address when it moves
- If the witness is on another network, the hosts usually need [static routes](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/planning-and-deployment/working-with-virtual-san-stretched-cluster/introduction-to-stretched-clusters/vsan-stretched-clusters-networking-design.html). Add them to **every** host and to the witness

### Witness Size

| Size | vSAN OSA | vSAN ESA | Components |
|---|---|---|---|
| Tiny | 2 vCPU, 8 GB | Not supported | Up to 750 |
| Medium (Broadcom also calls it Normal) | 2 vCPU, 16 GB | 4 vCPU, 16 GB | Up to 21,833 |
| Large | 2 vCPU, 32 GB | 4 vCPU, 32 GB | Up to 45,000 |
| Extra Large | 6 vCPU, 32 GB | 8 vCPU, 64 GB | Up to 64,000 |

Source: [Deploying a vSAN witness appliance](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/planning-and-deployment/working-with-virtual-san-stretched-cluster/deploying-a-witness-appliance.html). Not sure if you have OSA or ESA? See [How It Works](../../virtualization/vmware/products/vsan/architecture/how-it-works.md).

## 1. Check the Network

Run this on a host at site A. Use the VMkernel adapter that carries vSAN traffic.

```bash
esxcli vsan network list                 # shows which vmk carries vSAN
vmkping -I <vmk> -d -s 1472 <site_B_vsan_ip>
vmkping -I <vmk> -d -s 1472 <witness_vsan_ip>
```

`-d` stops the packet from being split, and `-s` sets its size. `1472` fits a normal MTU of 1500. If every device on the path uses MTU 9000, use `8972` ([KB 419088](https://knowledge.broadcom.com/external/article/419088)).

If the hosts use 9000 between the sites but 1500 to the witness, vSAN's own health check may show a failed **MTU check** for the witness. Broadcom says you [can ignore that alert](https://knowledge.broadcom.com/external/article/391812/vsan-mtu-check-ping-with-large-packet-si.html) in this case. First check that `1472` works to the witness, and `8972` between the sites.

- [ ] No packets are lost, and the times are within the limits above
- [ ] The same test works from **every** host, in both directions

## 2. Deploy the Witness

1. Get the witness appliance that matches your vSAN version **and** type (OSA or ESA).
2. Deploy it at the third site. **Never put it on the cluster it protects**, or at site A or B.
3. Choose the size, then set its password, network and DNS.
4. In vCenter, add it as a host in the data centre. **Don't add it to the vSAN cluster.**
5. Check that it's empty, and that only one of its VMkernel adapters carries vSAN traffic. [Broadcom requires both](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/planning-and-deployment/working-with-virtual-san-stretched-cluster/configuring-vsan-stretched-cluster.html).

### Optional: a Separate Adapter for Witness Traffic

By default, the hosts reach the witness over the vSAN network. To use another adapter, run this on **each host at site A and site B**, not on the witness:

```bash
esxcli vsan network ip add -i <vmk> -T witness
esxcli vsan network list                 # check that the adapter is listed for witness traffic
```

Source: [Configure a network interface for witness traffic](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/planning-and-deployment/working-with-virtual-san-stretched-cluster/deploying-a-witness-appliance/configure-network-interface-for-witness-traffic.html).

## 3. Turn On the Stretched Cluster

!!! warning "This starts moving data"
    vSAN may copy a lot of data between the sites. That can slow down VMs. Do it in the change window, and don't put a host into maintenance mode until the copying ends.

1. Open the cluster, then **Configure → vSAN → Fault Domains**.
2. Select **Configure Stretched Cluster**.
3. Move the site B hosts to the **secondary** fault domain. The hosts you leave are the **preferred** site.
4. Choose the witness host.
5. Claim the disks on the witness.
6. Check the summary, then select **Finish**.

Source: [Manually configure a vSAN stretched cluster](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/planning-and-deployment/working-with-virtual-san-stretched-cluster/configuring-vsan-stretched-cluster.html).

Check the result in PowerCLI. This only reads settings:

```powershell
Get-VsanClusterConfiguration -Cluster "<cluster>" |
    Select-Object StretchedClusterEnabled, PreferredFaultDomain, WitnessHost
```

## 4. Set Up DRS and HA

vSAN keeps the data at both sites. **DRS decides where VMs run, and HA restarts them.** [Broadcom's design guidance](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/planning-and-deployment/working-with-virtual-san-stretched-cluster/introduction-to-stretched-clusters/vsan-stretched-cluster-design-considerations.html):

1. Turn on DRS.
2. Make two host groups, one for each site.
3. Make two VM groups, one for each site.
4. Make two VM-Host rules that link each VM group to its host group. For VMs whose data is at **both** sites, use a [**should** rule](https://www.vmware.com/docs/vsan-stretched-cluster-guide). With a **must** rule, HA can't restart them at the other site. Use a **must** rule only for VMs whose data is kept at **one** site, because the other site doesn't have their data.
5. Turn on HA host monitoring and admission control. Set the host failures to the number of hosts in **one** site.
6. Turn off HA datastore heartbeats.
7. In **Configure → vSphere Availability → Edit → Advanced Options**, set these:

| Option | Value |
|---|---|
| `das.isolationaddress0` | An address on the vSAN network at the preferred site |
| `das.isolationaddress1` | An address on the vSAN network at the secondary site |
| `das.usedefaultisolationaddress` | `false` |

Source: [vSAN Stretched Cluster Guide](https://www.vmware.com/docs/vsan-stretched-cluster-guide). Choose addresses that always answer a ping.

**Half of the cluster must be able to run everything.** Check CPU and memory, not only storage.

## 5. Make a Storage Policy

1. Open **Policies and Profiles → VM Storage Policies → Create**.
2. Turn on the rules for **vSAN** storage.
3. Set **Site disaster tolerance** to **Site mirroring - stretched cluster**.
4. Set **Failures to tolerate** to what each site needs on its own. This also decides how many hosts and how much space each site needs.
5. Check that your datastore is listed as compatible, then finish.

| Site disaster tolerance | If a site is lost |
|---|---|
| Site mirroring - stretched cluster | The VM can restart at the other site |
| None - keep data on Preferred | The VM is lost if the preferred site is lost |
| None - keep data on Secondary | The VM is lost if the secondary site is lost |

Source: [About vSAN policies](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-administration/using-vsan-policies/about-vsan-policies.html).

!!! warning "Change a few VMs at a time"
    A new policy makes vSAN copy data. Start with one test VM. Then change small groups, and wait for the copying to end each time. Check the free space first.

## 6. Check It

1. Open **Cluster → Monitor → vSAN → Skyline Health**. Look at **every** test, including the stretched cluster ones.
2. Open **Resyncing Objects**, and wait until nothing is left.
3. Open **Virtual Objects**. Pick a mirrored VM, and check that it has parts at site A, site B and the witness.

Or on a host:

```bash
esxcli vsan cluster get                          # every host and the witness should be members
esxcli vsan health cluster list                  # all health tests
esxcli vsan debug object health summary get      # everything should be under "healthy"
esxcli vsan debug resync summary get             # nothing left to copy
```

## 7. Test a Failure

!!! danger "This stops real VMs"
    Test before live VMs move in, or in a separate test cluster. On a live cluster, get written approval from every VM owner, and have a tested backup. **Don't start if anything in step 6 is wrong.** With one site off, you have no protection if something else fails.

What [Broadcom says](https://techdocs.broadcom.com/us/en/vmware-cis/vsan/vsan/8-0/vsan-monitoring/handling-failures-and-troubleshooting-virtual-san/handling-failures-in-virtual-san/failure-handling-in-virtual-san/vsan-stretched-cluster-site-fails-or-loses-network-connection.html) should happen:

| What fails | What should happen |
|---|---|
| Site B, or its network | Site A and the witness carry on. HA restarts site B's VMs at site A |
| Site A, or its network | Site B and the witness carry on. HA restarts site A's VMs at site B |
| The link between A and B | The preferred site carries on. HA restarts site B's VMs there |
| The witness | VMs keep running, but show as noncompliant |
| A site **and** the witness, at the same moment | Mirrored VMs stop. HA can't restart them |

To test the loss of a site, as in [VMware's test guide](https://www.vmware.com/docs/vsan-proof-of-concept-vsan-stretched-cluster-two-node-overview-testing):

1. Write down which VMs run where.
2. Use only test VMs at the site you'll turn off.
3. Power off the hosts at that site.
4. Check that the VMs restart at the other site. Ask the app owners to test them.
5. Expect mirrored VMs to show as noncompliant.
6. Power the hosts back on.
7. **Wait for the copying to end** and for step 6 to be clean before you test anything else.

## Turn It Off, or Replace the Witness

Neither is a quick undo. Both leave VMs with less protection for a while.

- **Back to one site:** follow [KB 413845](https://knowledge.broadcom.com/external/article/413845/how-to-convert-a-vsan-stretch-cluster-to.html). It moves all data to the preferred site **first**, a few VMs at a time, and then turns off the stretched cluster. You need enough free space at that site
- **A new witness:** follow [KB 384420](https://knowledge.broadcom.com/external/article/384420/vsan-stretch-clusters-how-to-replace-th.html). Mirrored VMs have reduced protection until the new witness is ready

## If Both a Site and the Witness Are Lost

**Don't force anything.** The wrong step can lose the newest data.

1. Don't delete objects, rebuild disks or remove hosts from the cluster.
2. Try to bring back the witness or the lost site. That's the safest way to get the data back.
3. Open a top-priority case with Broadcom support, and tell them which site failed first and when.
4. See [Escalation](../../virtualization/vmware/products/vsan/troubleshooting/escalation.md) for what to send them.

If the site failed **first** and the witness a few minutes later, mirrored VMs should stay available on vSAN 7.0 Update 3 or later ([KB 394978](https://knowledge.broadcom.com/external/article?articleNumber=394978)).

## Site Recovery Manager

A stretched cluster and SRM solve different problems. The stretched cluster keeps running after one site is lost. SRM runs a planned, tested recovery to a **separate** place. See [SRM](../../virtualization/vmware/products/srm/index.md).

## Verify

- [ ] Every health test has been read, and none has a problem
- [ ] Nothing is resyncing
- [ ] A test VM restarted at the other site, and its app worked
- [ ] Each site can run everything on its own
- [ ] The witness is monitored, and someone knows how to replace it

## See also

- [vSAN Ports](../../virtualization/vmware/products/vsan/architecture/ports.md)
- [Stretched and two-node tasks](../../virtualization/vmware/products/vsan/operations/stretched-and-two-node.md)
- [vSAN Common Issues](../../virtualization/vmware/products/vsan/troubleshooting/common-issues.md)
- [Storage Runbooks](index.md)
