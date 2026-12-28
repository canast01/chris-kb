---
tags:
  - scenarios
  - vmware
  - nsx
description: "NSX will not install on an ESXi host: read the error, check ports and old packages, retry with Resolve, and remove NSX cleanly if needed."
---
# NSX Host Preparation Failed

<div class="kb-summary">
NSX won't install on an ESXi host. Read the exact error, check the network ports, then retry the supported way.

*Applies to: NSX 4.x, checked against Broadcom's NSX guides and support articles*
</div>

Before a host can use NSX networks, NSX installs its software on it. NSX calls a prepared host a *transport node*.

```d2
direction: down

a: "Host shows\nInstall Failed"
b: "Read the full error"
c: "What does it say?" {shape: diamond}
d: "Timed out joining\nNSX Manager"
e: "Software install failed"
f: "Open ports\n443, 1234 and 1235"
g: "Check versions, disk space\nand old NSX software"
h: "Resolve"
i: "Fixed?" {shape: diamond}
j: "Verify"
k: "Maintenance mode, move out of\nthe cluster, Remove NSX, move back"

a -> b
b -> c
c -> d
c -> e
d -> f
e -> g
f -> h
g -> h
h -> i
i -> j: yes
i -> k: no
```

## Step 1: Read the error

**NSX Manager → System → Fabric → Hosts → Clusters.** Select the **Failed** status of the host, then the step that failed. **Copy the whole message** before you retry.

Check these too:

- **System → Fabric → Compute Managers:** is vCenter **Up**? If not, fix that first ([KB 378075](https://knowledge.broadcom.com/external/article/378075))
- Does the [Interoperability Matrix](https://interopmatrix.broadcom.com/Interoperability) allow this ESXi version with this NSX version?

## Step 2: Check the network

"**Time out waiting for host to join NSX Manager**" usually means blocked ports. The host needs TCP **443**, **1234** and **1235** to **every** NSX Manager node ([KB 398453](https://knowledge.broadcom.com/external/article/398453)). On the host:

```bash
nc -zv <nsx-manager-ip> 443
nc -zv <nsx-manager-ip> 1234
nc -zv <nsx-manager-ip> 1235
```

Repeat this for each manager. Also check that `vmk0` has a working address that can reach them. If several VMkernel adapters are marked for **Management**, NSX may try one that can't be reached. Broadcom recommends only one ([KB 399712](https://knowledge.broadcom.com/external/article/399712)).

## Step 3: Check the software on the host

```bash
esxcli software vib list | grep -i nsx
esxcli system version get
grep -iE "error|fail|conflict" /var/log/esxupdate.log | tail -40
```

| What you see | Meaning |
|---|---|
| No NSX packages | Nothing was installed. Look at the network and the error |
| Some NSX packages, wrong version | An old or half-finished install. See step 5 |
| Package conflict in the log | Another package blocks it. Write down its name, and check with its vendor |

## Step 4: Retry with Resolve

When the cause is fixed, open the error again, and select **Resolve**. NSX then tries the install again. It takes about 10 minutes ([KB 378075](https://knowledge.broadcom.com/external/article/378075)).

If the install stays at **0%**, a host restart can help. Put the host into maintenance mode first.

## Step 5: Remove NSX and start again

If Resolve doesn't work, do this for **one host at a time** ([KB 378075](https://knowledge.broadcom.com/external/article/378075), [KB 375111](https://knowledge.broadcom.com/external/article/375111)):

1. Put the host into **maintenance mode**. No VM may run on it.
2. In vCenter, move the host **out of the cluster**, to the data center level. If the cluster uses a *transport node profile*, NSX starts to uninstall by itself.
3. In NSX Manager, open **System → Fabric → Hosts → Other Nodes**. If the host isn't **Not Configured**, select it, then **Remove NSX**. Try it **without** Force Delete first.
4. Check on the host that nothing is left:

    ```bash
    esxcli software vib list | grep -i nsx
    ```

5. Move the host back into the cluster, still in maintenance mode. NSX installs again.
6. Check that it worked, before you end maintenance mode.

If NSX Manager can't remove it, Broadcom's guide has a command for the host: `nsxcli -c del nsx`. **It has conditions**, such as moving VMkernel adapters off NSX port groups first. Read them in full ([NSX removal guide](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/installation-guide/uninstall-nsx-from-a-host-transport-node/remove-nsx-from-a-cluster.html)).

!!! danger "Don't remove NSX packages by hand"
    - **Don't use `esxcli software vib remove` for NSX packages.** Removing them while they're in use can break the host's network ([KB 420603](https://knowledge.broadcom.com/external/article/420603)).
    - **Don't use a force option** to get past an error. Contact Broadcom support.
    - **Don't do this on a host that runs VMs.** VMs on NSX segments lose their network.

## Verify

- [ ] The host shows **Success**, and its status is **Up**
- [ ] On the host, both connections are up:

    ```bash
    nsxcli -c get managers
    nsxcli -c get controllers
    ```

- [ ] A large ping to another host's tunnel address works:

    ```bash
    vmkping -S vxlan -I vmk10 -d -s 1572 <remote-tep-ip>
    ```

- [ ] A test VM on this host can reach a VM on another host

A new host has **no active tunnels until a VM uses an overlay segment** ([KB 379112](https://knowledge.broadcom.com/external/article/379112)). That isn't an error.

## Prevent it

- Check versions, ports, DNS, time and MTU before you add a host
- Prepare one host, test it, then do the others
- Make sure the pool of tunnel IP addresses has free addresses

## See also

- [NSX connectivity broken](nsx-connectivity-broken.md)
- [NSX Ports](../../products/nsx/architecture/ports.md)
- [Add an ESXi host to a cluster](add-esxi-host-to-cluster.md)
- [Scenarios](index.md)
