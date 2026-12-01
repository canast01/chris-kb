---
tags:
  - aws
  - troubleshooting
search:
  boost: 1.5
description: "AWS support escalation for EVS: severity levels, required data for support cases, joint VMware/AWS ticket coordination, and TAM escalation for..."
---
# Amazon EVS — Escalation

<div class="kb-summary">
AWS support escalation for EVS: severity levels, required data for support cases, joint VMware/AWS ticket coordination, and TAM escalation for production-critical issues.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>
![Amazon EVS — Escalation](../../../../assets/cloud-aws-evs-troubleshooting-escalation.svg)


```d2
direction: down

symptom: Identify Symptom {shape: diamond}
case_routing_matrix: "Case Routing Matrix" {shape: rectangle}
severity_levels: "Severity Levels" {shape: rectangle}
aws_support_case_requirements: "AWS Support Case Requirements" {shape: rectangle}
vmware_support_case_requirements: "VMware Support Case Requirements" {shape: rectangle}
tam_and_account_team_escalation: "TAM and Account Team Escalation" {shape: rectangle}
escalation_path: "Escalation Path" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> case_routing_matrix: investigate
symptom -> severity_levels: investigate
symptom -> aws_support_case_requirements: investigate
symptom -> vmware_support_case_requirements: investigate
symptom -> tam_and_account_team_escalation: investigate
symptom -> escalation_path: investigate
case_routing_matrix -> resolution
severity_levels -> resolution
aws_support_case_requirements -> resolution
vmware_support_case_requirements -> resolution
tam_and_account_team_escalation -> resolution
escalation_path -> resolution
```

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Gather first:** recent error message text, event timestamps, and affected object names
- **Scope:** confirm whether the issue affects a single object, host, cluster, or site
- **Escalation:** open a vendor support ticket before running any destructive step
- **Logging:** document each command and output — required if escalation is needed

---

## Case Routing Matrix

Use this matrix to determine who to contact first and when to open joint cases.

| Issue Type | First Contact | Escalation | Joint Case? |
|---|---|---|---|
| Host FAILED or CREATE_FAILED | AWS Support | AWS TAM after 2 hours with no progress | No — AWS owns host infrastructure |
| vSAN data loss risk (object inaccessible) | AWS Support (also Broadcom GSS with your Broadcom entitlement) | VMware TAM / Duty Manager | Yes if EVS host or ENI is also failed |
| NSX-T control plane down (Manager VMs unreachable) | AWS Support (also Broadcom GSS with your Broadcom entitlement) | VMware TAM | Yes if vSAN or host failure contributed |
| HCX migration failure | AWS Support (also Broadcom GSS for the HCX layer) | Both TAMs | Always — HCX spans both |
| EVS API error (InternalFailure / ServiceUnavailable) | AWS Support | AWS TAM after 1 hour | No |
| DX connectivity loss affecting EVS management | AWS Support | AWS TAM immediately (P1 scope) | No |
| SDDC Manager workflow stuck | AWS Support (also Broadcom GSS with your Broadcom entitlement) | VMware TAM | No |
| vCenter unreachable (not vSAN-related) | AWS Support (also Broadcom GSS with your Broadcom entitlement) | VMware TAM | No |

When an issue involves both infrastructure and software (e.g., a host failure that triggered vSAN degradation which then caused NSX-T Manager VMs to lose storage), open the AWS Support case first and, if you also open a Broadcom case, share case IDs between them. Per [Get help from AWS Support and Broadcom](https://docs.aws.amazon.com/evs/latest/userguide/get-help.html), AWS Support covers Amazon EVS, its infrastructure and VCF (including VCF configuration, HCX and NSX); Broadcom is an optional second contact with your Broadcom entitlement, and the contact for VCF subscriptions and license keys.

## Severity Levels

| Severity | Definition | AWS Response SLA |
|---|---|---|
| Critical | Production cluster down; business-critical workloads unavailable | 15 min (Enterprise) |
| High | Production degraded; significant function impaired | 1 hour |
| Medium | Non-critical failure; workaround available | 4 hours |
| Low | General question or guidance needed | 1 business day |

Enterprise Support plan required for Critical SLA. Business Support provides High = 4 hours.

## AWS Support Case Requirements

Always include this data when opening an EVS case with AWS. Missing information causes round-trip delays averaging 4-6 hours per exchange.

```bash
# 1. EVS environment and host IDs
aws evs get-environment --environment-id $ENV_ID \
  --query '[environment.environmentName, environment.environmentState, environment.environmentStatus]' --output text

aws evs list-environment-hosts --environment-id $ENV_ID \
  --query 'environmentHosts[*].[hostName,ec2InstanceId,instanceType,hostState]' --output table

# 2. CloudTrail export (last 24 hours of EVS events)
aws cloudtrail lookup-events \
  --lookup-attributes AttributeKey=EventSource,AttributeValue=evs.amazonaws.com \
  --start-time $(date -u -v-24H +%Y-%m-%dT%H:%M:%SZ) \
  --output json > cloudtrail-evs-24h.json

# 3. EC2 instance status for EVS hosts
aws ec2 describe-instance-status \
  --instance-ids $(aws evs list-environment-hosts --environment-id $ENV_ID \
    --query 'environmentHosts[*].ec2InstanceId' --output text) \
  --output json > ec2-instance-status.json

# 4. VPC and subnet configuration
aws ec2 describe-subnets \
  --filters Name=vpc-id,Values=$EVS_VPC_ID --output json > vpc-subnets.json

# 5. Symptom timeline: when did the issue start? what changed?
# Include: last successful operation timestamp, first error observed, any DX/VPN changes
```


```text title="Expected output"
(environment and host output varies: environmentState CREATED, environmentStatus PASSED/FAILED;
 one row per host with a bare-metal instanceType such as i4i.metal or r7i.metal-24xl —
 see https://docs.aws.amazon.com/cli/latest/reference/evs/list-environment-hosts.html)

{
  "Events": [
    {
      "EventId": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
      "EventName": "CreateEnvironment",
      "EventSource": "evs.amazonaws.com",
      "EventTime": "2024-01-15T14:32:18Z",
      "Username": "arn:aws:iam::123456789012:user/devops-admin"
    },
    {
      "EventId": "b2c3d4e5-f6g7-8901-bcde-f12345678901",
      "EventName": "UpdateEnvironmentHosts",
      "EventSource": "evs.amazonaws.com",
      "EventTime": "2024-01-15T18:47:52Z",
      "Username": "arn:aws:iam::123456789012:role/EVSAutomation"
    }
  ],
  "ResponseMetadata": {
    "RequestId": "req-9f8e7d6c5b4a3210",
    "HTTPStatusCode": 200
  }
}

(output written to ec2-instance-status.json)

(output written to vpc-subnets.json)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (InvalidParameterValue) when calling the ListEnvironmentHosts operation: Invalid environment ID format` | Verify that `$ENV_ID` is set correctly with `echo $ENV_ID` and matches the format `env-xxxxxxxxxxxxxxxx`. |
    | `An error occurred (UnauthorizedOperation) when calling the DescribeInstanceStatus operation: You are not authorized to perform: ec2:DescribeInstanceStatus` | Add `ec2:DescribeInstanceStatus` permission to your IAM user/role policy. |
    | `date: illegal time format` | Use `date -u -d '24 hours ago' +%Y-%m-%dT%H:%M:%SZ` on Linux systems instead of the BSD `-v` flag. |
For networking issues (HCX tunnel down, BGP failure), also include:

```bash
# VPC route tables
aws ec2 describe-route-tables \
  --filters Name=vpc-id,Values=$EVS_VPC_ID --output json > vpc-route-tables.json

# ENI status for EVS management subnet
aws ec2 describe-network-interfaces \
  --filters Name=subnet-id,Values=$EVS_MGMT_SUBNET_ID \
  --output json > eni-status.json

# DX connection state
aws directconnect describe-connections \
  --query 'connections[*].[connectionId,connectionName,connectionState,bandwidth]' \
  --output table
```


```text title="Expected output"
{
    "RouteTables": [
        {
            "RouteTableId": "rtb-0a7f2c8e9d1b4f6a2",
            "VpcId": "vpc-047e3f9c2d8b1a5e6",
            "Routes": [
                {
                    "DestinationCidrBlock": "10.0.0.0/16",
                    "GatewayId": "local",
                    "State": "active"
                },
                {
                    "DestinationCidrBlock": "0.0.0.0/0",
                    "GatewayId": "igw-0c2f8a1d9e7b3f4a5",
                    "State": "active"
                }
            ]
        }
    ]
}
{
    "NetworkInterfaces": [
        {
            "NetworkInterfaceId": "eni-0f3a8c2d1b9e7f4a6",
            "SubnetId": "subnet-0d7e2f1a9c8b3e5f4",
            "Status": "in-use",
            "PrivateIpAddress": "10.0.12.47",
            "Association": {
                "PublicIp": "203.0.113.42"
            }
        },
        {
            "NetworkInterfaceId": "eni-0a1b2c3d4e5f6g7h8",
            "SubnetId": "subnet-0d7e2f1a9c8b3e5f4",
            "Status": "available",
            "PrivateIpAddress": "10.0.12.89"
        }
    ]
}
|  connectionId          | connectionName      | connectionState | bandwidth   |
|------------------------|---------------------|-----------------|-------------|
|  dxcon-0f8a2c1d9e7b3f4 |  EVS-Primary-DX     |  available      |  10Gbps     |
|  dxcon-0a1b2c3d4e5f6g7 |  EVS-Backup-DX      |  down           |  10Gbps     |
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (InvalidParameterValue) when calling the DescribeRouteTables operation: The filter 'vpc-id' is invalid` | Verify the filter name is correct; use `Name=vpc-id` (not `vpcId`) and ensure `$EVS_VPC_ID` variable is set with `echo $EVS_VPC_ID`. |
    | `Unable to locate credentials` | Configure AWS credentials using `aws configure` or set `AWS_PROFILE`, `AWS_ACCESS_KEY_ID`, and `AWS_SECRET_ACCESS_KEY` environment variables. |
    | `An error occurred (InvalidSubnetID.NotFound) when calling the DescribeNetworkInterfaces operation: The subnet ID 'subnet-xxx' does not exist` | Confirm the subnet ID in `$EVS_MGMT_SUBNET_ID` exists in the correct region with `aws ec2 describe-subnets --region <region>`. |
## VMware Support Case Requirements


!!! danger "Support file commands removed"
    The old commands put a **password in the command**. It could be saved in terminal history or seen by others on that computer. If a real password was used, **tell the security team**. They also skipped the certificate check, so a fake server could have captured the password. Follow the official guides for your exact versions. Ask Broadcom and AWS support what they need, and **what's in each file**. Get approval, and only use each vendor's official secure upload. This is general safety guidance. The commands weren't checked against a vendor guide.

Additional data for VMware support cases:

```powershell
# VCF version and build numbers
Connect-VIServer -Server $VCENTER -User administrator@vsphere.local -Password $PASS
$vcenter = Get-View -Id "ServiceInstance"
Write-Host "vCenter build: $($vcenter.Content.About.Build)"
Write-Host "vCenter version: $($vcenter.Content.About.Version)"

# Host build info
Get-VMHost | Select Name, Build, Version

# vSAN cluster health summary for case description
$cluster = Get-Cluster
$vsanHealth = Get-VsanView -Id "VsanVcClusterHealthSystem-vsan-cluster-health-system"
$summary = $vsanHealth.QueryVsanClusterHealthSummary(
    $cluster.Id, $null, $null, $true, $null, $null, "defaultView")
Write-Host "Overall vSAN health: $($summary.OverallHealth)"
$summary.Groups | Where-Object { $_.GroupHealth -ne "green" } | ForEach-Object {
    Write-Host "DEGRADED: $($_.GroupName)"
}
```

For SR (Service Request) submission, include the VCF version (from SDDC Manager → Dashboard → Version), the support bundle file URLs, and the PowerCLI output above in the case description.

## TAM and Account Team Escalation

Escalate to your AWS TAM when:
- A P1 production outage has no progress after 4 hours with standard AWS Support.
- There is a risk of data loss (vSAN objects inaccessible, host with encrypted datastores unrecoverable).
- The issue spans both AWS and VMware and neither vendor is making progress.
- A scheduled maintenance window is at risk and business impact is imminent.

```bash
# Set severity to Critical via AWS Support console
# Support → Cases → Open case → Severity: Critical (Business-impacting)
# OR via AWS Support API:
aws support create-case \
  --subject "EVS Production Cluster Outage - Environment $ENV_ID" \
  --service-code "<evs-service-code>" \
  --severity-code "critical" \
  --category-code "general-guidance" \
  --communication-body "Environment ID: $ENV_ID
Host names / EC2 instance IDs: <list>
Issue: <description>
Impact: Production workloads unavailable since <timestamp>
Steps taken: <what has been tried>

CloudTrail export attached. EC2 instance status attached."
```


```text
Output varies; see https://docs.aws.amazon.com/cli/latest/reference/support/create-case.html
(the response returns the new caseId)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | Invalid severity code | The `critical` severity requires an Enterprise-tier plan; use `urgent` on Business Support. List valid codes with `aws support describe-severity-levels`. |
    | `An error occurred (AccessDeniedException) when calling the CreateCase operation: User is not authorized to perform: support:CreateCase` | Attach the `AWSSupportAccess` IAM policy to the user or role executing this command. |
    | Invalid service code | Look up the Amazon EVS service code with `aws support describe-services` and use the returned `code` value (do not use the VMware Cloud on AWS code — that is a different service). |
Expected response times by support tier:

| Plan | Critical | High | Medium |
|---|---|---|---|
| Enterprise | 15 minutes (24/7 phone) | 1 hour | 4 hours |
| Business | 1 hour (24/7 phone for critical) | 4 hours | 12 hours |
| Developer | Not available | Not available | 12 business hours |

Amazon EVS requires an AWS Business, Enterprise On-Ramp, or Enterprise Support plan ([Get help](https://docs.aws.amazon.com/evs/latest/userguide/get-help.html)); Developer and Basic plans are not sufficient. AWS Support covers EVS, its infrastructure and VCF; for VCF configuration or VMware products (HCX, NSX, VCF Operations) you can also contact Broadcom with your Broadcom entitlement, and VCF subscriptions/license keys go to Broadcom.

To request TAM engagement on an existing case, add a case correspondence explicitly asking for TAM review: "Requesting TAM review — P1 production outage with no resolution progress in 4 hours." Your TAM will join the case within 30 minutes during business hours or can be reached directly by phone.

## Escalation Path

```text
EVS Infrastructure Issue (host, ENI, VPC, DX):
  1. Open AWS support case (severity Critical or High)
  2. Phone: available for Business/Enterprise support plans
     Enterprise: 24×7 phone access; Business: 24×7 for Critical
  3. Provide: environment ID, host ID, CloudTrail export, EC2 status
  4. If no progress in 1-2 hours: request TAM (Technical Account Manager)

VCF Software Issue (vSAN, NSX-T, vCenter, SDDC Manager):
  1. Open VMware support case (Broadcom Support portal)
  2. Provide: vSAN/NSX support bundle, VCF version, SDDC Manager logs
  3. For joint issues (e.g., NSX-T can't communicate over EVS ENI):
     Open both AWS and VMware cases and reference each other's case ID

Both vendors involved (most common for HCX issues):
  1. Open AWS case for network layer (ENI, SG, DX, VPC routing)
  2. Open VMware case for HCX application layer
  3. Note: AWS and VMware have joint escalation process for EVS
```

## Post-Incident Review

After any P1 or P2 EVS incident, conduct a post-incident review before closing the support case.

Steps for post-incident review:
1. Document the full timeline: when the issue started, when it was detected, when each diagnostic step was taken, when resolution was achieved.
2. Identify the root cause using a 5-why analysis. Ask "why did this happen?" five times to reach the underlying systemic cause rather than the proximate cause.
3. Request the Root Cause Analysis (RCA) document from AWS and/or VMware. AWS Enterprise Support provides formal RCA documents for P1 incidents. VMware/Broadcom provides these for Critical SRs with data loss risk.
4. Document corrective actions: what changes to monitoring, runbooks, or architecture will prevent recurrence.
5. Add the timeline, root cause, and corrective actions to the team runbook for this issue category.

```text
RCA document request (add to support case correspondence):

"Please provide a formal Root Cause Analysis document for this incident.
Include:
- Timeline of events on the AWS/VMware infrastructure side
- Root cause of the failure
- AWS/VMware corrective actions taken or planned
- Recommended customer-side preventive measures

This is required for our internal post-incident review process."
```

For recurring issues (same root cause appearing more than once), escalate to your AWS TAM and request a Well-Architected Review for your EVS environment. AWS offers a focused EVS review that covers resiliency, networking, and operations best practices.

---

## See also

- [Amazon EVS — Diagnostics](../diagnostics/)
- [Amazon EVS — Common Issues](../common-issues/)

## Verify resolution

- Confirm the original symptom no longer occurs
- Check logs for any residual errors related to the issue
- Monitor for 10–15 minutes to confirm the fix is stable
