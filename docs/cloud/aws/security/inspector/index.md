---
tags:
  - aws
  - security
description: "Amazon Inspector: find known holes in servers, container images and Lambda, check that everything is really scanned, and decide what to fix first."
---
# AWS Inspector

<div class="kb-summary">
Inspector looks for known security holes in servers, container images and Lambda functions, and checks again when a new hole becomes known. Look at the coverage first. A server that isn't scanned doesn't show any problems.

*Applies to: Amazon Inspector · AWS CLI v2*
</div>

```d2
direction: right

e: "EC2 servers"
c: "Images in ECR"
l: "Lambda functions"
i: "Inspector\ncompares with known holes"
f: "Findings\nwith a score"
p: "Patch or\nnew image"

e -> i
c -> i
l -> i
i -> f -> p
p -> i: "checked again,\nfinding closes"
```

## Before you begin

- The security account manages Inspector for the organization.
- For scans with an agent, servers have to be [managed by Systems Manager](../../compute/systems-manager/index.md).

## Is everything scanned?

```bash
aws inspector2 batch-get-account-status --query 'accounts[].[accountId,resourceState.ec2.status,resourceState.ecr.status,resourceState.lambda.status]' --output table
aws inspector2 list-coverage --filter-criteria '{"scanStatusCode":[{"comparison":"EQUALS","value":"INACTIVE"}]}' \
  --query 'coveredResources[].[resourceType,resourceId,scanStatus.reason]' --output table
```

| Reason | Solution |
|---|---|
| `UNMANAGED_EC2_INSTANCE` | Systems Manager doesn't know the server. Agent, role or network |
| `NO_INVENTORY`, `STALE_INVENTORY` | The software list is missing or old. Private servers also need the [S3 endpoint](../../networking/vpc-endpoints/index.md) |
| `UNSUPPORTED_OS` | The operating system is too old or unknown |
| `EC2_INSTANCE_STOPPED` | Normal |
| `SCAN_ELIGIBILITY_EXPIRED` | The image is older than the time that's set for repeated scans |

In the **hybrid** mode, Inspector also checks servers without an agent once a day, with a snapshot. For new accounts, this is the best choice.

## What first?

The number of findings is always large. Sort by risk:

1. An exploit exists, **and** the server can be reached from the internet
2. An exploit exists
3. Critical and high, with an update available
4. The rest with the normal monthly update

```bash
aws inspector2 list-findings --filter-criteria '{
  "findingStatus":[{"comparison":"EQUALS","value":"ACTIVE"}],
  "exploitAvailable":[{"comparison":"EQUALS","value":"YES"}],
  "fixAvailable":[{"comparison":"EQUALS","value":"YES"}]}' \
  --sort-criteria field=INSPECTOR_SCORE,sortOrder=DESC --max-results 25 \
  --query 'findings[].[inspectorScore,packageVulnerabilityDetails.vulnerabilityId,resources[0].id,packageVulnerabilityDetails.vulnerablePackages[0].fixedInVersion]' --output table
```

## Fix it

| Where | How |
|---|---|
| Server | [Patch Manager](../../compute/patch-manager/index.md). Linux kernels need a restart |
| Container image | Build it again with a new base image, and **deploy** it. A new image alone doesn't change what's running |
| Lambda | Update the libraries, and publish the function again |

A finding closes by itself after the next scan. Is it still there after the update? Then look for an old version of the package next to the new one, or a restart that's still missing.

## Check before release

Inspector can check images in the build system (`inspector-sbomgen` and plug-ins for Jenkins and others), and stop a build with critical holes. That's cheaper than finding them later.

## Suppress a finding

Only if you know why it isn't dangerous for you. Write the reason and an end date into the rule. Limit it to one CVE and one resource.

## High load on Windows

The scan on Windows runs every 6 hours and can use much CPU. You can change the interval, or use scans without an agent.

## Sources

- [Scan servers](https://docs.aws.amazon.com/inspector/latest/user/scanning-ec2.html)
- [Coverage](https://docs.aws.amazon.com/inspector/latest/user/assessing-coverage.html)
- [Troubleshoot scans](https://repost.aws/knowledge-center/inspector-ec2-agent-cis-scan)

## See also

- [Patch Manager](../../compute/patch-manager/index.md)
- [Security Hub](../security-hub/index.md)
