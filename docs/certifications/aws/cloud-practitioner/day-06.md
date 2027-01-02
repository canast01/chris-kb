---
tags:
  - aws
  - certifications
description: "AWS CLF-C02 day 6: VPC, subnets, security groups, NACLs, VPN, Direct Connect, Route 53 and CloudFront, with 50 questions."
---
# CLF-C02 Day 6 — Networking

<div class="kb-summary">
Your own network at AWS, its two firewalls, and the ways in and out.

*Applies to: AWS Certified Cloud Practitioner (CLF-C02). Facts checked on 2026-12-31*
</div>

## Learn First

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
i: "Internet"
g: "Internet gateway"
p: "Public subnet\nload balancer, NAT gateway"
v: "Private subnet\nservers, databases"
i <-> g <-> p
v -> p: "only outward,\nvia NAT"
```

**The two firewalls: the exam asks this often**

| | Security group | NACL |
|---|---|---|
| Protects | One server | The whole subnet |
| Rules | Allow only | Allow **and** deny |
| Answers | Come back by themselves (stateful) | Need their own rule (stateless) |
| Order | All rules count | Lowest number first |

To block one address, use the **NACL**.

**Connections**

| You need | Use |
|---|---|
| A quick, cheap line to your office | VPN, over the internet |
| The same speed all the time | Direct Connect, a private line. Takes weeks |
| Two VPCs together | VPC peering |
| Many VPCs together | Transit Gateway |
| S3 or DynamoDB without the internet | Gateway endpoint, free |
| Other services without the internet | Interface endpoint |

**For users around the world**

- **Route 53:** DNS, and sends users to the right place
- **CloudFront:** keeps copies near the users
- **Global Accelerator:** fast way through the AWS network, with two fixed addresses. No copies
- **API Gateway:** the front door for your APIs

## Abbreviations

??? note "Open the list"

    | Acronym | Definition |
    |---|---|
    | `VPC` | Virtual Private Cloud (your private network in AWS) |
    | `IGW` | Internet Gateway (connects VPC to internet) |
    | `NAT` | Network Address Translation (private → internet outbound) |
    | `NACL` | Network Access Control List (subnet-level firewall) |
    | `SG` | Security Group (instance-level firewall) |
    | `CIDR` | Classless Inter-Domain Routing (IP range notation e.g. 10.0.0.0/16) |
    | `DNS` | Domain Name System (translates domain names to IP addresses) |
    | `BGP` | Border Gateway Protocol (internet routing protocol) |
    | `ENI` | Elastic Network Interface (virtual NIC) |
    | `TLS` | Transport Layer Security (encryption protocol) |
    | `HTTPS` | HTTP Secure (HTTP + TLS encryption) |
    | `WAF` | Web Application Firewall |
    | `DDoS` | Distributed Denial of Service |
    | `TGW` | Transit Gateway (hub for connecting multiple VPCs) |
    | `DX` | Direct Connect (dedicated private fiber to AWS) |
    | `CGW` | Customer Gateway (your on-premises VPN device) |
    | `VGW` | Virtual Private Gateway (AWS side of VPN) |
    | `XSS` | Cross-Site Scripting (web attack type) |

## 50 Questions

Answer first, then tap the question to check.

??? question "Q1. What is a VPC?"

    Virtual Private Cloud — your logically isolated private network in AWS. You define IP range (CIDR), subnets, routes, gateways, security rules. Your own isolated network in the cloud.

    - **CIDR:** 10.0.0.0/16 = first 16 bits fixed = 65,536 possible IPs.

??? question "Q2. Difference between public and private subnet?"

    - **Public:** has route to Internet Gateway (0.0.0.0/0 → IGW).

    Internet can reach resources. Use for: web servers, load balancers.

    - **Private:** no direct internet route. Internet cannot reach resources.
    - **Use for:** databases, application servers.

??? question "Q3. What is an Internet Gateway?"

    VPC component allowing resources to communicate with internet. Bidirectional. Horizontally scaled, redundant, HA. FREE to attach. ONE IGW per VPC. Performs NAT for public IPs.

??? question "Q4. What is a NAT Gateway?"

    Allows private subnet instances to initiate OUTBOUND internet connections. Internet CANNOT initiate connection back in (one-way only). Managed service. Must be placed in PUBLIC subnet.

    - **Use for:** EC2 patching, external API calls from private instances.

??? question "Q5. Where must a NAT Gateway be placed?"

    In a PUBLIC subnet. It needs internet access (via IGW) itself to forward traffic.

    - **NAT in private subnet:** broken. Place one in EACH AZ for HA.

??? question "Q6. What is a Security Group?"

    Virtual firewall at INSTANCE level. Stateful. ALLOW rules only. All rules evaluated simultaneously (no order). Default: deny all inbound.

    - **Applied to:** EC2, RDS, ELB, Lambda (in VPC), ElastiCache.

??? question "Q7. What does “stateful” mean for Security Groups?"

    Return traffic automatically allowed. If inbound port 443 allowed, response traffic outbound is automatically permitted. Don't need outbound rule for the response. Remembers connections.

??? question "Q8. What is a Network ACL?"

    Firewall at SUBNET level. Stateless. ALLOW + DENY rules. Rules evaluated by number order (lowest first, first match wins). Applies to ALL resources in the subnet automatically.

??? question "Q9. What does “stateless” mean for NACLs?"

    Must explicitly allow BOTH inbound AND outbound traffic. Response traffic NOT automatically allowed. Must add outbound rules for ephemeral ports (1024-65535) to allow responses back out.

??? question "Q10. Can NACLs have Deny rules?"

    YES — unlike Security Groups, NACLs support explicit Deny rules.

    - **Use to:** block specific IP address from accessing your VPC.

??? question "Q11. Security Groups operate at which level?"

    Instance level — EC2, RDS, Lambda (in VPC), ELB, ElastiCache, etc.

??? question "Q12. NACLs operate at which level?"

    Subnet level — applies to ALL resources within the subnet. One NACL per subnet. One NACL can cover multiple subnets.

??? question "Q13. Company wants to block a specific IP from accessing VPC?"

    Network ACL — add explicit DENY rule for that IP. Security Groups cannot do Deny rules, only NACLs can.

??? question "Q14. What is VPC Peering?"

    Direct networking connection between two VPCs for private communication. Works across accounts and regions. No overlapping IP ranges allowed.

    - **NOT transitive:** A↔B + B↔C does NOT give A↔C access.

??? question "Q15. Is VPC Peering transitive?"

    NO. Each pair needs a direct peering connection.

    - **10 VPCs:** 45 peering connections needed = complex mesh. Use TGW instead.

??? question "Q16. What problem does Transit Gateway solve?"

    Hub-and-spoke model connecting all VPCs and on-premises networks.

    - **Transitive routing:** A → TGW → C without direct A↔C peering.
    - **50 VPCs + DX/VPN:** just 51 TGW attachments instead of 1,225 peerings.

??? question "Q17. Difference between VPN Gateway and Direct Connect?"

    - **VPN:** encrypted over PUBLIC internet. Hours to set up. Cheap. Variable performance.
    - **Direct Connect:** PRIVATE fiber. Weeks to set up. Expensive. Consistent low latency.
    - **Exam:** "consistent performance" → DX. "quick/cheap" → VPN.

??? question "Q18. What is Amazon CloudFront?"

    CDN (Content Delivery Network) — caches content at 400+ edge locations.

    - **Also:** DDoS protection (Shield), HTTPS/TLS termination, geo-restriction.

    Reduces latency globally. HTTP/HTTPS only.

??? question "Q19. What is Amazon Route 53?"

    Managed DNS service. Also: domain registration, health checks, traffic routing.

    - **Name:** DNS runs on port 53.
    - **DNS:** translates domain names (example.com) to IP addresses.

??? question "Q20. Which Route 53 policy splits 10% traffic to new app version?"

    Weighted routing — assign weights (10% new, 90% existing).

    - **Use for:** A/B testing, blue/green deployments, canary releases.

??? question "Q21. Which Route 53 policy routes to lowest latency region?"

    Latency-based routing — routes to region with lowest measured latency. Based on actual network latency, not geographic distance.

??? question "Q22. Which Route 53 policy routes by user's physical location?"

    Geolocation routing — routes based on user's geographic location.

    - **Use for:** data compliance, content localization, country restrictions.

??? question "Q23. Difference between CloudFront and Global Accelerator?"

    - **CloudFront:** CACHES content at edge. HTTP/HTTPS only. CDN.
    - **Global Accelerator:** ROUTES traffic over AWS private network. TCP/UDP.

    No caching. Provides 2 static anycast IPs.

    - **Exam:** "cache images globally" → CF. "2 static IPs whitelist" → GA.

??? question "Q24. What is Amazon API Gateway?"

    Create, publish, manage, and secure APIs at any scale. Works with Lambda for serverless APIs. Handles: auth, throttling, caching.

    - **JWT:** JSON Web Token (secure authentication token).

??? question "Q25. Company in US wants low latency for Asian users?"

    Amazon CloudFront — caches content at edge locations near Asian users. Tokyo, Singapore, Sydney, Mumbai, Seoul, Hong Kong — all have edge locations.

??? question "Q26. What does Route 53 Failover routing do?"

    Routes to primary when healthy. Automatically switches to secondary when primary fails health checks. Active-passive disaster recovery.

??? question "Q27. Which is NOT a valid Route 53 routing policy? A) Simple B) Weighted C) Geolocation D) Alphabetical"

    D. Valid: Simple, Weighted, Latency, Failover, Geolocation, Geoproximity, Multivalue, IP-based.

??? question "Q28. What is an Elastic IP address?"

    Static public IPv4 address. Persists even when EC2 stops. Reassign to new instance instantly. CHARGED $0.005/hr ALWAYS, in use or not. This is true for every public IPv4 address since February 2024.

??? question "Q29. Two main firewall options and their levels?"

    Security Groups (instance level, stateful, allow only) + Network ACLs (subnet level, stateless, allow AND deny). Two layers of defense in VPC architecture.

??? question "Q30. Developer wants to connect on-premises to AWS securely and quickly?"

    Site-to-Site VPN using VPN Gateway — hours to set up, encrypted.

    - **CGW:** Customer Gateway (your VPN device).
    - **VGW:** Virtual Private Gateway (AWS side).

??? question "Q31. Financial company needs consistent low-latency connectivity to AWS?"

    AWS Direct Connect — dedicated private fiber, consistent performance. 1 Gbps, 10 Gbps, 100 Gbps options. Through colocation providers (Equinix).

??? question "Q32. What is the default VPC?"

    Auto-created in each region on new account. Pre-configured with IGW, public subnets (one per AZ), main route table (internet access).

    - **CIDR:** 172.31.0.0/16. Less secure for production — use custom VPCs.

??? question "Q33. Which service provides automatic DDoS protection for CloudFront?"

    AWS Shield Standard — free, automatic, all customers, Layers 3 & 4.

    - **Shield Advanced:** $3,000+/month, Layer 7, 24/7 DRT team, cost protection.
    - **DRT:** DDoS Response Team.

??? question "Q34. Restrict S3 bucket to only your VPC?"

    VPC Endpoint (Gateway Endpoint for S3) — private access, no internet. Traffic stays on AWS network. FREE gateway endpoint.

??? question "Q35. What is a VPC Endpoint?"

    Private connection between VPC and AWS services. No internet, NAT, or DX needed.

    - **Gateway Endpoint:** S3 and DynamoDB only. FREE. Added to route table.
    - **Interface Endpoint:** 100s of AWS services. Creates ENI with private IP. Charged.

??? question "Q36. Which VPC Endpoint type works like an ENI?"

    Interface Endpoint — creates ENI in your subnet with private IP.

    - **ENI:** Elastic Network Interface (virtual network card).

    Traffic to AWS service goes to private IP instead of public endpoint.

??? question "Q37. Which VPC Endpoint type for S3 and DynamoDB?"

    Gateway Endpoint — free, added to route table, S3 and DynamoDB ONLY.

??? question "Q38. How many route tables can a subnet be associated with?"

    ONE at a time. Each subnet has exactly one route table. One route table can cover MANY subnets.

??? question "Q39. What wins in a route table (most specific or least)?"

    Most specific (longest prefix) wins. /32 > /24 > /16 > /0. Example: traffic to 10.0.1.50 → /32 wins over /0.

??? question "Q40. Company needs global app with two static IPs for whitelisting?"

    AWS Global Accelerator — provides 2 static anycast IPs that never change.

    - **Anycast:** same IP announced from multiple locations. Traffic → nearest.

??? question "Q41. Difference between Route 53 Simple and Multivalue routing?"

    - **Simple:** returns ONE record (no health checks).
    - **Multivalue:** returns up to 8 HEALTHY records (requires health checks).

    Multivalue is NOT a full load balancer replacement — use ELB for that.

??? question "Q42. What component connects EC2 to the network?"

    ENI — Elastic Network Interface (virtual NIC). Each instance has at least one ENI with private IP. Can attach multiple ENIs to one EC2 (multiple network interfaces).

    - **NIC:** Network Interface Card (physical equivalent).

??? question "Q43. What is VPC Flow Logs?"

    Captures IP traffic metadata (source/dest IPs, ports, protocol, allow/reject). Does NOT capture actual packet content.

    - **Destinations:** CloudWatch Logs, S3 bucket, Kinesis Firehose.

??? question "Q44. Which service filters malicious web traffic?"

    AWS WAF (Web Application Firewall) — protects at Layer 7.

    - **Blocks:** SQL injection, XSS, rate limiting.
    - **Works with:** CloudFront, ALB, API Gateway.
    - **XSS:** Cross-Site Scripting. SQL injection = attacker injects SQL code.

??? question "Q45. Route 53 monitors endpoint health. What feature?"

    Route 53 Health Checks — monitors endpoints and removes unhealthy ones from DNS responses. Checks every 10 or 30 seconds.

??? question "Q46. What does CloudFront's “origin” refer to?"

    The source of original content — S3 bucket, EC2, ALB, or any HTTP server. Multiple origins per distribution with path-based routing. /images/\* → S3, /api/\* → ALB, /\* → default.

??? question "Q47. Accelerate file uploads from worldwide users to S3?"

    S3 Transfer Acceleration — uses CloudFront edge locations. Upload to mybucket.s3-accelerate.amazonaws.com. Users in Brazil upload → nearest edge → AWS backbone → S3 in US.

??? question "Q48. Manage routing between 50 VPCs across multiple accounts?"

    AWS Transit Gateway — hub-and-spoke, 50 attachments vs 1,225 peerings. Control which VPCs talk to each other via TGW route tables.

??? question "Q49. Key difference between Security Group rules and NACL evaluation?"

    - **Security Groups:** ALL rules evaluated simultaneously, then decision made.
    - **NACLs:** rules evaluated in NUMBER ORDER, first match STOPS evaluation.

??? question "Q50. Technical difference between CloudFront and Global Accelerator?"

    - **CloudFront:** CACHES content at edge. HTTP/HTTPS. CDN.

    Best for static content, website performance.

    - **Global Accelerator:** ROUTES traffic over AWS private network. ANY TCP/UDP.

    No caching. Best for gaming, IoT, non-HTTP, static IPs.

## Next

- [Day 7: Security Services](day-07.md)
- [The whole plan](index.md)
