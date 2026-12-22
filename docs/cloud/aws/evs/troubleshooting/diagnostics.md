---
tags:
  - aws
  - troubleshooting
  - diagnostics
  - vmware
description: "Diagnose Amazon EVS: follow a packet from VM to data center, use the EC2 serial console, read CloudTrail and collect log bundles."
---
# Amazon EVS: Diagnostics

<div class="kb-summary">
How to follow a problem through the layers and collect proof. Everything on this page only reads, except where it says so.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

vm: "VM"
t1: "Tier-1"
t0: "Tier-0"
rt: "VPC route table"
tgw: "Transit gateway"
dc: "Data center"

vm -> t1: "traceflow"
t1 -> t0: "traceflow"
t0 -> rt: "BGP, routes"
rt -> tgw: "flow logs"
tgw -> dc: "static routes"
```

## Before you begin

- Write down: from where, to where, which port, since when.
- Try with **one** VM and one target. Many at once confuse the result.
- All times in UTC. ESX and AWS logs use it too.

## Follow a packet

**1. Inside NSX: Traceflow**

Plan & Troubleshoot → Traffic Analysis → Traceflow. Choose the VM and the target address.

| Result | Meaning |
|---|---|
| Delivered | NSX is fine. Look at AWS |
| Dropped by a firewall rule | It shows the ID of the rule |
| Dropped by routing | No route on Tier-1 or Tier-0 |

**2. At the edge: BGP**

On the active Edge node, signed in as `admin`:

```text
get gateways
vrf <number of the Tier-0 service router>
get bgp neighbor summary
get route bgp
```

The state has to be `Estab`. Sign out again. Don't change anything on the Edge nodes that EVS made.

**3. In the VPC: flow logs**

Turn them on for the subnet if they aren't. This costs a little and changes nothing in the traffic.

```bash
aws ec2 describe-flow-logs --filter Name=resource-id,Values=<vpc-id> \
  --query 'FlowLogs[].[FlowLogId,FlowLogStatus,LogGroupName]' --output table
```

In CloudWatch Logs Insights:

```text
filter dstAddr = "10.20.1.15" and action = "REJECT"
| stats count(*) by srcAddr, dstPort, interfaceId
| sort by count(*) desc
```

`REJECT` in a VLAN subnet means the **network ACL**. Traffic inside NSX tunnels appears only as port 6081 between the hosts. The addresses of the VMs aren't visible there.

**4. Transit gateway**

```bash
aws ec2 search-transit-gateway-routes --transit-gateway-route-table-id <table-id> \
  --filters Name=route-search.longest-prefix-match,Values=<vm-ip> \
  --query 'Routes[].[DestinationCidrBlock,Type,State,TransitGatewayAttachments[0].ResourceId]' --output table
```

The result has to show the EVS VPC.

## The network between hosts

On an ESX host, with SSH turned on for this:

```bash
esxcli network ip interface ipv4 get
vmkping -I <vmk-of-vsan> <vsan-address-of-the-other-host>
vmkping ++netstack=vxlan -d -s 8472 <tep-address-of-the-other-host>
esxcli vsan cluster get
esxcli vsan health cluster list
```

If the small packet works and the large one doesn't, it's the MTU. If `Sub-Cluster Member Count` is lower than the number of hosts, the vSAN network is split. Then **don't change anything**, and call support.

## A host without a network

The EC2 serial console is the only way to the screen of an EVS host.

1. The right for it is off by default in the account. Turn it on (this is a change):

    ```bash
    aws ec2 get-serial-console-access-status
    aws ec2 enable-serial-console-access
    ```

2. In the EC2 console: choose the instance → Connect → EC2 serial console. **Only** connect. Don't use the menu "Instance state".
3. Press Enter. Sign in as `root`. The password is in Secrets Manager.
4. Read first:

    ```bash
    esxcli network nic list
    esxcli network ip interface ipv4 get
    esxcli system version get
    esxcli software vib list | grep -i -E 'ena|amz'
    ```

5. If the network driver is missing, the last update was probably made without the [EVS add-on](../operations/install-upgrade.md#the-evs-add-on). Replacing the host is usually faster than a repair.
6. Turn the serial console off again: `aws ec2 disable-serial-console-access`.

## Who changed something?

```bash
aws cloudtrail lookup-events --lookup-attributes AttributeKey=EventSource,AttributeValue=evs.amazonaws.com \
  --start-time 2026-12-20T00:00:00Z \
  --query 'Events[].[EventTime,EventName,Username]' --output table
```

For routes and network ACLs, use `ec2.amazonaws.com` and look for `ReplaceRoute`, `DeleteRoute`, `CreateNetworkAclEntry` and `StopInstances`. In vCenter: Monitor → Events. In NSX: System → Audit Logs.

## Collect logs

| System | How |
|---|---|
| ESX and vCenter | vCenter → Actions → Export System Logs. Choose only the hosts you need |
| NSX | System → Support Bundle |
| SDDC Manager 5.2.x | On the appliance: `sudo /opt/vmware/sddc-support/sos --help` shows the options |
| HCX | Administration → Troubleshooting → Technical Support Logs |

Do it **soon**. The logs overwrite themselves, on a busy host within hours. They can have names, addresses and more in them, so send them only through the upload of the support case.

## Sources

- [Troubleshoot hosts](https://docs.aws.amazon.com/evs/latest/userguide/troubleshoot-hosts.html)
- [Troubleshoot networking](https://docs.aws.amazon.com/evs/latest/userguide/troubleshoot-networking.html)
- [EC2 serial console](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-serial-console.html)

## See also

- [Common issues](common-issues.md)
- [Escalation](escalation.md)
