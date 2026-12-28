---
tags:
  - esxi
  - scenarios
  - vmware
  - vsphere-8
description: "A host shows Disconnected or Not responding in vCenter: check the VMs first, then find out whether the network, an agent or the host has failed."
---
# ESXi Host Disconnected from vCenter

<div class="kb-summary">
A host shows *Disconnected* or *Not responding*. Check its VMs first, then find the cause.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

**The VMs may be running fine.** vCenter lost contact with the host. That doesn't mean that the host has failed.

```d2
direction: down

a: "Host not responding"
b: "Do its VMs answer?" {shape: diamond}
c: "Host is down.\nUse the host failure runbook"
d: "Does https://host/ui\nopen?" {shape: diamond}
e: "Management network\nor DNS"
f: "Does it connect\nagain?" {shape: diamond}
g: "Port 902, time,\ncertificate or agent"
h: "Done. Find out why"

a -> b
b -> c: no
b -> d: yes
d -> e: no
d -> f: yes
f -> g: no
f -> h: yes
```

## Two states, two meanings

| State | Meaning |
|---|---|
| **Not responding** | vCenter got no heartbeat for 60 seconds. It keeps trying |
| **Disconnected** | Somebody disconnected the host, or vCenter can't log in to it. It stays like this until you connect it |

A disconnected host's VMs aren't protected by HA ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf)). So don't leave it like that.

## Step 1: Do the VMs answer?

- **No:** the host is probably down. Go to [ESXi Host Failure](../../operations/runbooks/host-failure.md).
- **Yes:** continue here, and **don't reboot the host**.

Several hosts at once? Then look at the network, or at [vCenter itself](vcenter-down.md).

## Step 2: Does the host answer?

Open `https://<host>/ui`.

If it doesn't open, use the server's remote console:

- [ ] Is there a [purple screen](psod-esxi-kernel-panic.md)?
- [ ] In the yellow console screen: **Test Management Network**
- [ ] Management address, VLAN and network card are right
- [ ] The switch port is up. Ask what the network team changed

## Step 3: Connect it again

Right-click the host, then **Connection → Connect**.

| Result | Look at |
|---|---|
| Connects, then drops after about a minute | UDP port **902** from the host to vCenter is blocked ([KB 318647](https://knowledge.broadcom.com/external/article/318647)) |
| Certificate or SSL error | [Time](ntp-drift-sso-certificate.md) first, then the [certificate](certificate-expiry-rotation.md) |
| Asks for a password | Enter the host's `root` password |
| Name not found | DNS in both directions |
| Time-out | Firewall, or an agent on the host |

On the host:

```bash
nslookup <vcenter-fqdn>
date -u
esxcli network ip interface ipv4 get
tail -50 /var/run/log/vpxa.log
tail -50 /var/run/log/hostd.log
```

## Step 4: Restart the agents, only if needed

`hostd` manages the host, and `vpxa` talks to vCenter. Read the logs **before** the restart.

```bash
/etc/init.d/hostd restart
/etc/init.d/vpxa restart
```

This doesn't stop VMs. Tasks that run on the host are interrupted, so check that no backup or migration is running.

!!! danger "Don't use `services.sh restart` with vSAN, NSX, LACP or shared graphics"
    It restarts **all** services, also the ones for storage and network. Broadcom warns against it on these hosts, and against **Restart Management Agents** in the console too ([KB 320280](https://knowledge.broadcom.com/external/article/320280)).

If `hostd` doesn't start, check whether a disk of the host or a datastore is full: `df -h`. A full datastore can make hosts stop responding ([KB 343612](https://knowledge.broadcom.com/external/article/343612)).

## Step 5: Check NSX

If the host uses NSX, check **System → Fabric → Hosts** in NSX Manager. The state must go back to **Up** or **Success**. If it doesn't, see [NSX troubleshooting](../../products/nsx/troubleshooting/index.md).

!!! warning "Don't remove the host from vCenter"
    Removing deletes its settings and history in vCenter. **Disconnect** is enough.

## Verify

- [ ] The host stays **Connected** for at least ten minutes
- [ ] vSphere HA shows no error on it
- [ ] vSAN and NSX are healthy
- [ ] The cause is written down

More: [KB 344682](https://knowledge.broadcom.com/external/article/344682).

## See also

- [ESXi Host Failure Runbook](../../operations/runbooks/host-failure.md)
- [Decision tree: host down](../../reference/quick-reference/decision-tree-host-down.md)
- [Scenarios](index.md)
