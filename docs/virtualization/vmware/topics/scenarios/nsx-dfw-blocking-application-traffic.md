---
tags:
  - scenarios
  - vmware
  - nsx
description: "An app stops working because of the NSX distributed firewall: prove it, find the rule, and make the smallest safe fix."
---
# NSX DFW Blocking Application Traffic

<div class="kb-summary">
An app can't connect, and the NSX firewall may be the cause. Prove it first, find the exact rule, then fix only that.

*Applies to: NSX 4.x, checked against Broadcom's NSX guides and support articles*
</div>

The *distributed firewall* (DFW) checks traffic at each VM's network adapter, on the ESXi host. **Both the source and the destination VM are checked.** Traffic can leave one VM and still be blocked at the other.

```d2
direction: down

a: "App can't connect"
b: "Traceflow with\nthe real port"
c: "Dropped by\na firewall rule?" {shape: diamond}
d: "Not the DFW. Check routing,\nthe VM and the app"
e: "Which rule?" {shape: diamond}
f: "Default rule: no allow\nrule matched"
g: "Another rule: wrong group,\nport or order"
h: "Are both VMs in\nthe right groups?" {shape: diamond}
i: "Fix the NSX tag"
j: "Ask security to approve\na small rule change"
k: "Publish, then test"

a -> b
b -> c
c -> d: no
c -> e: yes
e -> f
e -> g
f -> h
g -> h
h -> i: no
h -> j: yes
i -> k
j -> k
```

## Step 1: Prove it's the firewall

Run **Plan & Troubleshoot → Traceflow** from the source VM to the destination, with the **real protocol and port**. A ping test doesn't tell you anything about port 443.

If the result says **Dropped** with the reason `FW_RULE`, write down the **rule ID** ([KB 441571](https://knowledge.broadcom.com/external/article/441571)). If it's delivered, the DFW isn't blocking that packet. Look at the VM's own firewall and the app.

## Step 2: Look at the rule

In **Security → Distributed Firewall**, search for the rule ID.

| Rule | What it means |
|---|---|
| **Default Layer 3 rule** (ID 2) | No earlier rule allowed the traffic. A rule is missing, or a VM isn't in the group |
| A rule with **Drop** or **Reject** | Someone blocked it on purpose, or the group is too wide |
| An allow rule exists, but **lower** in the list | The first match wins. Something above it matched |

To see the rules that a VM **really** has, log in to its ESXi host:

```bash
# Find the filter name of the VM: it looks like nic-1234567-eth0-vmware-sfw.2
summarize-dvfilter | grep -A 10 <vm-name>

# Show its rules, then the same rules with counters
vsipioctl getrules -f <filter-name>
vsipioctl getrules -f <filter-name> -s
```

If your rule isn't in that list, check three things: is it **published**, does **Applied To** include this VM, and is the VM in the **exclusion list**? VMs in the exclusion list aren't filtered at all ([KB 410529](https://knowledge.broadcom.com/external/article/410529)).

## Step 3: Read the log

If the rule has logging switched on, each new connection is written on the ESXi host ([NSX firewall log guide](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-1/administration-guide/security/distributed-firewall/firewall-packet-logs.html)):

```bash
grep <vm-ip-address> /var/log/dfwpktlogs.log | tail -20
```

```text title="Example of a blocked connection"
2018-07-03T19:46:02.338Z 7396c504 INET match DROP mainrs/1024 OUT 52 TCP 192.168.4.3/49676->192.168.4.4/135 SEW
```

Here, rule **1024** dropped traffic to port **135**. **An empty log doesn't prove that nothing is blocked.** Logging is set for each rule, and may be off. The counters in NSX Manager are also up to about 15 minutes behind ([KB 412847](https://knowledge.broadcom.com/external/article/412847)).

## Step 4: Check the groups

Open the group used by the rule, then **View Members**. Is the VM there?

**NSX groups use NSX tags, not vCenter tags.** They are separate, and nothing copies one to the other. A VM that is only tagged in vCenter won't join the group ([KB 446869](https://knowledge.broadcom.com/external/article/446869)).

To fix a missing tag: **Inventory → Virtual Machines → the VM → Edit → add the tag and scope**. Find every rule that uses that tag first, because **a tag can open or block access straight away**.

## Step 5: Make the smallest fix

1. Agree the change with the app owner and the security team: exact source, destination and port.
2. Write down the current state. NSX also saves an *auto draft* of each change by default ([NSX drafts guide](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/firewall-drafts.html)).
3. Fix the group, or add **one narrow rule** in the right place.
4. Set **Applied To** to the VMs involved: source **and** destination.
5. **Publish**, then run Traceflow again.

!!! danger "Don't do this"
    - **Don't add an Any-to-Any allow rule** as a quick fix. It opens everything, and people forget to remove it.
    - **Don't put the VM in the exclusion list.** That removes all DFW protection from it.
    - **Don't publish an old draft without reading it.** It replaces the whole firewall configuration, including other people's changes ([NSX drafts guide](https://techdocs.broadcom.com/us/en/vmware-cis/nsx/vmware-nsx/4-2/firewall-drafts.html)).

## If you need a packet capture

```bash
esxcli network vm list
esxcli network vm port list -w <world-id>
pktcap-uw --switchport <port-id> --capture VnicTx,VnicRx -o - | tcpdump-uw -r - -enn
```

This shows traffic at the VM's network adapter ([KB 341568](https://knowledge.broadcom.com/external/article/341568)). Stop it with **Ctrl+C**. Captures can contain private data, so get approval first.

## Verify

- [ ] Traceflow shows **Delivered** for the real port
- [ ] The app owner confirms that the app works
- [ ] Traffic that **should** be blocked is still blocked
- [ ] Extra logging is switched off again, and the change is recorded

## Prevent it

- Add the NSX tag as a step when you build a VM
- Switch on logging for narrow app rules. For the default rule, use it only while you troubleshoot
- Test rule changes with Traceflow before you close the change

## See also

- [Microsegmentation rollout](nsx-microsegmentation-rollout.md)
- [NSX connectivity broken](nsx-connectivity-broken.md)
- [NSX Procedures](../../products/nsx/operations/procedures.md)
- [Scenarios](index.md)
