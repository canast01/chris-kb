---
tags:
  - aws
  - networking
description: "Amazon Route 53: alias records, failover with health checks, private zones, DNS between office and AWS, and safe changes."
---
# AWS Route 53

<div class="kb-summary">
Route 53 is the DNS service of AWS. It answers names on the internet and inside your VPCs, and can switch to another site if a health check fails. Lower the TTL before you change something important.

*Applies to: Amazon Route 53 · AWS CLI v2*
</div>

```d2
direction: right

u: "User asks\nwww.example.com"
r: "Route 53"
h: "Health check"
a: "Primary site"
b: "Second site"

u -> r
h -> a: "tests every\n30 seconds"
h -> r: "healthy?"
r -> a: "yes"
r -> b: "no" {style.stroke-dash: 4}
```

## Alias or CNAME?

| | Alias | CNAME |
|---|---|---|
| Points to | AWS resources, such as load balancers, CloudFront or S3 websites | Any name |
| Also for `example.com` itself | **Yes** | No |
| Costs of requests | Free for AWS resources | Normal |

Use an alias for AWS resources. Never enter the IP address of a load balancer, because it changes.

## Routing

| Policy | Use |
|---|---|
| Simple | One target |
| Failover | Primary and second site |
| Weighted | Send 5 % to a new version |
| Latency | The fastest Region for the user |
| Geolocation | By country, for example for legal reasons. Also set a *default* |

## Failover

1. Create a health check for the **primary** site. It has to be reachable from the internet. Allow the addresses of the Route 53 checkers in the firewall.
2. Create two records with the same name: *Primary* with the health check, and *Secondary*.
3. For alias records, turn on **Evaluate target health**.
4. Use a TTL of 60 seconds.

```bash
aws route53 list-health-checks --query 'HealthChecks[].[Id,HealthCheckConfig.FullyQualifiedDomainName,HealthCheckConfig.Type]' --output table
aws route53 get-health-check-status --health-check-id <id> --query 'HealthCheckObservations[].StatusReport.Status'
```

If **all** records are unhealthy, Route 53 answers as if all were healthy. For private addresses, base the health check on a CloudWatch alarm. Some programs keep an address longer than the TTL, so test the switch.

## Change a record safely

```bash
# Save all first
aws route53 list-resource-record-sets --hosted-zone-id <zone-id> > zone-backup.json

aws route53 change-resource-record-sets --hosted-zone-id <zone-id> --change-batch '{
  "Changes": [{"Action": "UPSERT", "ResourceRecordSet":
    {"Name": "app.example.com", "Type": "A", "TTL": 300, "ResourceRecords": [{"Value": "203.0.113.10"}]}}]}'
aws route53 get-change --id <change-id> --query ChangeInfo.Status       # wait for INSYNC
```

1. Lower the TTL to 60 seconds, and wait as long as the **old** TTL lasts.
2. Change the record and test it.
3. Raise the TTL again.

## Private zones

A private zone only answers inside the VPCs that are connected to it. If a private and a public zone have the same name, the private one wins inside. A name that's missing there gives `NXDOMAIN`, even if it exists on the internet. This surprises many people.

## Office and AWS

| Direction | Needs |
|---|---|
| Office asks for names in AWS | Resolver **inbound** endpoint. The DNS server of the office forwards to it |
| AWS asks for names of the office | Resolver **outbound** endpoint and a rule for `corp.example.com` |

Both need port 53, TCP **and** UDP, in the security groups and at the office firewall.

## Problems

```bash
dig app.example.com                                  # what does my DNS server say?
dig app.example.com @<name-server-of-the-zone>       # what does Route 53 say?
dig example.com NS +short                            # does the registrar use the right name servers?
```

| What you see | Cause |
|---|---|
| Works at Route 53, but not for users | Wrong name servers at the registrar, or the old answer is still cached |
| `NXDOMAIN` only inside the VPC | Private zone with the same name |
| `SERVFAIL` | DNSSEC is wrong, or the target of a forwarding rule doesn't answer |
| Private name isn't found | The VPC isn't connected to the zone, or its [DNS settings](../vpc/index.md#two-dns-settings) are off |

General help is on the [DNS page](../../../../networking/protocols/dns/index.md).

!!! danger "Names that point to nothing"
    If you delete an S3 website, an IP address or a cloud service, delete its DNS record **first**. Otherwise somebody else can take over the address and use your name.

## Sources

- [Routing policies](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/routing-policy.html)
- [Health checks and failover](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/dns-failover.html)
- [Resolver](https://docs.aws.amazon.com/Route53/latest/DeveloperGuide/resolver.html)

## See also

- [Load balancer](../elastic-load-balancer/index.md)
- [VPC](../vpc/index.md)
