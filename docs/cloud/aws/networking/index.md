---
tags:
  - aws
  - networking
description: "AWS networking in plain words: how VPC, subnets, routes, gateways and firewalls fit together, and where to look when a connection fails."
---
# AWS Networking

<div class="kb-summary">
A VPC is your own network in AWS. Routes decide where traffic goes, and security groups decide whether it's allowed. If a connection fails, check these two first.

*Applies to: Amazon VPC*
</div>

```d2
direction: right

i: "Internet"
v: "VPC 10.20.0.0/16" {
  pub: "Public subnet\nload balancer, NAT gateway"
  app: "Private subnet\napplication"
  db: "Private subnet\ndatabase"
  pub -> app -> db
}
e: "VPC endpoint"
s: "S3 and other\nAWS services"
o: "Office"

i -> v.pub: "internet gateway"
v.app -> e -> s
o -> v.app: "VPN or\nDirect Connect"
```

## A connection fails

Go along the way of a packet:

1. **Name**: does DNS return the right address? See [Route 53](route-53/index.md)
2. **Route**: is there a way there, and one back? See [Route tables](route-tables/index.md)
3. **Security group** at the target: is the port open for the source? See [Security groups](security-groups/index.md)
4. **Network ACL**: only if somebody changed it. See [Network ACLs](network-acls/index.md)
5. **Server**: does the program listen on this port? `ss -tlnp`

A **timeout** usually means that a firewall or a route is wrong. **Connection refused** means that the server was reached, but no program is listening.

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="vpc/"><strong>VPC</strong><span>Plan addresses and connect networks.</span></a>
<a class="kb-card" href="subnets/"><strong>Subnets</strong><span>Public, private, sizes and free addresses.</span></a>
<a class="kb-card" href="route-tables/"><strong>Route tables</strong><span>Which way does the traffic take?</span></a>
<a class="kb-card" href="internet-gateway/"><strong>Internet gateway</strong><span>The way from and to the internet.</span></a>
<a class="kb-card" href="nat-gateway/"><strong>NAT gateway</strong><span>To the internet from private subnets.</span></a>
<a class="kb-card" href="security-groups/"><strong>Security groups</strong><span>The firewall at each server.</span></a>
<a class="kb-card" href="network-acls/"><strong>Network ACLs</strong><span>The firewall at the subnet.</span></a>
<a class="kb-card" href="vpc-endpoints/"><strong>VPC endpoints</strong><span>AWS services without the internet.</span></a>
<a class="kb-card" href="elastic-load-balancer/"><strong>Load balancers</strong><span>Types, health checks and 502, 503, 504.</span></a>
<a class="kb-card" href="route-53/"><strong>Route 53</strong><span>DNS, failover and private zones.</span></a>
<a class="kb-card" href="vpc-flow-logs/"><strong>VPC Flow Logs</strong><span>See what was allowed or blocked.</span></a>
</div>
