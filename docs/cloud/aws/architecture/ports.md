---
tags:
  - aws
  - architecture
  - cloud
  - networking
  - firewall
  - ports
  - security-groups
description: "Ports for AWS: access to the API, Systems Manager, load balancers, databases, file systems, directory services, and VPN, with commands to test them."
---
# AWS: Ports and Network Requirements

<div class="kb-summary">
The AWS API needs only port 443 to the outside. Servers don't need an open port 22 or 3389 if you use Session Manager.

*Applies to: AWS VPC, EC2, load balancers, RDS, EFS, FSx, Site-to-Site VPN*
</div>

```d2
direction: right

i: "Internet"
o: "Your office"
l: "Load balancer"
s: "Servers"
d: "Database"
e: "Endpoints\nssm, ssmmessages"

i -> l: "443"
l -> s: "port of the app"
s -> d: "for example 5432"
s -> e: "443"
o -> s: "VPN: UDP 500, 4500, ESP"
```

## Before you begin

- A **security group** knows connections. An answer is always allowed.
- A **network ACL** doesn't. There you also have to allow the answers, on the ports 1024 to 65535.
- Use a security group as the source instead of addresses wherever you can.

## From your network to AWS

| Port | Target | Use |
|---|---|---|
| TCP 443 | `*.amazonaws.com`, `*.api.aws` | API, CLI, Terraform |
| TCP 443 | `*.console.aws.amazon.com`, `*.signin.aws.amazon.com`, `*.awsapps.com` | Console and sign-in |

If your firewall works with addresses, use the official list [ip-ranges.json](https://docs.aws.amazon.com/vpc/latest/userguide/aws-ip-ranges.html). It changes often, so load it automatically.

## Systems Manager

Only **outgoing**, from the server:

| Port | Target | Needed |
|---|---|---|
| TCP 443 | `ssm.<region>.amazonaws.com` | Always |
| TCP 443 | `ssmmessages.<region>.amazonaws.com` | Always |
| TCP 443 | `ec2messages.<region>.amazonaws.com` | Only for agents before 3.3.40.0. Doesn't exist in Regions from 2024 on |
| TCP 443 | `s3.<region>.amazonaws.com` | Patches and logs |

Without internet access, use [VPC endpoints](../networking/vpc-endpoints/index.md). Their security group has to allow 443 **from** the servers.

## Login without Systems Manager

| Port | Use | Allow from |
|---|---|---|
| TCP 22 | SSH | Only VPN or a jump server, never `0.0.0.0/0` |
| TCP 3389 | Remote Desktop | The same |

## Load balancers

| From | To | Port |
|---|---|---|
| Internet | Load balancer | TCP 443, and 80 only to redirect |
| Load balancer | Servers | Port of the app **and** of the health check |

## Databases, cache and files

| Service | Port |
|---|---|
| MySQL, MariaDB, Aurora MySQL | TCP 3306 |
| PostgreSQL, Aurora PostgreSQL | TCP 5432 |
| SQL Server | TCP 1433 |
| Oracle | TCP 1521 |
| DocumentDB | TCP 27017 |
| ElastiCache (Valkey, Redis OSS) | TCP 6379 |
| EFS | TCP 2049 |
| FSx for Windows | TCP 445, for administration TCP 5985 |

## AD Connector to your domain controllers

| Port | Use |
|---|---|
| TCP and UDP 53 | DNS |
| TCP and UDP 88 | Kerberos |
| TCP and UDP 389 | LDAP |

FSx for Windows and joining a domain need more ports, such as 445, 135, 464 and 49152 to 65535. See [Active Directory ports](../../../compute/windows-server/active-directory/index.md).

## Site-to-Site VPN

| Protocol | Use |
|---|---|
| UDP 500 | IKE |
| IP protocol 50 (ESP) | Encrypted data |
| UDP 4500 | If your device is behind NAT |
| TCP 179 | BGP, **inside** the tunnel |

Allow this for the outside addresses of **both** tunnels. BGP on Direct Connect also uses TCP 179.

## Verify

```bash
# From your network. Any HTTP number means that the way is open
curl -s -o /dev/null -w "%{http_code}\n" --max-time 5 https://ec2.eu-west-1.amazonaws.com/

# On a server. The endpoint should have a private address if you use VPC endpoints
dig +short ssm.eu-west-1.amazonaws.com
nc -zv -w 3 <database-name> 5432

# Which rules does a security group have?
aws ec2 describe-security-group-rules --filters Name=group-id,Values=<group-id> \
  --query 'SecurityGroupRules[].[IsEgress,IpProtocol,FromPort,ToPort,CidrIpv4||ReferencedGroupInfo.GroupId]' --output table
```

A **timeout** means that a firewall or a route is missing. **Connection refused** means that the way is open, but no program is listening.

## Sources

- [Systems Manager endpoints](https://docs.aws.amazon.com/systems-manager/latest/userguide/troubleshooting-ssm-agent.html)
- [VPN firewall rules](https://docs.aws.amazon.com/vpn/latest/s2svpn/FirewallRules.html)
- [AD Connector](https://docs.aws.amazon.com/directoryservice/latest/admin-guide/prereq_connector.html)

## See also

- [Security groups](../networking/security-groups/index.md)
- [Amazon EVS ports](../evs/architecture/ports.md)
