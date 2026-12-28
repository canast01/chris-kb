---
tags:
  - operations
  - troubleshooting
search:
  boost: 1.5
description: "A host is disconnected or not responding: check its VMs, then the network, then the agents."
---
# Host Disconnected / Not Responding

<div class="kb-summary">
vCenter has lost a host. Check its VMs first, then the network, then the agents.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

**The VMs may be running fine.** So don't reboot the host to repair the connection.

```d2
direction: down

a: "Do the VMs answer?" {shape: diamond}
b: "Host is down"
c: "Does https://host/ui\nopen?" {shape: diamond}
d: "Management network"
e: "Connect it again"
f: "Still fails: port 902,\ntime, certificate, agent"

a -> b: no
a -> c: yes
c -> d: no
c -> e: yes
e -> f
```

## Before you begin

- **Access:** vCenter, `root` on the host, and its remote console (iDRAC, iLO or similar)
- **One host or several?** Several at once points to the network, the storage or vCenter
- **Know what runs on it.** Check for backups or migrations in progress

## Quick check

| Test | If it fails |
|---|---|
| A VM on the host answers | [Host failure runbook](../runbooks/host-failure.md) |
| `ping <host>` | [Management network](#management-network-is-down) |
| `https://<host>/ui` opens | An agent, or the network |
| `nslookup <host>` on vCenter, both ways | Repair DNS |

## The host answers

1. Right-click the host, then **Connection → Connect**.
2. It connects, then drops again after about a minute? UDP port **902** from the host to vCenter is blocked ([KB 318647](https://knowledge.broadcom.com/external/article/318647)).
3. Certificate error? Check the [time](../../topics/scenarios/ntp-drift-sso-certificate.md) first, then the [certificate](certificate-issue.md#esxi-host-certificate).
4. Nothing helps? Read the logs, then restart the two agents:

    ```bash
    tail -50 /var/run/log/vpxa.log
    tail -50 /var/run/log/hostd.log
    /etc/init.d/hostd restart
    /etc/init.d/vpxa restart
    ```

This doesn't stop VMs, but it interrupts tasks that run on the host.

!!! danger "Not `services.sh restart`"
    It restarts all services, also those for storage and network. Broadcom warns against it on hosts with vSAN, NSX, LACP or shared graphics ([KB 320280](https://knowledge.broadcom.com/external/article/320280)).

**Don't remove the host from vCenter** to add it again. You lose its settings and history.

The full version of these steps: [ESXi host disconnected](../../topics/scenarios/esxi-host-disconnected.md).

## Management network is down

Open the remote console:

- [ ] Purple screen? Go to [PSOD](../../topics/scenarios/psod-esxi-kernel-panic.md)
- [ ] Run **Test Management Network** in the console menu
- [ ] Address, VLAN and network card are right
- [ ] The switch port is up. Ask the network team what changed

In the host's shell:

```bash
esxcli network nic list
esxcli network ip interface ipv4 get
esxcli network ip route ipv4 list
vmkping -c 3 <gateway>
```

## The host doesn't enter maintenance mode

The usual reasons are a VM that can't move, or vSAN data that must move first: [If it's stuck](../runbooks/esxi-host-maintenance.md#if-its-stuck).

## Hardware warning

```bash
esxcli hardware ipmi sel list | tail -40
```

Compare it with the server's own management page: power, memory, disks, temperature. With new memory or processor errors, [empty the host](../runbooks/host-evacuation.md) and call the hardware vendor.

## Verify

- [ ] The host stays **Connected** for at least ten minutes
- [ ] No HA error on the host
- [ ] vSAN and NSX are healthy
- [ ] The cause is written down

## See also

- [ESXi Host Failure Runbook](../runbooks/host-failure.md)
- [Decision tree: host down](../../reference/quick-reference/decision-tree-host-down.md)
- [Virtualization Troubleshooting](index.md)
