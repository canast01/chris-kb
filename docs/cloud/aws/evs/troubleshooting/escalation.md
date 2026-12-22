---
tags:
  - aws
  - troubleshooting
  - escalation
  - vmware
description: "Who to call for an Amazon EVS problem, AWS or Broadcom, how urgent to make the case, and which details to send."
---
# Amazon EVS: Escalation

<div class="kb-summary">
AWS Support helps with everything in EVS, including VMware. Broadcom can help with VMware too, and is the only one for licence keys.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: down

p: "Problem"
q: "Licence key or\nsubscription?" {shape: diamond}
b: "Broadcom"
a: "AWS Support"
v: "VMware question\nand AWS doesn't get further?" {shape: diamond}

p -> q
q -> b: "yes"
q -> a: "no"
a -> v
v -> b: "yes: open a case there too"
```

## Before you begin

Call **immediately**, before you try more yourself, if:

- more than one host is away
- vSAN shows data that can't be reached
- vCenter **and** NSX are gone
- somebody has stopped or deleted a host in EC2
- you suspect an attack. Then call your security team first

Leave everything as it is until then. Restarts destroy traces, and sometimes data.

## Who helps with what

| Problem | Contact |
|---|---|
| EVS, hosts, connectors, VLAN subnets, Route Server, servers | AWS |
| Installation of VCF 5.2.x | AWS |
| Installation of VCF 9.x | AWS. For pure VCF questions also Broadcom |
| vCenter, vSAN, NSX, HCX, VCF Operations | AWS, or Broadcom with your subscription |
| Subscription and keys | Broadcom |

If you have two cases, give each side the number of the other.

## How urgent?

| Situation | AWS severity |
|---|---|
| Business is stopped | Business-critical system down (`critical`), if your plan has it |
| Production is down | Production system down (`urgent`) |
| Production is slow or has no spare | Production system impaired (`high`) |
| Something doesn't work as it should | System impaired (`normal`) |
| Question | General guidance (`low`) |

For the first three, use **chat or phone**, not only text. How fast AWS answers depends on your plan. Some old plans end on January 1, 2027: see [AWS escalation](../../troubleshooting/escalation/index.md).

EVS needs a plan for business use. Check which one you have before you need it.

## What to send

```bash
ENV_ID=<env-id>
aws evs get-environment --environment-id $ENV_ID \
  --query 'environment.{id:environmentId,vcf:vcfVersion,state:environmentState,details:stateDetails,status:environmentStatus,checks:checks}' > evs-case.json
aws evs list-environment-hosts --environment-id $ENV_ID >> evs-case.json
aws evs list-environment-connectors --environment-id $ENV_ID >> evs-case.json
```

This leaves out the licence keys on purpose. A complete `get-environment` would show them. Read the file before you send it.

| Detail | Example |
|---|---|
| Region and environment ID | `eu-central-1`, `env-abcde12345` |
| Mode and version | EVS-deployed, VCF 5.2.2 |
| Host name and instance ID | `esx03`, `i-0123456789abcdef0` |
| What happened, since when (UTC) | "Host not responding since 03:14" |
| Exact message | Copied, not described |
| Last changes | "Network ACL changed at 03:00" |
| What you've tried | With the result |
| How many people are affected | "All 400 users in the shop" |

**Never** send passwords, secrets, keys or the address of the add-on depot.

## If it takes too long

1. Say in the case what it costs your business, in one sentence.
2. Ask for a call with the engineer.
3. Ask for the next higher level. With an enterprise plan, call your Technical Account Manager.
4. At Broadcom, ask for the duty manager.

## Verify resolution

- The [daily routine](../operations/health-checks.md) is green.
- You know the cause, not only the workaround. Ask for it in writing.
- You close the case only after a few quiet days.
- The solution is in your own documentation.

## Sources

- [Get help from AWS Support and Broadcom](https://docs.aws.amazon.com/evs/latest/userguide/get-help.html)
- [EVS and Broadcom support](https://aws.amazon.com/blogs/migration-and-modernization/amazon-evs-expands-support-options-with-broadcom/)
- [AWS support cases: severity](https://docs.aws.amazon.com/awssupport/latest/user/case-management.html)

## See also

- [Diagnostics](diagnostics.md)
- [Common issues](common-issues.md)
