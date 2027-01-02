---
tags:
  - nsx
  - nsx-4
  - troubleshooting
  - vmware
description: "NSX problem? Find your symptom: VM has no network, large packets fail, firewall rule does nothing, manager down, host setup fails, BGP or load balancer down."
---
# NSX — Common Issues

<div class="kb-summary">
Find your symptom, and try the usual reasons in this order.

*Applies to: NSX 9.x · NSX 4.2*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "Who has the problem?" {shape: diamond}
a: "One VM:\nport, group,\nfirewall"
b: "VMs on two hosts:\ntunnel, MTU"
c: "Only outside:\nedge, BGP"
q -> a
q -> b
q -> c
```
## Before you begin

- **Access:** read rights in NSX Manager. For some checks, SSH to the host or edge
- **First look:** **Home → Alarms**. NSX often names the reason there
- **What changed?** Look at the last firewall and network changes
- **Commands** with more explanation: [Diagnostics](diagnostics.md)

!!! tip "Try Traceflow first"
    **Plan & Troubleshoot → Traffic Analysis → Traceflow**. It sends a test packet and shows where it stops. That saves most of the steps below.

## One VM Has No Network

1. Is the VM's network card **connected**, and on the right segment?
2. Inside the VM: is the address, the mask and the gateway right?
3. Does another VM on the **same segment and host** work?
4. Is the segment connected to a gateway? **Networking → Segments**
5. Does a firewall rule stop it? [Look on the host](diagnostics.md#4-firewall-on-the-host)

## VMs on the Same Host Work, on Other Hosts They Don't

That's nearly always the **tunnel** between the hosts.

- **Nothing gets through:** wrong VLAN for the tunnel, or a firewall blocks UDP 6081 (Geneve)
- **Ping works, but web pages or copies hang:** the MTU is too small somewhere. It must be at least 1600 on the **whole** way

Test both with `vmkping`: [Tunnels between hosts](diagnostics.md#3-tunnels-between-hosts).

## A Firewall Rule Does Nothing

1. Did you press **Publish**? Before that, nothing changes
2. Is the rule's state *Success*?
3. Does a rule **above** it match first? The first match wins
4. *Applied To*: is the VM in there?
5. Is the VM really in the group? **Inventory → Groups → View Members**. Look at the **IP addresses** too, not only the VMs
6. No address? Is VMware Tools running in the VM?
7. Is the VM on the exclusion list? Then no rule works for it

With the API you can ask who's in the group. `curl` asks for the password:

```bash
CA=/path/to/nsx-ca.pem   # the certificate of your NSX. Never skip the check
curl -s --cacert "$CA" -u admin "https://<nsx-manager>/policy/api/v1/infra/domains/default/groups/<group-id>/members/virtual-machines"
curl -s --cacert "$CA" -u admin "https://<nsx-manager>/policy/api/v1/infra/domains/default/groups/<group-id>/members/ip-addresses"
```

## An NSX Manager Is Down

**The VMs keep their network.** You only can't change anything.

1. On a manager that works: `get cluster status`
2. Is the disk full? `get filesystem-stats`
3. Is the VM running, with the right time and DNS?
4. One service is down? `get services`. Before you restart one, collect the logs

**Don't delete the broken manager** while a second one has problems. Two or three are down? Open a case with severity 1.

## Adding a Host to NSX Fails

Open **System → Fabric → Hosts**, and click the error. Usual reasons:

| Message is about | Look at |
|---|---|
| Installing software (VIB) | free space on the host, its version, and old NSX parts: `esxcli software vib list` |
| No address for the tunnel | the address pool is full, or DHCP doesn't answer |
| Connection | TCP 1234 and 1235 from the host to **all** managers |
| Network card | it's in use by another switch |

Repaired? Then use **Resolve** or *Retry*. Don't remove NSX from a host that has running VMs.

## No Way to the Outside

1. Is the edge up, and which one is active? `get high-availability status`
2. Is BGP *Established*? [What the states mean](diagnostics.md#5-edge-and-bgp)
3. Does the physical router get your networks? *Route advertisement* must be on, on **both** Tier-1 and Tier-0

## The Load Balancer Doesn't Answer

On the active edge:

```bash
get load-balancers status
get load-balancer <uuid> virtual-servers stats
```

- **Pool is down:** the health check fails. Can the edge reach the servers on this port?
- **Pool is up, but no answer:** the way back. The servers must answer **through** the load balancer, or you need SNAT

## Slow

- On the edge: `get dataplane cpu stats`. Near 100 % all the time? The edge is too small, or one connection takes everything
- On the host: compare two VMs on the same host with two on different hosts. That shows whether the network between them is the problem

## Verify resolution

- Traceflow shows *Delivered*, and the program works too
- The alarm is gone by itself
- You wrote down the reason and the change

## See also

- [NSX — Diagnostics](diagnostics.md)
- [NSX — Known Issues](known-issues.md)
- [NSX — Escalation](escalation.md)
- [NSX — Ports](../architecture/ports.md)
