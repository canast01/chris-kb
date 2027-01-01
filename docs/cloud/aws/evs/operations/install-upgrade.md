---
tags:
  - aws
  - operations
  - upgrade
  - vmware
description: "How to patch and upgrade VCF on Amazon EVS: the order, the EVS add-on for ESX, NSX outside SDDC Manager, and checks before and after."
---
# Amazon EVS: Updates and Upgrades

<div class="kb-summary">
You update all VMware software yourself. Two things differ from your own data center: ESX needs an add-on from AWS, and NSX in VCF 5.2.x is upgraded outside SDDC Manager.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

p: "Check\nand back up"
s: "SDDC Manager"
n: "NSX\n(outside SDDC Manager)"
v: "vCenter"
e: "ESX with the\nEVS add-on"
c: "Check again"

p -> s -> n -> v -> e -> c
```

*The order in the picture is for VCF 5.2.x.*

## Before you begin

| Check | Why |
|---|---|
| Target version is on [AWS's list](https://docs.aws.amazon.com/evs/latest/userguide/versions-provided.html) | Not every VCF version runs on EVS |
| [Broadcom's interoperability matrix](https://interopmatrix.broadcom.com/) | HCX, backup and monitoring have to fit too |
| `environmentStatus` is `PASSED` | Don't upgrade a sick system |
| vSAN is green, with more than 30% free | Hosts leave the cluster one by one |
| One host can be away | Otherwise add a host first |
| New backups of SDDC Manager, vCenter and NSX | They're the only way back |
| Planned maintenance from AWS | Not in the same week |

A snapshot isn't a backup for these appliances. Broadcom's guide says when you also need one.

## VCF 5.2.x

1. Use Broadcom's upgrade guide for your **exact** versions.
2. SDDC Manager: Lifecycle Management → Bundle Management. Download the bundles.
3. Start the precheck and read every result. [Some vSAN disk checks fail](#vsan-prechecks) although all is well.
4. Update SDDC Manager.
5. Upgrade NSX **in NSX Manager**, not in SDDC Manager. The order there: Edge nodes, hosts, managers.
6. Upgrade vCenter.
7. Upgrade ESX with an image that has the [EVS add-on](#the-evs-add-on).
8. Upgrade the vSAN disk format only when all hosts are done and stable. **You can't undo it.**

While the Edge nodes are upgraded, the traffic moves from one to the other. Expect a short break.

Single patches between VCF releases are called async patches. Broadcom's Async Patch Tool or SDDC Manager installs them.

## VCF 9.x

You upgrade in VCF Operations, under Lifecycle. The order differs from 5.2.x, so follow Broadcom's guide for 9.x. The add-on below is needed here too.

## The EVS add-on

ESX on EC2 needs drivers from AWS. They come as an add-on, not from Broadcom. An image without it can leave a host **without a network**.

1. Get the address of the depot:

    ```bash
    aws evs get-depot-url --environment-id <environment-id>
    ```

    The address has an access token in it. Treat it like a password. If others have seen it, run the command again with `--rotate`. The old address stops working within 5 minutes, so enter the new one in vCenter.

2. In the vSphere Client: Lifecycle Manager → Settings → Patch Setup → New. Enter the address.
3. Actions → Sync Updates.
4. Cluster → Updates → Image → Edit. Choose the ESX version **and** the EVS add-on.
5. Check the image. Then remediate **one** host.
6. Check this host: network, vSAN, NSX. Then do the others.

New hosts always come with the **newest** add-on. So keep the cluster current. Then new hosts fit without extra work.

## vSAN prechecks

SDDC Manager 5.2.x checks vSAN disks in a way that doesn't fit vSAN ESA. These checks can fail on EVS. Broadcom explains it in [article 369423](https://knowledge.broadcom.com/external/article/369423). Skip only the checks that the article names. Everything else has to be green.

## If something goes wrong

| Situation | What to do |
|---|---|
| Precheck fails | Fix it first. Don't skip it |
| One host fails | Stop. The others keep running. Look at the task in vCenter |
| Host has no network after the update | Probably the add-on is missing. Use the [serial console](../troubleshooting/diagnostics.md#a-host-without-a-network) |
| An appliance doesn't start | Call [support](../troubleshooting/escalation.md) before you restore anything |

An upgraded vCenter or NSX can't go back to the old version. You can only restore the backup, and everything that changed since then is lost.

## Verify

- [ ] The [daily routine](health-checks.md) is green
- [ ] All hosts have the same image: Cluster → Updates → Image → Check compliance
- [ ] BGP is up, and a VM reaches the data center
- [ ] vMotion works between two hosts
- [ ] Backup of the appliances and one VM works with the new version
- [ ] The new version is in your documentation

## Sources

- [Update and upgrade](https://docs.aws.amazon.com/evs/latest/userguide/evs-lifecycle-mgmt.html)
- [Troubleshoot hosts](https://docs.aws.amazon.com/evs/latest/userguide/troubleshoot-hosts.html)
- [get-depot-url](https://docs.aws.amazon.com/cli/latest/reference/evs/get-depot-url.html)

## See also

- [Procedures](procedures.md)
- [VMware Cloud Foundation](../../../../virtualization/vmware/products/vmware-cloud-foundation/index.md)
