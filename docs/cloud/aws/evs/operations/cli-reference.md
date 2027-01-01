---
tags:
  - aws
  - operations
  - cli
  - vmware
description: "Command reference for Amazon EVS: aws evs, Route Server and route checks, PowerCLI for vSAN, and esxcli on the hosts."
---
# Amazon EVS: Commands

<div class="kb-summary">
The most useful commands for EVS, AWS networking, vSphere and ESX. The first tables only read. Commands that change something have their own table.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

q: "What do you\nwant to know?"
a: "aws evs"
e: "aws ec2"
p: "PowerCLI"
x: "esxcli"

q -> a: "environment, hosts,\nconnectors"
q -> e: "routes, server status"
q -> p: "VMs, vSAN, cluster"
q -> x: "one single host"
```

## Before you begin

```bash
aws --version                 # version 2
aws sts get-caller-identity   # the right account?
aws configure get region      # the right Region?
export ENV_ID=<env-id>
```

`aws: error: argument command: Invalid choice` means that your AWS CLI is too old for `evs`.

## Read EVS

| Task | Command |
|---|---|
| All environments | `aws evs list-environments` |
| One environment | `aws evs get-environment --environment-id $ENV_ID` |
| Hosts | `aws evs list-environment-hosts --environment-id $ENV_ID` |
| VLAN subnets | `aws evs list-environment-vlans --environment-id $ENV_ID` |
| Connectors | `aws evs list-environment-connectors --environment-id $ENV_ID` |
| VCF and ESX versions | `aws evs get-versions` |

Useful short forms:

```bash
# State, status, and only the checks that aren't good
aws evs get-environment --environment-id $ENV_ID \
  --query 'environment.[environmentState,environmentStatus,checks[?result!=`PASSED`]]'

# Hosts as a table
aws evs list-environment-hosts --environment-id $ENV_ID \
  --query 'environmentHosts[].[hostName,ipAddress,hostState,instanceType,ec2InstanceId]' --output table

# VLAN subnets
aws evs list-environment-vlans --environment-id $ENV_ID \
  --query 'environmentVlans[].[functionName,vlanId,cidr,subnetId,vlanState]' --output table

# Names of the appliances (VCF 5.2.x)
aws evs get-environment --environment-id $ENV_ID --query 'environment.vcfHostnames'
```

## Change EVS

| Task | Command | Attention |
|---|---|---|
| Add a host | `aws evs create-environment-host` | Costs start. [Steps](procedures.md#add-a-host) |
| Delete a host | `aws evs delete-environment-host` | Only after decommissioning. [Steps](procedures.md#remove-a-host) |
| Add a connector | `aws evs create-environment-connector` | Read-only account |
| Change a connector | `aws evs update-environment-connector` | |
| Address of the ESX add-on | `aws evs get-depot-url --environment-id <id>` | The output has a token in it |
| Elastic IP address for HCX | `aws evs associate-eip-to-vlan` | Only for the `hcx` VLAN |
| Delete the environment | `aws evs delete-environment` | No way back |

`create-environment` has many fields. Use a file, as shown in [Deploy](../deploy/index.md#5-create-the-environment).

## Network

```bash
# BGP to the Tier-0 gateway
aws ec2 describe-route-server-peers \
  --query 'RouteServerPeers[].[RouteServerPeerId,PeerAddress,State,BgpStatus.Status]' --output table

# Routes that came from NSX
aws ec2 describe-route-tables --filters Name=vpc-id,Values=<vpc-id> \
  --query 'RouteTables[].[RouteTableId,Routes[?Origin==`Advertisement`].DestinationCidrBlock]'

# Is a subnet linked to a route table? An empty list means: only to the main table
aws ec2 describe-route-tables --filters Name=association.subnet-id,Values=<subnet-id> \
  --query 'RouteTables[].RouteTableId'

# Which route does the transit gateway take for an address?
aws ec2 search-transit-gateway-routes --transit-gateway-route-table-id <table-id> \
  --filters Name=route-search.longest-prefix-match,Values=<vm-ip>
```

## Server status

```bash
aws ec2 describe-instance-status --include-all-instances --instance-ids <instance-id> \
  --query 'InstanceStatuses[].[SystemStatus.Status,InstanceStatus.Status,Events]'
```

## PowerCLI

```powershell
Connect-VIServer vcenter.evs.example.com      # asks for the password

# Hosts and their versions
Get-VMHost | Sort-Object Name | Select-Object Name, ConnectionState, Version, Build

# vSAN: space, health, and what is resyncing
$c = Get-Cluster '<cluster>'
Get-VsanSpaceUsage -Cluster $c | Select-Object CapacityGB, FreeSpaceGB
Test-VsanClusterHealth -Cluster $c | Select-Object OverallHealthStatus, OverallHealthDescription
(Get-VsanResyncingComponent -Cluster $c | Measure-Object).Count

# VMs that don't follow their storage policy
Get-VM | Get-SpbmEntityConfiguration | Where-Object ComplianceStatus -ne 'compliant'

# Old snapshots
Get-VM | Get-Snapshot | Where-Object Created -lt (Get-Date).AddDays(-3) | Select-Object VM, Name, Created, SizeGB

Disconnect-VIServer -Confirm:$false
```

Commands for disk groups are of no use here: vSAN ESA has none.

## On an ESX host

SSH is off by default. Turn it on for the work, and off again afterwards.

| Task | Command |
|---|---|
| Version | `esxcli system version get` |
| Time | `esxcli system ntp get` |
| vSAN membership | `esxcli vsan cluster get` |
| vSAN health | `esxcli vsan health cluster list` |
| Resync | `esxcli vsan debug resync summary get` |
| Addresses | `esxcli network ip interface ipv4 get` |
| Test with a full packet | `vmkping -I <vmk> -d -s <size> <address>` |
| NSX tunnel test | `vmkping ++netstack=vxlan <address-of-the-other-tep>` |

For `vmkping -s`, take the MTU minus 28. For the NSX tunnels with MTU 8500, that's 8472.

## Sources

- [aws evs](https://docs.aws.amazon.com/cli/latest/reference/evs/index.html)
- [describe-route-server-peers](https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-route-server-peers.html)
- [Origin of a route](https://docs.aws.amazon.com/boto3/latest/reference/services/ec2/route/origin.html)
- [NSX Edge and Route Server design](https://docs.aws.amazon.com/evs/latest/userguide/plan-nsx-design.html)

## See also

- [Scripts](scripts.md)
- [PowerCLI](../../../../virtualization/vmware/products/powercli/index.md)
