---
title: iSCSI
tags:
  - networking
description: "iSCSI explained: block storage over a normal network, how a server connects, network design, jumbo frames, CHAP, and the everyday commands."
---

# iSCSI

<div class="kb-summary">
iSCSI gives servers disks over a normal Ethernet network. It works as well as the network under it, so plan two separate paths and test them.

*Applies to: Linux with open-iscsi · Windows Server 2019 to 2025 · VMware ESXi 8*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="initiators/"><strong>Initiators</strong><span>Set up the server: Linux, Windows and ESXi.</span></a>
<a class="kb-card" href="targets/"><strong>Targets</strong><span>The storage side: portals, discovery and access.</span></a>
<a class="kb-card" href="sessions/"><strong>Sessions</strong><span>Log in, reconnect, timeouts, and safe logout.</span></a>
<a class="kb-card" href="multipathing/"><strong>Multipathing</strong><span>Two paths to every disk, on each system.</span></a>
<a class="kb-card" href="troubleshooting/"><strong>Troubleshooting</strong><span>From the network to the disk, step by step.</span></a>
</div>

## In one picture

```d2
shape: sequence_diagram

i: "Initiator (server)"
t: "Target (storage, TCP 3260)"

i -> t: "Discovery: which targets do you have?"
t -> i: "Names (IQN) and addresses"
i -> t: "Login with my IQN, and CHAP if needed"
t -> i: "Accepted: a session starts"
i -> t: "Which LUNs may I use?"
t -> i: "Those assigned to your IQN"
i -> t: "Same again over the second network"
```


## Terms

| Term | Meaning |
|---|---|
| Initiator | The server that uses the storage |
| Target | The storage system that offers it |
| IQN | The name of an initiator or target, such as `iqn.2024-01.com.example:server01` |
| Portal | Address and port of a target, usually TCP 3260 |
| LUN | One disk inside a target |
| Session | One connection between an initiator and a target |

An IQN has the form `iqn.<year-month>.<reversed domain>:<any name>`. The date is a month in which you owned the domain.

## Design rules

1. **Two networks:** two network cards, two switches, two subnets.
2. No other traffic in these networks, and no gateway if you don't need routing.
3. **Don't use link aggregation (LACP) for the paths.** Multipathing does this job better.
4. iSCSI isn't encrypted, and CHAP only checks who logs in. So keep the network separate, or use IPsec.
5. **Jumbo frames** (MTU 9000) are optional. They only help if **every** device on the way has them. If one doesn't, you get hanging disks that are hard to explain.

## Everyday commands

```bash
# Linux
iscsiadm -m session                     # connections now
iscsiadm -m node                        # known targets
multipath -ll                           # paths of each disk
```

```powershell
# Windows
Get-IscsiSession | Select-Object TargetNodeAddress, IsConnected, IsPersistent
mpclaim -s -d
```

```bash
# ESXi
esxcli iscsi session list
esxcli storage core path list
```
