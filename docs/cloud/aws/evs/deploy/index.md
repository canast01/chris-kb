---
tags:
  - aws
  - deployment
  - vmware
search:
  boost: 1.5
description: "Step by step: prepare AWS for Amazon EVS, create an environment with VCF 5.2.x or 9.x, link the route tables, connect the data center and check the result."
---
# Deploy Amazon EVS

<div class="kb-summary">
Most of the work comes before you create the environment: addresses, DNS, routes, quotas and licences. A mistake in these values means that you have to delete everything and start again.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: down

acc: "1. Account:\nsupport plan, quotas"
net: "2. VPC, NAT, DHCP"
dns: "3. DNS records"
rs: "4. Route Server"
env: "5. Create the\nenvironment"
q: "VCF version?" {shape: diamond}
v5: "EVS installs VCF"
v9: "Add hosts and\ninstall VCF yourself"
rt: "6. Link the\nroute tables"
con: "7. Connect the\ndata center"
ok: "8. Check"

acc -> net -> dns -> rs -> env -> q
q -> v5: "5.2.x"
q -> v9: "9.x"
v5 -> rt
v9 -> rt: "link them before\nyou install"
rt -> con -> ok
```

## Before you begin

| You need | Why |
|---|---|
| A finished [address plan](../architecture/design-standards.md#address-plan) | The subnets can't be changed later |
| An AWS support plan for business use | EVS doesn't work without it |
| VCF subscription, keys and site ID | Needed at creation for 5.2.x |
| Approval for the costs | Hosts cost money from the first minute |
| An administrator role | [Which rights](../security/access-control.md) |

**Which way?**

| Way | VCF | Good when |
|---|---|---|
| EVS-deployed | 5.2.x | You need VCF 5.2 |
| EVS Deployment Orchestrator (EDO) | 9.x | You want VCF 9 without doing every step by hand |
| Self-deployed by hand | 9.x | You need settings that EDO doesn't have |

This page shows the EVS-deployed way in detail, and what's different for VCF 9.x.

## 1. Account and quotas

```bash
aws service-quotas list-service-quotas --service-code evs --query 'Quotas[].[QuotaName,Value]' --output table
aws service-quotas get-service-quota --service-code ec2 --quota-code L-1216C47A --query 'Quota.[QuotaName,Value]'
```

The second quota counts **vCPUs**, not servers. Four i4i.metal need 4 × 128 = **512**. Add 128 for a spare host.

```bash
aws service-quotas request-service-quota-increase --service-code ec2 --quota-code L-1216C47A --desired-value 640
```

This can take days. Also ask for a **Capacity Reservation** for your server type and zone. A quota is only permission. It doesn't mean that AWS has a free server.

## 2. Network

1. Create a VPC (/20 is a good size) and turn on DNS resolution and DNS host names.
2. Create the service access subnet in your zone.
3. Create a public subnet with an internet gateway and a **NAT gateway**. EVS needs it to reach the internet.
4. Create a DHCP option set with your domain name, two DNS servers and the time server `169.254.169.123`. Link it to the VPC.
5. In the **main** route table, add the routes to your DNS servers and the data center. During creation, EVS uses only this table.
6. Check the [ports](../architecture/ports.md).

```bash
aws ec2 create-dhcp-options --dhcp-configurations \
  "Key=domain-name,Values=evs.example.com" \
  "Key=domain-name-servers,Values=10.10.0.10,10.10.0.11" \
  "Key=ntp-servers,Values=169.254.169.123"
aws ec2 associate-dhcp-options --dhcp-options-id <dopt-id> --vpc-id <vpc-id>
```

## 3. DNS

Every host and every VMware appliance needs **two** records: name to address (A) and address to name (PTR).

| Needs a record | VCF 5.2.x: when |
|---|---|
| 4 ESX hosts | Before creation |
| vCenter, SDDC Manager, Cloud Builder | Before creation |
| 3 NSX Managers and their shared address | Before creation |
| 2 NSX Edge nodes | Before creation |

For VCF 9.x you can make them after the environment exists, but before you add the hosts. Test **both** directions from a server in the VPC:

```bash
nslookup esx01.evs.example.com 10.10.0.10
nslookup 10.10.1.11 10.10.0.10
```

Wrong or missing PTR records are a common reason for a failed creation.

## 4. Route Server

1. Create the Route Server with an AWS number (ASN), for example `65022`, and link it to the VPC.
2. Create **two endpoints**, both in the service access subnet.
3. Create two peers. Use free addresses from the range that you plan for `nsxUplink`, and the ASN of NSX, for example `65000`. For VCF 9.x, AWS recommends four peers.
4. Turn on propagation for the route table of the service access subnet. The table needs at least one linked subnet.
5. In the security group of the endpoints, allow TCP 179.
6. Turn on persistent routes, with 1 to 5 minutes.

The peers show **down** until the environment runs. That's normal.

## 5. Create the environment

The easiest way is the EVS console, because it checks many values. For the command line, put the values into files, so that keys don't end up in your command history.

```bash
aws evs get-versions
aws evs create-environment --generate-cli-skeleton > evs.json
chmod 600 evs.json
```

Fill in the file. The most important fields for VCF 5.2.x:

| Field | Value |
|---|---|
| `vcfVersion` | `VCF-5.2.2` |
| `vpcId`, `serviceAccessSubnetId` | From step 2 |
| `initialVlans` | The 10 ranges |
| `hosts` | 4 entries: `hostName`, `keyName`, `instanceType` |
| `connectivityInfo` | The two Route Server peers |
| `vcfHostnames` | The names from step 3 |
| `licenseInfo`, `siteId` | From Broadcom |
| `termsAccepted` | `true` |

A second person should check the 10 ranges. Then:

```bash
aws evs create-environment --cli-input-json file://evs.json
aws evs get-environment --environment-id <env-id> --query 'environment.[environmentState,stateDetails]'
```

Wait for `CREATED`. If you get `CREATE_FAILED`, read `stateDetails`, fix the cause, delete the environment and create it again. Then delete `evs.json`, because it has the licence keys in it.

### What's different for VCF 9.x

1. Create the environment with `vcfVersion` set to `SELF_DEPLOYED`. Leave out `licenseInfo`, `hosts`, `vcfHostnames`, `siteId` and `connectivityInfo`.
2. Link the route tables (step 6). The installation needs them.
3. Add the DNS records, then [add the hosts](../operations/procedures.md#add-a-host). Billing for them starts now.
4. Run the VCF Installer.
5. In NSX, create the Edge cluster, the Tier-0 gateway and BGP to the Route Server.
6. Create the [connector](../operations/procedures.md#create-a-connector) to VCF Operations.

## 6. Link the route tables

Do this for **every** VLAN subnet. Until you do, NSX has no connection.

```bash
aws evs list-environment-vlans --environment-id <env-id> \
  --query 'environmentVlans[].[functionName,vlanId,cidr,subnetId]' --output table
aws ec2 associate-route-table --route-table-id <rtb-id> --subnet-id <vlan-subnet-id>
```

If you made your own network ACL, link it to the subnets now as well.

## 7. Connect the data center

Follow [Connect the data center](../architecture/integrations.md#connect-the-data-center). Don't forget the static routes for the VM networks.

## 8. Check

| Check | Good |
|---|---|
| `environmentStatus` | `PASSED` |
| Hosts in vCenter | All connected |
| vSAN: Monitor → vSAN → Skyline Health | Green |
| NSX: System → Fabric → Hosts | All `Success` |
| Route Server peers | BGP is up |
| VPC route table | Shows the VM networks |
| Test VM on a new segment | Reaches DNS, the internet and the data center |

```bash
aws evs get-environment --environment-id <env-id> --query 'environment.[environmentStatus,checks]'
aws ec2 describe-route-server-peers --query 'RouteServerPeers[].[RouteServerPeerId,PeerAddress,BgpStatus.Status]' --output table
```

A few vSAN checks for ESA hardware can fail on EVS although everything works. See [Known issues](../troubleshooting/known-issues.md).

## After the setup

1. Find the passwords: the **Management appliances** tab in the EVS console shows the secret of each appliance. Open it in the Secrets Manager console.
2. [Change the passwords](../operations/procedures.md#change-a-password) and update the secrets.
3. Set up [backup](../operations/backup-restore.md) **before** the first real VM.
4. Set up the [alerts](../operations/health-checks.md#alert-planned-maintenance).
5. Connect vCenter to [your directory](../security/authentication.md).
6. Replace the certificates with your own.
7. Only then, install HCX and move the first test VM.

## Sources

- [Deployment prerequisite checklist](https://docs.aws.amazon.com/evs/latest/userguide/evs-deployment-prereq-checklist.html)
- [Choose how to deploy](https://docs.aws.amazon.com/evs/latest/userguide/deploy-overview.html)
- [Self-deployed mode](https://docs.aws.amazon.com/evs/latest/userguide/getting-started-self-deployed.html)
- [NSX Edge and Route Server design](https://docs.aws.amazon.com/evs/latest/userguide/plan-nsx-design.html)
- [Supported network configurations](https://docs.aws.amazon.com/evs/latest/userguide/plan-network-supported.html)

## See also

- [Design](../architecture/design-standards.md)
- [Common issues](../troubleshooting/common-issues.md)
