---
tags:
  - aws
  - vmware
description: "Amazon EVS: VMware Cloud Foundation on bare-metal EC2 hosts in your own VPC. What it is, who does what, and where to start."
---
# Amazon EVS

<div class="kb-summary">
Amazon Elastic VMware Service (EVS) runs VMware Cloud Foundation (VCF) on bare-metal servers in your own AWS network. You keep vCenter, vSAN and NSX, and you still do the VMware upgrades yourself.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

op: "Your data center"
tgw: "Transit gateway"
vpc: "Your VPC (one zone)" {
  rs: "VPC Route Server"
  h: "ESX hosts\n(EC2 bare metal)"
  vcf: "vCenter, NSX,\nSDDC Manager"
  vm: "Your VMs"
}

op -> tgw: "Direct Connect or VPN"
tgw -> vpc.h
vpc.h -> vpc.vcf: "runs"
vpc.h -> vpc.vm: "runs"
vpc.vcf -> vpc.rs: "routes (BGP)"
```

| Question | Short answer |
|---|---|
| Who installs VCF? | EVS does it for VCF 5.2.x. For VCF 9.x you do it, or a tool from AWS does |
| Who upgrades it? | You |
| Who replaces a broken host? | You. AWS warns you, but doesn't swap the host |
| Who sells the licence? | Broadcom. You bring your own VCF subscription |
| Can it span two zones? | No |

<div class="kb-grid">
  <a class="kb-card" href="architecture/">
    <span class="kb-card-title">Architecture</span>
    <span class="kb-card-desc">Hosts, networks, storage, limits and ports</span>
  </a>
  <a class="kb-card" href="deploy/">
    <span class="kb-card-title">Deploy</span>
    <span class="kb-card-desc">Preparation, creating the environment, first checks</span>
  </a>
  <a class="kb-card" href="operations/">
    <span class="kb-card-title">Operations</span>
    <span class="kb-card-desc">Health checks, hosts, passwords, upgrades, backup</span>
  </a>
  <a class="kb-card" href="security/">
    <span class="kb-card-title">Security</span>
    <span class="kb-card-desc">Rights, sign-in, encryption, network rules</span>
  </a>
  <a class="kb-card" href="troubleshooting/">
    <span class="kb-card-title">Troubleshooting</span>
    <span class="kb-card-desc">Failed checks, hosts, routes, and who to call</span>
  </a>
  <a class="kb-card" href="learning-path/">
    <span class="kb-card-title">Learning path</span>
    <span class="kb-card-desc">What to read first</span>
  </a>
</div>

## Sources

- [What is Amazon EVS?](https://docs.aws.amazon.com/evs/latest/userguide/what-is-evs.html)
