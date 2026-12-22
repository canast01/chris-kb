---
tags:
  - aws
  - troubleshooting
  - vmware
description: "Where to start when Amazon EVS has a problem: find the layer first, then the right page."
---
# Amazon EVS: Troubleshooting

<div class="kb-summary">
First find out which layer has the problem: the AWS server, the AWS network, or VMware. Then you know the tool and who can help.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: down

p: "Something doesn't work"
q1: "EVS status PASSED,\nservers ok?" {shape: diamond}
q2: "BGP up,\nroutes there?" {shape: diamond}
a: "AWS server or licence"
n: "Network"
v: "VMware: vCenter,\nvSAN, NSX"

p -> q1
q1 -> a: "no"
q1 -> q2: "yes"
q2 -> n: "no"
q2 -> v: "yes"
```

## First of all

- **Never restart a host in the EC2 console**, also not as an experiment.
- If more than one host is away, don't start anything with vSAN. Call [support](escalation.md).
- Ask: what was changed last?

```bash
aws evs get-environment --environment-id <env-id> \
  --query 'environment.[environmentState,environmentStatus,checks[?result!=`PASSED`]]'
```

<div class="kb-grid">
  <a class="kb-card" href="common-issues/">
    <span class="kb-card-title">Common issues</span>
    <span class="kb-card-desc">Failed checks, routes, hosts, full vSAN, HCX</span>
  </a>
  <a class="kb-card" href="known-issues/">
    <span class="kb-card-title">Known issues</span>
    <span class="kb-card-desc">Harmless warnings and limits of EVS</span>
  </a>
  <a class="kb-card" href="diagnostics/">
    <span class="kb-card-title">Diagnostics</span>
    <span class="kb-card-desc">Network path, serial console, logs</span>
  </a>
  <a class="kb-card" href="escalation/">
    <span class="kb-card-title">Escalation</span>
    <span class="kb-card-desc">AWS or Broadcom, and what they need</span>
  </a>
</div>
