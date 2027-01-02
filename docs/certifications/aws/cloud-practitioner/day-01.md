---
tags:
  - aws
  - certifications
description: "AWS CLF-C02 day 1: cloud models, the six advantages of the cloud, Regions, Availability Zones and edge locations, with 50 questions."
---
# CLF-C02 Day 1 — Cloud Concepts and Global Infrastructure

<div class="kb-summary">
What the cloud is, the three service models, and how AWS is built around the world.

*Applies to: AWS Certified Cloud Practitioner (CLF-C02). Facts checked on 2026-12-31*
</div>

## Learn First

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
r: "Region\n40 worldwide"
a: "Availability Zone\nat least 3 in each Region"
c: "Data center\none or more in each AZ"
r -> a -> c
```

**Service models**

| Model | You get | Example |
|---|---|---|
| IaaS | Servers, storage, network | EC2 |
| PaaS | A place to run your code | Elastic Beanstalk |
| SaaS | A finished program | Gmail |

**Where it runs:** all in the cloud, hybrid (cloud and own data center), or on-premises (own data center).

**The six advantages**

1. Pay for what you use, not upfront.
2. Lower prices, because AWS buys for millions of customers.
3. Stop guessing how much you need.
4. Be faster: servers in minutes.
5. Stop spending money on data centers.
6. Go global in minutes.

**Places**

| Place | What it is for |
|---|---|
| Region | You choose it by law, distance to users, services and price |
| Availability Zone (AZ) | Own power, cooling and network. Use at least two |
| Edge location | Keeps copies near users (CloudFront). More than 400 |
| Local Zone | AWS near a big city, for very short delays |
| Wavelength | AWS inside 5G networks |
| Outposts | AWS hardware in **your** data center |

## Abbreviations

??? note "Open the list"

    | Acronym | Definition |
    |---|---|
    | `IaaS` | Infrastructure as a Service |
    | `PaaS` | Platform as a Service |
    | `SaaS` | Software as a Service |
    | `EC2` | Elastic Compute Cloud (virtual servers) |
    | `RDS` | Relational Database Service (managed databases) |
    | `S3` | Simple Storage Service (object storage) |
    | `VPC` | Virtual Private Cloud (your private network) |
    | `IAM` | Identity and Access Management |
    | `CDN` | Content Delivery Network |
    | `AZ` | Availability Zone |
    | `DC` | Data Center |
    | `CapEx` | Capital Expenditure (upfront investment) |
    | `OpEx` | Operational Expenditure (ongoing costs) |
    | `VM` | Virtual Machine |
    | `HA` | High Availability |
    | `DR` | Disaster Recovery |
    | `VPN` | Virtual Private Network |
    | `DNS` | Domain Name System |

## 50 Questions

Answer first, then tap the question to check.

??? question "Q1. What is the definition of cloud computing?"

    On-demand delivery of IT (Information Technology) resources over the internet with pay-as-you-go pricing.

    - **IT:** Information Technology
    - **Everything digital:** servers, storage, networking, databases.

    | Own data center | Cloud |
    |---|---|
    | Buy servers | Request online |
    | Wait weeks | Ready in minutes |
    | Pay upfront | Pay per use |
    | Guess the size | Change it any time |

??? question "Q2. Which cloud advantage eliminates the need to guess how much infrastructure capacity you need?"

    Stop guessing capacity. AWS scales automatically using Auto Scaling.

    - **Auto Scaling:** AWS service that automatically adds or removes servers based on real-time demand.

    | Guessing | Auto Scaling |
    |---|---|
    | Too much: wasted money | Adds servers when busy |
    | Too little: crashes | Removes them when quiet |

??? question "Q3. What does “trade fixed expense for variable expense” mean?"

    Instead of investing upfront (CapEx), you pay only for what you consume (OpEx).

    - **CapEx:** Capital Expenditure: Big upfront purchase
    - **Example:** buying 500 servers for $2M
    - **OpEx:** Operational Expenditure: Ongoing costs
    - **Example:** paying $50K/month AWS bill

    | | CapEx (own servers) | OpEx (cloud) |
    |---|---|---|
    | January | $2,000,000 | $45,000 |
    | February | Maintenance | $48,000, matches the use |

??? question "Q4. Which cloud model gives the most control over infrastructure?"

    IaaS (Infrastructure as a Service) — you manage OS and above.

    | Who manages it? | IaaS | PaaS | SaaS |
    |---|---|---|---|
    | App | You | You | AWS |
    | Data | You | You | AWS |
    | Operating system | You | AWS | AWS |
    | Virtualization, hardware | AWS | AWS | AWS |
    | Your control | High | Middle | Low |

    Even with SaaS, you still decide who may see your data.

??? question "Q5. EC2 is an example of which cloud model?"

    IaaS — you manage the OS, AWS manages physical infra.

    - **EC2:** Elastic Compute Cloud
    - **Elastic:** can grow/shrink. Compute = CPU+RAM. Cloud = hosted on AWS.

    Virtual servers you rent on AWS. Like a VM on your VMware cluster except AWS owns the physical hardware.

    - **You manage:** operating system, apps, data, security groups
    - **AWS manages:** hardware, hypervisor

??? question "Q6. Elastic Beanstalk is an example of which model?"

    PaaS — you deploy code, AWS manages everything else.

    - **PaaS:** Platform as a Service. AWS provides complete platform. You bring the code.

    1. **You** upload your code.
    2. **AWS** sets up the servers, operating system, load balancer and scaling.
    3. The app runs.

??? question "Q7. Which cloud model requires managing the least infrastructure?"

    SaaS — provider manages everything, you just use it.

    - **SaaS:** Software as a Service. Like a streaming service for software. Just log in and use it.
    - **Examples:** Gmail, Salesforce, ServiceNow, Jira

    - **You:** open the browser, sign in, use it
    - **The provider:** code, database, servers

??? question "Q8. A company wants to keep sensitive data on-premises while using AWS for other workloads. Which deployment model?"

    Hybrid cloud — mix of on-premises and cloud.

    - **Your data center:** sensitive and financial data
    - **AWS:** web servers, test systems, analytics, backups
    - **Between them:** VPN or Direct Connect

??? question "Q9. Which deployment model uses only AWS with no on-premises?"

    Public cloud (all-in cloud).

    Users reach it over the internet. EC2, S3, RDS and Lambda all run at AWS. You own no servers.

??? question "Q10. What is an AWS Region?"

    A geographical area with at least 3 AZs, isolated from other regions.

    - **AZ:** Availability Zone. Physically separate data center(s) within a Region with independent power, cooling, and networking.

    - 40 Regions worldwide (December 2026)
    - Examples: `us-east-1` (N. Virginia), `eu-west-1` (Ireland)
    - Your data stays in the Region, unless you move it

??? question "Q11. How many AZs does each AWS Region have at minimum?"

    At least three.

    Example: `us-east-1` has several AZs, connected by fast private fiber.

??? question "Q12. What is an Availability Zone?"

    One or more discrete data centers with redundant power, networking, and connectivity within a region.

    - Its own power and cooling
    - Connected to the other AZs by fast private fiber
    - Like a separate building on your campus, with its own power feed

??? question "Q13. Why deploy applications across multiple AZs?"

    High availability — if one AZ fails, app continues in others.

    - **HA:** High Availability. Like your dual-fabric SAN — if Fabric A fails, Fabric B runs.

    | | One AZ | Two AZs |
    |---|---|---|
    | One AZ fails | App is down | App still runs |

??? question "Q14. What are Edge Locations used for?"

    Caching content via CloudFront CDN to reduce latency.

    - **CDN:** Content Delivery Network. Network of servers worldwide caching content close to users.
    - **CloudFront:** AWS's CDN service.

    - **WITHOUT EDGE:** [User: Tokyo] → [Origin: us-east-1] about 150ms
    - **WITH EDGE:** [User: Tokyo] → [Edge: Tokyo] about 5ms (cached)

??? question "Q15. Which has more locations — Regions or Edge Locations?"

    Edge Locations (400+) vs Regions (40).

    - **Regions:** 40
    - **AZs:** 127
    - **Edge locations:** more than 400

??? question "Q16. What is an AWS Local Zone?"

    An extension of an AWS Region placed closer to large population centers for single-digit millisecond latency.

    ms = milliseconds (1/1000 of a second)

    REGION (N. Virginia) → [LA Local Zone]

    - **User in LA:** about 20ms to VA vs about 1ms to Local Zone

??? question "Q17. What is AWS Wavelength?"

    AWS infrastructure embedded in 5G telecom networks for ultra-low latency mobile applications.

    - **5G:** Fifth Generation mobile network
    - **IoT:** Internet of Things

    - **STANDARD:** [Mobile] → [5G Tower] → [Internet] → [AWS] about 15ms
    - **WAVELENGTH:** [Mobile] → [5G Tower + AWS compute] about 1-2ms

??? question "Q18. What is AWS Outposts?"

    AWS-managed hardware installed in YOUR data center to run AWS services on-premises.

    - A rack with AWS hardware in **your** building
    - Runs EC2, EBS, RDS and ECS there
    - Stays connected to its AWS Region

??? question "Q19. Which AWS service runs AWS infrastructure in your own DC?"

    AWS Outposts.

??? question "Q20. A company needs data to stay in a specific country. What should they consider?"

    Select an AWS Region in that country. AWS never moves data out of a region without your explicit action.

    - **GDPR:** General Data Protection Regulation. EU law that protects personal data. Data may leave the EU, but only under strict conditions (for example an adequacy decision or contract clauses).

??? question "Q21. Which is NOT a cloud advantage? A) Go global in minutes B) Eliminate all security concerns C) Stop guessing capacity D) Trade fixed for variable"

    B — Cloud does NOT eliminate security concerns. Security is a SHARED responsibility.

    **THE REAL 6 ADVANTAGES:**

    1. Trade CapEx for OpEx
    2. Economies of scale
    3. Stop guessing capacity
    4. Speed and agility
    5. Stop spending on data centers
    6. Go global in minutes

??? question "Q22. What does “go global in minutes” mean?"

    Deploy in multiple AWS Regions worldwide quickly.

    - **WITHOUT CLOUD:** Find DC, sign lease, order hardware → 6 months
    - **WITH AWS:** Open console, select region, deploy → 10 minutes

??? question "Q23. Which deployment model is most like traditional IT?"

    Private cloud — your own hardware, your own DC. Your own hardware, fully under your control.

??? question "Q24. How are AZs connected within a region?"

    High-bandwidth, low-latency PRIVATE fiber — NOT internet. Similar to your dual-fabric SAN ISLs between buildings.

??? question "Q25. A startup wants global launch with minimal upfront cost. Which cloud advantage?"

    Trade fixed expense (CapEx) for variable expense (OpEx). Pay $0 upfront. Pay only when users arrive.

??? question "Q26. What factor is NOT used when choosing a Region? A) Compliance B) Proximity C) Services D) Logo color"

    D. Real factors: Compliance first, then proximity, available services, then cost.

??? question "Q27. Which is correct about AWS Regions? A) All same services B) Connected by public internet C) Each region isolated D) One region only allowed"

    C — Regions are geographically isolated. If us-east-1 fails, eu-west-1 is NOT affected.

??? question "Q28. What is the primary purpose of multiple AZs?"

    Fault tolerance and HA — apps survive individual AZ failures.

    - **ELB:** Elastic Load Balancer (routes traffic to healthy AZs)
    - **SYNC:** Synchronous replication (data written to both at once)

??? question "Q29. Which component reduces content delivery latency globally?"

    Edge Locations used by CloudFront CDN.

??? question "Q30. A healthcare company must ensure EU patient data stays in EU."

    AWS Regions — data stays in the region you choose. Deploy in eu-west-1 or eu-central-1.

??? question "Q31. What best describes economies of scale?"

    AWS aggregates usage from millions of customers → lower costs → passes savings to customers through lower prices.

??? question "Q32. What type of expense is a monthly AWS bill?"

    OpEx (Operational Expenditure) — variable, pay-as-you-go.

??? question "Q33. What type of expense is buying physical servers?"

    CapEx (Capital Expenditure) — large upfront investment. Goes on balance sheet, depreciated over years.

??? question "Q34. A company runs on-premises infrastructure alongside an AWS pilot. Which model?"

    Hybrid cloud.

??? question "Q35. How many edge locations does AWS have approximately?"

    400+ edge locations worldwide.

??? question "Q36. Which is a characteristic of ALL cloud models? A) No security mgmt B) On-demand self-service C) Requires on-prem D) Fixed monthly pricing"

    B — On-demand self-service (NIST characteristic).

    - **NIST:** National Institute of Standards and Technology
    - **5 cloud characteristics:** On-demand self-service, broad network access, resource pooling, rapid elasticity, measured service.

??? question "Q37. What makes Wavelength different from AZs?"

    Wavelength is embedded in 5G telecom networks (about 1-2ms). AZs are standalone data center facilities (about 10-20ms).

??? question "Q38. Which for single-digit ms latency near a specific city?"

    AWS Local Zone if available near that city.

??? question "Q39. Which about AWS global infrastructure is TRUE? A) One region only B) Edge = region locations C) AZs are physically separate D) Same services everywhere"

    C — AZs are physically separate with independent power and networking.

??? question "Q40. What is the main benefit of “increase speed and agility”?"

    Access new resources in minutes. New EC2 in 60 seconds vs 6-8 weeks for physical server procurement.

    - **SSH:** Secure Shell (how you remotely access Linux servers)

??? question "Q41. In IaaS, what does the customer manage?"

    OS, middleware, runtime, data, and applications.

    - **IaaS boundary:** Customer owns OS and above.
    - **AWS owns:** virtualization, hardware, data center.

??? question "Q42. In PaaS, what does AWS manage?"

    Everything except customer data and applications. OS, middleware, runtime, hardware — all AWS.

??? question "Q43. Gmail is an example of which model?"

    SaaS — Google manages everything.

??? question "Q44. What does Outposts allow that standard Regions do not?"

    Run AWS services on your own on-premises hardware inside your building.

??? question "Q45. Which advantage for expanding to new countries?"

    Go global in minutes — deploy in new regions in minutes vs months of physical DC build-out.

??? question "Q46. How does AWS achieve massive economies of scale?"

    Aggregating usage from hundreds of thousands of customers, achieving lower costs and passing savings to customers. AWS has dropped prices 100+ times since 2006.

??? question "Q47. Minimum AZs required for a Region to exist?"

    Two. Most regions have three. us-east-1 has six.

??? question "Q48. Which is SaaS? A) EC2 B) RDS C) Salesforce CRM D) Elastic Beanstalk"

    C — Salesforce. Log in via browser, use it.

    - **TRICK:** RDS is PaaS (you still manage schema and data).
    - **CRM:** Customer Relationship Management software.

??? question "Q49. Moving 500 servers to AWS changes from which expense to which?"

    From CapEx (owning servers) to OpEx (paying for usage).

??? question "Q50. Correct order of AWS infrastructure from largest to smallest?"

    Region → Availability Zone → Data Center. (Edge locations exist separately for CloudFront CDN only.)

## Next

- [Day 2: Shared Responsibility and IAM](day-02.md)
- [The whole plan](index.md)
