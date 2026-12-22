---
tags:
  - aws
  - deployment
search:
  boost: 1.5
description: "EVS cluster deployment: prerequisites, VPC setup, cluster creation via AWS console or CLI, initial VCF configuration, HCX deployment, network extension..."
---
# Amazon EVS — Deploy

<!-- diagram:evs-deploy -->

<div class="kb-summary">
EVS cluster deployment: prerequisites, VPC setup, cluster creation via AWS console or CLI, initial VCF configuration, HCX deployment, network extension, and post-deploy validation checklist.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

plan: "Plan" {shape: oval}
prerequisites: "Prerequisites" {shape: rectangle}
create_evs_cluster_aws_cli: "Create EVS Cluster (AWS CLI)" {shape: rectangle}
vcf_initial_configuration: "VCF Initial Configuration" {shape: rectangle}
hcx_deployment_onpremises_side: "HCX Deployment (On-Premises Side)" {shape: rectangle}
network_extension_setup: "Network Extension Setup" {shape: rectangle}
postdeploy_validation_checklist: "Post-Deploy Validation Checklist" {shape: rectangle}
validate: "Validate" {shape: oval}

plan -> prerequisites
prerequisites -> create_evs_cluster_aws_cli
create_evs_cluster_aws_cli -> vcf_initial_configuration
vcf_initial_configuration -> hcx_deployment_onpremises_side
hcx_deployment_onpremises_side -> network_extension_setup
network_extension_setup -> postdeploy_validation_checklist
postdeploy_validation_checklist -> validate
```

## Before you begin

- **Access:** admin credentials for the target system and any upstream dependencies (DNS, NTP, vCenter, directory services)
- **Timing:** safe to run during a scheduled maintenance window; allow 1-2 hours for initial deployment
- **Dependencies:** network connectivity verified; DNS resolvable; NTP configured; any licence keys available
- **Logging:** record every IP address, hostname, and credential set assigned during this deployment

---

![Amazon EVS — Deploy — Diagram](../../../../assets/cloud-aws-evs-deploy-diagram.svg)

## Prerequisites

### AWS Account Prerequisites

Before submitting an environment creation request, check two quotas ([Service quotas for Amazon EVS](https://docs.aws.amazon.com/evs/latest/userguide/service-quotas-evs.html)): the EVS **Host count per EVS environment** quota (default 5, adjustable) and the EC2 **Running On-Demand Standard instances** quota, which is measured in vCPUs — each i4i.metal host uses 128 vCPUs, so four hosts need 512 vCPUs. Request increases early.

```bash
aws service-quotas request-service-quota-increase \
  --service-code ec2 \
  --quota-code L-1216C47A \
  --desired-value 512 \
  --region us-east-1
```


```text
Output varies; see https://docs.aws.amazon.com/cli/latest/reference/service-quotas/request-service-quota-increase.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (InvalidParameterException) when calling the RequestServiceQuotaIncrease operation: Invalid quota code: L-1216C47A` | Verify the quota code is correct by running `aws service-quotas list-service-quotas --service-code ec2 --region us-east-1`. |

Track the request until it reaches `CASE_CLOSED` with the new limit applied:

```bash
aws service-quotas get-requested-service-quota-change \
  --request-id <request-id> \
  --query 'RequestedQuota.Status'
```

### Networking Prerequisites

The VPC must be IPv4, /22 or larger, in one Availability Zone, and have DNS resolution and DNS hostnames enabled. Its DHCP option set must provide a domain name, two reachable DNS servers that hold the A/PTR records for every host and VCF appliance, and NTP ([Configure DNS and NTP](https://docs.aws.amazon.com/evs/latest/userguide/network-dhcp-dns-ntp.html)). EVS creates the 10 VLAN subnets itself; you create the service access subnet. EVS also requires a NAT gateway for outbound internet access and a transit gateway for on-premises connectivity ([Supported network configurations](https://docs.aws.amazon.com/evs/latest/userguide/plan-network-supported.html)).

```bash
# Create VPC with DNS enabled
aws ec2 create-vpc \
  --cidr-block 10.0.0.0/16 \
  --tag-specifications 'ResourceType=vpc,Tags=[{Key=Name,Value=evs-vpc}]'

aws ec2 modify-vpc-attribute --vpc-id vpc-xxx --enable-dns-support
aws ec2 modify-vpc-attribute --vpc-id vpc-xxx --enable-dns-hostnames

# Set DHCP options: two DNS servers that hold your VCF records, domain, NTP
aws ec2 create-dhcp-options \
  --dhcp-configurations \
    "Key=domain-name-servers,Values=10.0.0.53,10.0.1.53" \
    "Key=domain-name,Values=vcf.internal" \
    "Key=ntp-servers,Values=169.254.169.123"
aws ec2 associate-dhcp-options --dhcp-options-id dopt-xxx --vpc-id vpc-xxx

# Create the service access subnet (EVS creates the VLAN subnets itself)
aws ec2 create-subnet --vpc-id vpc-xxx --cidr-block 10.0.0.0/24 \
  --availability-zone us-east-1a \
  --tag-specifications 'ResourceType=subnet,Tags=[{Key=Name,Value=evs-service-access}]'

# Internet gateway + NAT gateway — EVS requires a NAT gateway for outbound internet
aws ec2 create-internet-gateway \
  --tag-specifications 'ResourceType=internet-gateway,Tags=[{Key=Name,Value=evs-igw}]'
aws ec2 attach-internet-gateway --internet-gateway-id igw-xxx --vpc-id vpc-xxx
```


```text
Output varies; see https://docs.aws.amazon.com/cli/latest/reference/ec2/create-dhcp-options.html
```

### Direct Connect Prerequisites

HCX requires low-latency connectivity between on-premises and EVS. EVS requires a transit gateway for on-premises connectivity: use a transit VIF to a Direct Connect gateway associated with the transit gateway (a private VIF or VGW on the EVS VPC is not supported), and add static TGW routes for the NSX overlay networks. Test connectivity from on-premises to the EVS management subnet before proceeding.

```bash
# Verify the transit VIF is in available state
aws directconnect describe-virtual-interfaces \
  --query 'virtualInterfaces[?virtualInterfaceType==`transit`].[virtualInterfaceId,virtualInterfaceState]'

# Confirm the VPC route tables route on-premises prefixes to the transit gateway
aws ec2 describe-route-tables --filters Name=vpc-id,Values=vpc-xxx \
  --query 'RouteTables[].Routes[?TransitGatewayId!=null]'
```


```text
Output varies; see https://docs.aws.amazon.com/cli/latest/reference/directconnect/describe-virtual-interfaces.html
```

### IAM Prerequisites

The user or role performing cluster operations needs the following minimum permissions. Attach this policy to your deployment role before running `create-environment`.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "evs:*",
        "ec2:*",
        "secretsmanager:GetSecretValue",
        "iam:CreateServiceLinkedRole"
      ],
      "Resource": "*"
    }
  ]
}
```

Amazon EVS creates its service-linked role `AWSServiceRoleForAmazonEVS` (trusted service `evs.amazonaws.com`) automatically when you create an environment ([Service-linked roles](https://docs.aws.amazon.com/evs/latest/userguide/using-service-linked-roles.html)). Create it manually only if you deleted it:

```bash
aws iam create-service-linked-role --aws-service-name evs.amazonaws.com

# Verify it was created
aws iam get-role --role-name AWSServiceRoleForAmazonEVS \
  --query 'Role.Arn'
```


```text
Output varies; see https://docs.aws.amazon.com/evs/latest/userguide/using-service-linked-roles.html
(get-role --query 'Role.Arn' prints the ARN of AWSServiceRoleForAmazonEVS)
```

The `--service-access-security-groups` option of `create-environment` takes a security group for the EVS control plane; it should allow DNS (TCP/UDP) to your DNS servers and HTTPS/SSH to the host management and management VM VLAN subnets. Security groups don't apply to the VLAN-subnet ENIs — use network ACLs for those ([Create a network ACL](https://docs.aws.amazon.com/evs/latest/userguide/evs-env-nacl-cong.html)). Example security group:

```bash
aws ec2 create-security-group \
  --group-name evs-management-sg \
  --description "EVS Management Security Group" \
  --vpc-id vpc-xxx

# Example ingress rules (adjust to the EVS User Guide requirements)
SGID=$(aws ec2 describe-security-groups \
  --filters Name=group-name,Values=evs-management-sg \
  --query 'SecurityGroups[0].GroupId' --output text)

aws ec2 authorize-security-group-ingress --group-id $SGID \
  --ip-permissions \
    'IpProtocol=tcp,FromPort=443,ToPort=443,IpRanges=[{CidrIp=10.0.0.0/8}]' \
    'IpProtocol=tcp,FromPort=902,ToPort=902,IpRanges=[{CidrIp=10.0.0.0/8}]' \
    'IpProtocol=tcp,FromPort=5671,ToPort=5671,IpRanges=[{CidrIp=10.0.0.0/8}]' \
    'IpProtocol=tcp,FromPort=8301,ToPort=8301,IpRanges=[{CidrIp=10.0.0.0/8}]'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (InvalidGroup.NotFound) when calling the AuthorizeSecurityGroupIngress operation: The security group 'sg-0a7f2c9e1b4d5f8k2' does not exist` | Add a short delay (`sleep 10`) after creating the security group before adding rules, since the group can take a few seconds to become visible to other API calls. |

Create the SSH key pair for host SSH access (DCUI access on EVS is only through the EC2 serial console):

```bash
aws ec2 create-key-pair --key-name evs-cluster-key --output text > evs-cluster-key.pem
chmod 400 evs-cluster-key.pem
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (InvalidKeyPair.Duplicate) when calling the CreateKeyPair operation: The key pair 'evs-cluster-key' already exists.` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |

## Create EVS Cluster (AWS CLI)

Submit the environment with all required parameters (EVS-deployed mode, VCF 5.2.x). `--initial-vlans` gives the CIDR blocks of the 10 VLAN subnets that EVS creates; `--connectivity-info` takes the two VPC Route Server peer IDs; `--hosts` must list the four hosts EVS requires. The full vendor sample is in [Create an environment](https://docs.aws.amazon.com/evs/latest/userguide/getting-started-create-env.html). For VCF 9.x use `--vcf-version SELF_DEPLOYED` and add hosts afterwards.

```bash
aws evs create-environment \
  --environment-name prod-evs-cluster-01 \
  --vpc-id vpc-xxx \
  --service-access-subnet-id subnet-xxx \
  --vcf-version VCF-5.2.2 \
  --terms-accepted \
  --license-info solutionKey=<vcf-solution-key>,vsanKey=<vsan-key> \
  --initial-vlans file://initial-vlans.json \
  --hosts '[
    {"hostName": "esx01", "instanceType": "i4i.metal", "keyName": "evs-cluster-key"},
    {"hostName": "esx02", "instanceType": "i4i.metal", "keyName": "evs-cluster-key"},
    {"hostName": "esx03", "instanceType": "i4i.metal", "keyName": "evs-cluster-key"},
    {"hostName": "esx04", "instanceType": "i4i.metal", "keyName": "evs-cluster-key"}
  ]' \
  --connectivity-info privateRouteServerPeerings=rsp-xxx,rsp-yyy \
  --vcf-hostnames file://vcf-hostnames.json \
  --site-id <broadcom-site-id> \
  --tags Environment=prod,Cluster=evs-01
```


```text
Output varies; see https://docs.aws.amazon.com/evs/latest/userguide/getting-started-create-env.html
(the response is an "environment" object with "environmentState": "CREATING")
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ValidationException` from CreateEnvironment (VPC) | Replace `vpc-xxx` with a valid VPC ID from your AWS account using `aws ec2 describe-vpcs`. |
    | `ValidationException` from CreateEnvironment (route server peers) | Verify the two route server peer IDs exist in the VPC using `aws ec2 describe-route-server-peers`. |
    | `ValidationException` from CreateEnvironment (key pair) | Create the EC2 key pair first using `aws ec2 create-key-pair --key-name evs-cluster-key` or use an existing key name. |

Capture the environment ID from the response, then poll until `environmentState` reaches `CREATED`.

```bash
ENV_ID=$(aws evs list-environments \
  --query 'environmentSummaries[?environmentName==`prod-evs-cluster-01`].environmentId' \
  --output text)

until [ "$(aws evs get-environment --environment-id $ENV_ID \
  --query 'environment.environmentState' --output text)" = "CREATED" ]; do
  echo "$(date): still creating..."
  sleep 120
done
echo "Cluster CREATED"
```


```text
Output varies; see https://docs.aws.amazon.com/evs/latest/userguide/verify-env-creation.html
(the loop prints "still creating..." until environmentState is CREATED)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ValidationException` from GetEnvironment (empty `$ENV_ID`) | Verify the environment name in the `--query` filter matches exactly with `aws evs list-environments`. |

Verify all hosts reached the `CREATED` state before proceeding:

```bash
aws evs list-environment-hosts \
  --environment-id $ENV_ID \
  --query 'environmentHosts[].{HostName:hostName,State:hostState,InstanceType:instanceType}' \
  --output table
```


```text
Output varies; see https://docs.aws.amazon.com/cli/latest/reference/evs/list-environment-hosts.html
(four hosts, hostState CREATED, instanceType i4i.metal)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ValidationException` from ListEnvironmentHosts | Verify that `$ENV_ID` is set correctly with `echo $ENV_ID` and matches the expected environment identifier format. |
    | `AccessDeniedException` from ListEnvironmentHosts | Add the `evs:ListEnvironmentHosts` permission to your IAM user or role's policy. |

Retrieve the SDDC Manager hostname from the environment details (there is no URL field; EVS returns the DNS hostnames you supplied):

```bash
aws evs get-environment \
  --environment-id $ENV_ID \
  --query 'environment.vcfHostnames.sddcManager' \
  --output text
```


```text
Output varies; see https://docs.aws.amazon.com/cli/latest/reference/evs/get-environment.html
(prints the SDDC Manager hostname you supplied in --vcf-hostnames)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ValidationException` from GetEnvironment | Verify the `$ENV_ID` variable is set correctly with `echo $ENV_ID` and matches the format `env-` plus 10 alphanumeric characters. |
    | `AccessDeniedException` from GetEnvironment | Ensure your AWS IAM user/role has the `evs:GetEnvironment` permission attached in the IAM policy. |

## VCF Initial Configuration

### Retrieve Credentials

EVS stores the VCF credentials as Secrets Manager secrets in your account; EVS does not document fixed secret names, so list the ARNs from the environment and read each one ([Retrieve VCF credentials](https://docs.aws.amazon.com/evs/latest/userguide/access-vcf.html)):

```bash
aws evs get-environment --environment-id $ENV_ID \
  --query 'environment.credentials[].secretArn' --output text

aws secretsmanager get-secret-value \
  --secret-id <secret-arn> \
  --query SecretString --output text
```


```text
Output varies; see https://docs.aws.amazon.com/evs/latest/userguide/access-vcf.html
```

### Access SDDC Manager and vCenter

Log in to SDDC Manager at the URL returned above. Change the default passwords immediately after first login. The vCenter URL is visible under SDDC Manager → vCenters; use `administrator@vsphere.local` with the password from Secrets Manager.

### Configure NTP Servers

NTP configuration is critical. Skewed time breaks SSO token validation and certificate issuance across all VCF components. Configure NTP in SDDC Manager before making any other changes.

SDDC Manager UI path: Administration → Network Settings → NTP Configuration → Add NTP Server

EVS hosts use the link-local Amazon Time Sync Service address `169.254.169.123` as their NTP source ([Configure DNS and NTP](https://docs.aws.amazon.com/evs/latest/userguide/network-dhcp-dns-ntp.html)).

Verify all hosts are synchronized after applying:

```bash
aws evs list-environment-hosts \
  --environment-id $ENV_ID \
  --query 'environmentHosts[].[hostName,ipAddress]' --output text
```


```text
Output varies; see https://docs.aws.amazon.com/cli/latest/reference/evs/list-environment-hosts.html
(one line per host: hostName and ipAddress)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ValidationException` from ListEnvironmentHosts | Verify that `$ENV_ID` is set correctly with `echo $ENV_ID` and matches an existing environment in your AWS account. |
    | `AccessDeniedException` from ListEnvironmentHosts | Add the `evs:ListEnvironmentHosts` permission to your IAM user or role policy. |

SSH to each ESXi host and confirm:

```bash
esxcli system time get
ntpq -p
```

### Configure DNS Entries

Create forward and reverse DNS records for all VCF components before running any SDDC Manager workflows. Missing DNS entries cause workflow failures during domain deployment and certificate generation.

Required records (adjust IPs to match your management subnet allocations):

| Hostname | IP |
|---|---|
| sddc-manager.vcf.internal | 10.0.0.10 |
| vcenter.vcf.internal | 10.0.0.11 |
| nsx-mgr-01.vcf.internal | 10.0.0.12 |
| nsx-mgr-02.vcf.internal | 10.0.0.13 |
| nsx-mgr-03.vcf.internal | 10.0.0.14 |

Verify DNS resolution is functional from within the EVS management subnet before proceeding:

```bash
nslookup sddc-manager.vcf.internal <your-dns-server>
nslookup vcenter.vcf.internal <your-dns-server>
nslookup nsx-mgr-01.vcf.internal <your-dns-server>
```

### Verify vSAN Cluster Health

```bash
# vCenter → Cluster → vSAN → Skyline Health
# All checks must pass before deploying workloads
# Pay attention to: disk balance, capacity, network health, and data integrity
```

### Enable vSphere HA

Enable HA on the cluster immediately after verifying vSAN health. Configure admission control to reserve capacity for at least one host failure.

vCenter UI path: Cluster → Configure → vSphere Availability → Edit

Recommended settings for a 3-node cluster:

- Failures and responses: Host failures cluster tolerates = 1
- Admission control: Reserve a percentage of cluster resources — CPU 33%, Memory 33%
- Heartbeat datastores: Use datastores only from the specified list (select vSAN datastore)

### Create Initial vSAN Storage Policy

Create a baseline VM storage policy before provisioning any workload VMs. This ensures all VMs are protected at the correct redundancy level from the start.

vCenter UI path: Policies and Profiles → VM Storage Policies → Create VM Storage Policy

Recommended baseline policy for a 3-node cluster:

- Name: `evs-baseline-raid1`
- Rules: vSAN — Failures to tolerate = 1, RAID-1 (Mirroring)
- Apply to: all vSAN datastores in the cluster

## HCX Deployment (On-Premises Side)

```bash
# 1. Install and activate HCX Cloud Manager in the EVS environment yourself
#    (EVS only creates the hcx VLAN subnet; see the EVS HCX pages)
# 2. Deploy HCX Manager OVA on on-premises vCenter
#    - Assign management IP, DNS, NTP
#    - Activate with your HCX license (from Broadcom)

# 3. Pair on-prem HCX Manager with EVS HCX Cloud
#    - HCX Manager UI → Site Pairing → Add Site
#    - URL: https://<evs-hcx-cloud-ip>
#    - Credentials for the EVS-side vCenter (from Secrets Manager)

# 4. Create Service Mesh (compute profile + service mesh)
#    - Compute profile: select on-prem hosts and datastores
#    - Service mesh: pair with EVS site → deploys IX, WAN opt, NE appliances
```

## Network Extension Setup

Create a Network Extension before migrating any VMs that cannot be re-IPed. NE stretches a Layer 2 segment between on-premises and EVS so that VMs retain their original IP addresses after migration. The NE appliance is deployed as part of the HCX Service Mesh.

Create a Network Extension from the HCX Manager UI:

1. HCX Manager → Network Extension → Extend Networks
2. Select the on-premises dvPortGroup or logical switch to extend
3. Select the EVS site as the destination
4. Choose the T1 gateway to connect the extended network to in EVS
5. Submit — the extension deploys in 3-5 minutes

Verify the extension status from HCX Manager:

```bash
CA=/path/to/hcx-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# HCX Manager REST API — retrieve NE status
curl -s --cacert "$CA" -u admin \
  "https://<hcx-manager-ip>/hybridity/api/networks/extension" \
  -H "Accept: application/json" | jq '.data[] | {network: .displayName, state: .state}'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `curl: (401) Unauthorized` | Verify the admin password is correct; test credentials directly in HCX Manager UI first. |

Expected state: `UP`. A state of `DEGRADED` indicates a connectivity issue between the NE appliances. Check that UDP 4500 (IPSEC NAT-T) and TCP 443 are open between the on-premises HCX appliance and the EVS HCX Cloud appliance.

## Post-Deploy Validation Checklist

### Check 1: EVS Environment State

```bash
aws evs get-environment \
  --environment-id $ENV_ID \
  --query 'environment.environmentState' \
  --output text
```


```text
Output varies; see https://docs.aws.amazon.com/evs/latest/userguide/verify-env-creation.html
(expected value: CREATED)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ValidationException` from GetEnvironment | Ensure `$ENV_ID` is set to a valid environment identifier (e.g., `aws evs list-environments` to find valid IDs). |
    | `ResourceNotFoundException` from GetEnvironment | Verify the environment exists in the current AWS region and account; check with `aws evs list-environments --region <region>`. |

Expected output: `CREATED`. Any other state requires investigation in AWS CloudTrail and SDDC Manager logs.

### Check 2: All Hosts Connected in vCenter

Log in to vCenter and navigate to the cluster. All three ESXi hosts must appear in `Connected` state. A host in `Disconnected` or `Not Responding` state indicates a management network or DNS issue.

```bash
# PowerCLI equivalent (run from a jump host with network access to vCenter)
Get-VMHost | Select Name, ConnectionState, PowerState | Format-Table -AutoSize
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Connect-VIServer : Cannot connect to vCenter server. The underlying connection was closed: Could not establish trust relationship for the SSL/TLS secure channel.` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and add it the way this tool's guide says. If the name or certificate is wrong, have its owner fix it. |

### Check 3: vSAN Health Green

vCenter → Cluster → Monitor → vSAN → Skyline Health. Every health check must show green before deploying workload VMs. Pay particular attention to:

- Network health (VTEP connectivity between all hosts)
- Disk health (all NVMe devices claimed by vSAN)
- Data integrity (no data corruption detected)

### Check 4: NSX-T Components Stable

NSX Manager UI → System → Overview. All three NSX Manager nodes must show `Stable`. Transport nodes (the ESXi hosts) must show `Success` under the Transport Nodes tab.

### Check 5: Test VM Internet Reachability

Deploy a minimal test VM on the vSAN datastore and verify it can reach the internet through the T0 router. This confirms the NSX-T uplink, T0, and T1 routing are functional end-to-end.

```bash
# From the test VM
ping -c 4 8.8.8.8
curl -s https://ifconfig.me
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: unable to get local issuer certificate` | **Stop. Don't skip the certificate check.** Get the CA certificate that signed the server certificate and pass it with `--cacert`. |

### Check 6: HCX Service Mesh Status

HCX Manager → Interconnect → Service Mesh. All appliances (IX, WAN Opt, NE) must show `Green` under the Status column. A yellow or red status requires checking the HCX system events log.

### Check 7: Secrets Rotation Verification

Amazon EVS doesn't provide managed rotation of the Secrets Manager secrets it creates; you own their lifecycle ([Manage secrets](https://docs.aws.amazon.com/evs/latest/userguide/evs-env-secret-rotation.html)). If you rotate a VCF password in SDDC Manager (Security → Password Management), update the matching Secrets Manager secret yourself, then confirm the secret's last-changed date:

```bash
aws secretsmanager describe-secret \
  --secret-id <secret-arn> \
  --query 'LastChangedDate' --output text
```

```text
Output varies; see https://docs.aws.amazon.com/cli/latest/reference/secretsmanager/describe-secret.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (ResourceNotFoundException) when calling the DescribeSecret operation: Secrets Manager can't find the specified secret.` | List the secret ARNs with `aws evs get-environment --environment-id $ENV_ID --query 'environment.credentials[].secretArn'`. |

### Check 8: Bidirectional DNS Resolution

Verify DNS works in both directions: from a VM inside EVS to on-premises hostnames, and from on-premises hosts to EVS component names.

```bash
# These reachability checks use the system's trusted CAs. For a server with an internal CA, add --cacert <ca-file>. Never skip the check with -k
# From a test VM inside EVS — resolve on-premises hostname
nslookup <on-prem-hostname> <on-prem-dns-server-ip>

# From on-premises jump host — resolve EVS components
nslookup vcenter.vcf.internal <evs-dns-server-ip>
nslookup sddc-manager.vcf.internal <evs-dns-server-ip>

# Verify vCenter is reachable from on-premises over Direct Connect
curl -o /dev/null -w "%{http_code}" https://vcenter.vcf.internal/ui/
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

Expected: `200` for the curl check. DNS failures in either direction indicate a DHCP options or forwarder misconfiguration that must be resolved before running any migrations.

---

## See also

- [Amazon EVS — How It Works](../architecture/how-it-works/)
- [Amazon EVS — Health Checks](../operations/health-checks/)
- [Amazon EVS — Common Issues](../troubleshooting/common-issues/)

## Verify

- Confirm the service or component is running and reachable
- Check management UI for any errors or warnings
- Run a basic functional test (login, read, write) to confirm end-to-end operation
