---
tags:
  - aws
  - operations
description: "AWS CLI commands for EVS cluster and host management, PowerCLI for vSphere operations, NSX-T REST API for network queries, and HCX API for migration..."
---
# Amazon EVS — CLI Reference

<div class="kb-summary">
AWS CLI commands for EVS cluster and host management, PowerCLI for vSphere operations, NSX-T REST API for network queries, and HCX API for migration management on EVS bare-metal hosts.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>
![Amazon EVS — CLI Reference](../../../../assets/cloud-aws-evs-operations-cli-reference.svg)

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## EVS CLI Quick Reference

| Action | Command |
|---|---|
| List all environments | `aws evs list-environments --output table` |
| Get environment details | `aws evs get-environment --environment-id env-xxx` |
| List hosts in environment | `aws evs list-environment-hosts --environment-id env-xxx --output table` |
| Show one host (there is no get-host command) | `aws evs list-environment-hosts --environment-id env-xxx --query "environmentHosts[?hostName=='esxi-host-05']"` |
| Add a host | `aws evs create-environment-host --environment-id env-xxx --host hostName=esxi-host-05,keyName=my-key,instanceType=i4i.metal` |
| Remove a host | **Decommission it in SDDC Manager first.** See [delete-environment-host](#delete-environment-host) |
| List environment VLANs | `aws evs list-environment-vlans --environment-id env-xxx` |
| List VCF/ESX versions and instance types | `aws evs get-versions` |
| Create new environment | `aws evs create-environment --cli-input-json file://evs-env.json` |
| Check environment tags | `aws evs list-tags-for-resource --resource-arn arn:aws:evs:...` |
| Update environment tags | `aws evs tag-resource --resource-arn arn:aws:evs:... --tags Env=prod` |

The full command list is in the [AWS CLI `evs` reference](https://docs.aws.amazon.com/cli/latest/reference/evs/). Host records are keyed by `hostName`; the API has no host ID, and `delete-environment-host` takes `--host-name`.

## AWS EVS CLI

### list-environments

```bash
aws evs list-environments \
  --query 'environmentSummaries[*].[environmentId,environmentName,environmentState,createdAt]' \
  --output table
```

```text
Output varies; see https://docs.aws.amazon.com/cli/latest/reference/evs/list-environments.html
(environmentState is one of CREATING, CREATED, DELETING, DELETED, CREATE_FAILED)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `AccessDeniedException` | Ensure the IAM user or role has the `evs:ListEnvironments` permission attached in their policy. |
    | `Unable to locate credentials. You can configure credentials by running "aws configure".` | Configure AWS credentials using `aws configure` or set `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` environment variables. |

### get-environment

```bash
aws evs get-environment --environment-id env-abcde12345
```

```text title="Sample response (AWS EVS User Guide, abridged)"
{
 "environment": {
 "environmentId": "env-abcde12345",
 "environmentState": "CREATED",
 "environmentArn": "arn:aws:evs:us-east-2:111122223333:environment/env-abcde12345",
 "environmentName": "testEnv",
 "vpcId": "vpc-1234567890abcdef0",
 "serviceAccessSubnetId": "subnet-01234a1b2cde1234f",
 "vcfVersion": "VCF-5.2.2",
 ...
 }
}
Full sample: https://docs.aws.amazon.com/evs/latest/userguide/verify-env-creation.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ResourceNotFoundException` | The environment ID does not exist in this Region or is `DELETED`; verify it with `aws evs list-environments`. |
    | `AccessDeniedException` | Add the `evs:GetEnvironment` permission to your IAM user or role policy. |
    | `Unable to locate credentials` | Configure AWS credentials using `aws configure` or set `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` environment variables. |

Extract key fields with `--query`:

```bash
aws evs get-environment --environment-id env-abcde12345 \
  --query 'environment.{ID:environmentId,Name:environmentName,State:environmentState,Status:environmentStatus,VcfVersion:vcfVersion,VPCID:vpcId}' \
  --output table
```

```text
Output varies; see https://docs.aws.amazon.com/cli/latest/reference/evs/get-environment.html
(vcfVersion is VCF-5.2.1, VCF-5.2.2 or SELF_DEPLOYED; environmentStatus is PASSED, FAILED or UNKNOWN)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ResourceNotFoundException` | Verify the environment ID exists in your Region using `aws evs list-environments`. |
    | `ValidationException` | The environment ID must match the pattern `env-` followed by 10 alphanumeric characters. |
    | `Unable to locate credentials` | Configure AWS credentials using `aws configure` or set `AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY` environment variables. |

### create-environment

EVS-deployed mode (Amazon EVS installs VCF 5.2.x and creates four hosts). The required options are `--vpc-id`, `--service-access-subnet-id`, `--vcf-version`, `--terms-accepted` and `--initial-vlans`; EVS-deployed mode also needs `--license-info`, `--hosts` (four), `--connectivity-info` (two route server peer IDs), `--vcf-hostnames` and `--site-id`. For VCF 9.x use `--vcf-version SELF_DEPLOYED`, which does not accept `--license-info`, `--hosts`, `--vcf-hostnames`, `--site-id` or `--connectivity-info`. A complete, vendor-written request is in [Create an environment](https://docs.aws.amazon.com/evs/latest/userguide/getting-started-create-env.html).

```bash
aws evs create-environment \
  --environment-name evs-prod-cluster \
  --vpc-id vpc-1234567890abcdef0 \
  --service-access-subnet-id subnet-01234a1b2cde1234f \
  --vcf-version VCF-5.2.2 \
  --terms-accepted \
  --kms-key-id arn:aws:kms:us-east-1:123456789012:key/mrk-xxx \
  --license-info solutionKey=00000-00000-00000-abcde-11111,vsanKey=00000-00000-00000-abcde-22222 \
  --initial-vlans file://initial-vlans.json \
  --hosts file://hosts.json \
  --connectivity-info privateRouteServerPeerings=rsp-1234567890abcdef0,rsp-abcdef01234567890 \
  --vcf-hostnames file://vcf-hostnames.json \
  --site-id my-site-id
```

```text
Output varies; see https://docs.aws.amazon.com/evs/latest/userguide/getting-started-create-env.html
(the response is an "environment" object with "environmentState": "CREATING")
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ValidationException` | An input fails the API constraints (for example a VLAN CIDR outside /28 to /24, an unsupported `--vcf-version`, or EVS-deployed-only options passed with `SELF_DEPLOYED`); read `fieldList` in the error. |
    | `AccessDeniedException` | Add `evs:CreateEnvironment` (and the EC2/Secrets Manager/KMS permissions the User Guide lists) to your IAM principal. |

### create-environment-host

```bash
aws evs create-environment-host \
  --environment-id env-abcde12345 \
  --host '{
    "instanceType": "i4i.metal",
    "keyName": "evs-cluster-key",
    "hostName": "evs-host-05",
    "placementGroupId": "pg-0123456789abcdef0"
  }'
```

```text
Output varies; see https://docs.aws.amazon.com/cli/latest/reference/evs/create-environment-host.html
(the response holds "environmentSummary" and "host"; host.hostState starts as CREATING)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ValidationException` | Check the environment ID, that `instanceType` is supported for the environment's VCF version (VCF 5.2.x: i4i.metal, i7i.metal-24xl, i7i.metal-48xl), and that `placementGroupId` and `dedicatedHostId` are not both set. |
    | `ThrottlingException` | Retry with backoff. |
    | `AccessDeniedException` | Add `evs:CreateEnvironmentHost` to your IAM policy. |

### list-environment-hosts

```bash
aws evs list-environment-hosts --environment-id env-abcde12345 \
  --query 'environmentHosts[*].[hostName,ipAddress,instanceType,hostState,createdAt]' \
  --output table
```

```text
Output varies; see https://docs.aws.amazon.com/cli/latest/reference/evs/list-environment-hosts.html
(hostState is one of CREATING, CREATED, UPDATING, DELETING, DELETED, CREATE_FAILED, UPDATE_FAILED;
 instanceType is i4i.metal, i7i.metal-24xl, i7i.metal-48xl, r7i.metal-24xl or r7i.metal-48xl)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ResourceNotFoundException` | Verify the environment ID is correct using `aws evs list-environments`. |
    | `AccessDeniedException` | Add the `evs:ListEnvironmentHosts` permission to your IAM policy. |
    | `Unable to locate credentials` | Configure AWS credentials using `aws configure` or set `AWS_PROFILE`, `AWS_ACCESS_KEY_ID`, and `AWS_SECRET_ACCESS_KEY` environment variables. |

Filter only hosts in the `CREATED` state:

```bash
aws evs list-environment-hosts --environment-id env-abcde12345 \
  --query 'environmentHosts[?hostState==`CREATED`].[hostName,instanceType,ec2InstanceId]' \
  --output table
```

```text
Output varies; see https://docs.aws.amazon.com/cli/latest/reference/evs/list-environment-hosts.html
(EVS hosts are always bare-metal instance types; see the list above)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ValidationException` | Verify the environment ID matches the format `env-` followed by 10 alphanumeric characters (check with `aws evs list-environments`). A list call on an environment that is still initializing also returns this error. |
    | `AccessDeniedException` | Add the `evs:ListEnvironmentHosts` permission to your IAM policy or assume a role with EVS read access. |

### delete-environment-host

For VCF 5.2.x (EVS-deployed), decommission the host in SDDC Manager first (remove it from its cluster, then decommission it), as described in [Delete a host (VCF 5.x)](https://docs.aws.amazon.com/evs/latest/userguide/evs-env-delete-host.html). Before you remove it, put the ESXi host in vSphere maintenance mode and verify vSAN BytesToSync is 0.

```bash
aws evs delete-environment-host \
  --environment-id env-abcde12345 \
  --host-name esxi-host-05
```

```text
Output varies; see https://docs.aws.amazon.com/cli/latest/reference/evs/delete-environment-host.html
(the response holds "environmentSummary" and "host"; host.hostState moves to DELETING, then DELETED)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ResourceNotFoundException` | Verify the environment ID exists with `aws evs list-environments` and that the host name is listed by `aws evs list-environment-hosts`. |
    | `ValidationException` | Check `--environment-id` and `--host-name` values; the command takes a host name, not an ID. |

Poll until the host is removed:

```bash
watch -n 30 "aws evs list-environment-hosts --environment-id env-abcde12345 \
  --query 'environmentHosts[].[hostName,hostState]' --output table"
```

```text
Output varies; see https://docs.aws.amazon.com/evs/latest/userguide/evs-env-delete-host.html
(the deleted host disappears from the list or shows hostState DELETED)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ValidationException` | Verify the environment ID matches the pattern `env-` followed by 10 alphanumeric characters using `aws evs list-environments --query 'environmentSummaries[*].environmentId'`. |
    | `Unable to locate credentials` | Configure AWS credentials using `aws configure` or ensure the `AWS_PROFILE`, `AWS_ACCESS_KEY_ID`, and `AWS_SECRET_ACCESS_KEY` environment variables are set. |
    | `AccessDeniedException` | Add the `evs:ListEnvironmentHosts` permission to your IAM user or role policy. |
## vSphere PowerCLI

Connect to vCenter before running any PowerCLI commands:

```powershell
Connect-VIServer -Server vcenter.vcf.internal \
  -User administrator@vsphere.local \
  -Password 'P@ssw0rd'
```

### Cluster and Host Queries

```powershell
# All clusters with HA and DRS status
Get-Cluster | Select Name, HAEnabled, DRSEnabled, @{N="Hosts";E={($_ | Get-VMHost).Count}}

# Hosts in a specific cluster
Get-Cluster -Name "EVS-Management-Cluster" | Get-VMHost | `
  Select Name, ConnectionState, PowerState, NumCpu, MemoryTotalGB, MemoryUsageGB

# Hosts filtered by connection state
Get-VMHost | Where-Object { $_.ConnectionState -eq "Connected" } | `
  Select Name, NumCpu, MemoryTotalGB

# Hosts with low free memory (flag those with <10% free)
Get-VMHost | Select Name, MemoryTotalGB, MemoryUsageGB, `
  @{N="MemFreePct";E={[math]::Round((1-($_.MemoryUsageGB/$_.MemoryTotalGB))*100,1)}} | `
  Where-Object { $_.MemFreePct -lt 10 }
```

### VM Queries

```powershell
# All VMs with host and power state
Get-VM | Select Name, PowerState, NumCpu, MemoryGB, @{N="Host";E={$_.VMHost.Name}} | Sort Name

# VMs on a specific datastore
Get-Datastore -Name "vsanDatastore" | Get-VM | Select Name, PowerState, VMHost

# Powered-off VMs only
Get-VM | Where-Object { $_.PowerState -eq "PoweredOff" } | Select Name, VMHost

# VMs by CPU usage (descending)
Get-VM | Where-Object { $_.PowerState -eq "PoweredOn" } | `
  Select Name, @{N="CPUUsageMHz";E={$_.ExtensionData.Summary.QuickStats.OverallCpuUsage}} | `
  Sort CPUUsageMHz -Descending | Select -First 10
```

### Datastore Queries

```powershell
# All datastores with capacity
Get-Datastore | Select Name, Type, CapacityGB, FreeSpaceGB, `
  @{N="UsedGB";E={[math]::Round($_.CapacityGB - $_.FreeSpaceGB,1)}}, `
  @{N="UsedPct";E={[math]::Round((1-($_.FreeSpaceGB/$_.CapacityGB))*100,1)}}

# vSAN datastore free space alert (flag if <20% free)
Get-Datastore -Name "vsanDatastore" | `
  Select Name, CapacityGB, FreeSpaceGB, `
  @{N="FreePct";E={[math]::Round(($_.FreeSpaceGB/$_.CapacityGB)*100,1)}}
```

### vSAN Health and Resync

```powershell
# vSAN cluster health summary
$cluster = Get-Cluster -Name "EVS-Management-Cluster"
$vsanHealth = Get-VsanView -Id "VsanVcClusterHealthSystem-vsan-cluster-health-system"
$result = $vsanHealth.QueryVsanClusterHealthSummary($cluster.Id,$null,$null,$true,$null,$null,"defaultView")
$result.Groups | Select GroupName, GroupHealth

# vSAN disk groups per host
Get-VsanDiskGroup | Select VMHost, `
  @{N="CacheDisks";E={($_.ExtensionData.SSD).Count}}, `
  @{N="CapacityDisks";E={($_.ExtensionData.NonSSD).Count}}

# vSAN resync status (BytesToSync must be 0 before removing a host)
Get-VsanResyncDashboard -Cluster (Get-Cluster "EVS-Management-Cluster") | `
  Select BytesToSync, RecoveryETA
```

### vMotion and Maintenance Mode

!!! danger "Maintenance mode commands removed"
    A comment said the command did **vSAN full data evacuation**, but `-Evacuate` moves VMs. **It doesn't set how vSAN data is moved.** Another command moved every VM on a host. Amazon EVS clusters use vSAN, so the wrong choice could make data unavailable. If a change may have started, don't repeat or undo it. Check vSAN health and every VM in vCenter, and contact the VMware team and Broadcom support. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. The safety steps are general guidance.

For maintenance mode, follow the checked steps on the [PowerCLI procedures page](../../../../virtualization/vmware/products/powercli/operations/procedures.md#put-host-in-maintenance-mode). **Choose the vSAN data migration option with the VMware team, using Broadcom's vSAN guide.** To remove a host, see the [procedures page](procedures.md#remove-a-host).

## NSX-T API

Set variables before running curl commands:

```bash
NSX_MANAGER="https://nsx-manager.vcf.internal"
NSX_USER="admin"
NSX_PASS="VMware1!VMware1!"
```


```text title="Expected output"
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bash: NSX_MANAGER: command not found` | Ensure you are using `export` before the variable name if you intend to set it as an environment variable, or remove the leading space if copy-pasted incorrectly. |
    | `bash: syntax error near unexpected token '!'` | Escape the exclamation mark in the password with a backslash (`VMware1\!VMware1\!`) or wrap the entire password in single quotes instead of double quotes. |
### Cluster Status

```bash
curl -sk -u "${NSX_USER}:${NSX_PASS}" \
  "${NSX_MANAGER}/api/v1/cluster/status" | \
  python3 -c "import sys,json; d=json.load(sys.stdin); \
  [print(f'{k}: {v}') for k,v in d.items() if k in ['control_cluster_status','mgmt_cluster_status']]"
```


```text title="Expected output"
control_cluster_status: STABLE
mgmt_cluster_status: STABLE
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: command not found` | Use `python3 -c` with json module (as shown) instead of piping to jq, or install jq with `apt-get install jq` / `yum install jq`. |
    | `curl: (7) Failed to connect to <NSX_MANAGER>: Name or service not known` | Verify the `NSX_MANAGER` environment variable is set correctly with `echo $NSX_MANAGER` and that the hostname/IP is resolvable from your network. |
### Transport Nodes

```bash
# List all transport nodes
curl -sk -u "${NSX_USER}:${NSX_PASS}" \
  "${NSX_MANAGER}/api/v1/transport-nodes" | \
  python3 -c "
import sys, json
d = json.load(sys.stdin)
for n in d.get('results', []):
    print(n['display_name'], n.get('resource_type',''), n.get('state',''))
"

# Filter Edge Nodes only
curl -sk -u "${NSX_USER}:${NSX_PASS}" \
  "${NSX_MANAGER}/api/v1/transport-nodes?node_types=EdgeNode" | \
  python3 -c "
import sys, json
d = json.load(sys.stdin)
for n in d.get('results', []):
    print(n['display_name'], n.get('state',''))
"

# Filter Host Nodes only
curl -sk -u "${NSX_USER}:${NSX_PASS}" \
  "${NSX_MANAGER}/api/v1/transport-nodes?node_types=HostNode" | \
  python3 -c "
import sys, json
d = json.load(sys.stdin)
for n in d.get('results', []):
    print(n['display_name'], n.get('state',''))
"
```


```text title="Expected output"
edge-node-01 EdgeNode UP
edge-node-02 EdgeNode UP
host-node-esx01.lab.local HostNode UP
host-node-esx02.lab.local HostNode UP
host-node-esx03.lab.local HostNode UP
edge-node-01 UP
edge-node-02 UP
host-node-esx01.lab.local UP
host-node-esx02.lab.local UP
host-node-esx03.lab.local UP
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to 192.168.1.50 port 443: Connection refused` | Verify NSX_MANAGER variable is set correctly and the NSX appliance is reachable on the network. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)` | Confirm NSX_USER and NSX_PASS credentials are correct; invalid credentials return HTML error pages instead of JSON. |
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
### Logical Routers

```bash
curl -sk -u "${NSX_USER}:${NSX_PASS}" \
  "${NSX_MANAGER}/api/v1/logical-routers" | \
  python3 -c "
import sys, json
d = json.load(sys.stdin)
for r in d.get('results', []):
    print(r['display_name'], r['router_type'], r.get('high_availability_mode',''))
"
```


```text
Output varies; see https://docs.aws.amazon.com/evs/latest/userguide/plan-nsx-design.html
(an EVS environment has exactly one Tier-0 gateway, on a two-node Active/Standby Edge cluster)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)` | Verify NSX_MANAGER, NSX_USER, and NSX_PASS environment variables are set correctly and the API endpoint is reachable. |
    | `curl: (7) Failed to connect to <hostname> port 443: Connection refused` | Confirm the NSX Manager hostname/IP is correct and the management cluster is running and accessible from your network. |
### Firewall Sections

```bash
curl -sk -u "${NSX_USER}:${NSX_PASS}" \
  "${NSX_MANAGER}/api/v1/firewall/sections" | \
  python3 -c "
import sys, json
d = json.load(sys.stdin)
for s in d.get('results', []):
    rule_count = s.get('rule_count', 0)
    print(f\"{s['display_name']:<40} rules={rule_count:<5} type={s.get('section_type','')}\")
"
```


```text title="Expected output"
Infrastructure                           rules=12   type=LAYER3
DMZ-Ingress                              rules=8    type=LAYER3
Database-Protection                      rules=15   type=LAYER3
Kubernetes-Egress                        rules=6    type=LAYER3
Legacy-Systems                           rules=23   type=LAYER3
Default-Drop                             rules=1    type=LAYER3
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to 192.168.1.50 port 443: Connection refused` | Verify NSX Manager is running and accessible at the hostname/IP specified in `$NSX_MANAGER`, and check network connectivity. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)` | Confirm `$NSX_USER` and `$NSX_PASS` credentials are correct; invalid credentials return HTML error pages instead of JSON. |
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
## HCX API

Set variables before running HCX commands:

```bash
HCX_MANAGER="https://hcx-cloud.vcf.internal"
HCX_USER="administrator@vsphere.local"
HCX_PASS="P@ssw0rd"
```


```text title="Expected output"
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `bash: HCX_MANAGER: command not found` | Ensure you are using `=` without spaces around the equals sign for variable assignment. |
    | `bash: administrator@vsphere.local: command not found` | Verify the entire variable assignment is on one line and properly quoted if the value contains special characters. |
Authenticate and get a session token:

```bash
HCX_TOKEN=$(curl -sk -X POST \
  "${HCX_MANAGER}/hybridity/api/sessions" \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"${HCX_USER}\",\"password\":\"${HCX_PASS}\"}" | \
  python3 -c "import sys,json; print(json.load(sys.stdin).get('data',{}).get('token',''))")
```


```text title="Expected output"
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJhZG1pbiIsImV4cCI6MTcwOTMxNjgwMCwiaWF0IjoxNzA5MzAwNDAwLCJqdGkiOiI0ZjU4YTJjYy1lYzQyLTQ0ZDItOWY0Yi1hYzNmNWI2ZDc4OTAifQ.kX9mZ2pL8qR5vN3jW7sT4uY6bA9cD2eF1gH0jK4mN5o
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to port 443: Connection refused` | Verify the HCX_MANAGER variable is set correctly and the HCX appliance is reachable on the network. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)` | Check that HCX_USER and HCX_PASS credentials are correct; the API returned an error response instead of valid JSON. |
    | `KeyError: 'data'` | Confirm the HCX API version matches your documentation; the response structure may differ if the token is at a different path in the JSON hierarchy. |
### Service Mesh Status

```bash
curl -sk -H "x-hm-authorization: ${HCX_TOKEN}" \
  "${HCX_MANAGER}/hybridity/api/interconnect/links" | \
  python3 -c "
import sys, json
d = json.load(sys.stdin)
for link in d.get('data', []):
    print(link.get('displayName',''), link.get('status',''), link.get('endpointType',''))
"
```


```text title="Expected output"
HCX-Link-01 UP CLOUD
HCX-Link-02 UP ON_PREMISES
HCX-Link-03 DOWN ON_PREMISES
HCX-Link-04 UP CLOUD
HCX-Link-05 DEGRADED ON_PREMISES
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)` | Verify the HCX_TOKEN and HCX_MANAGER environment variables are set correctly with `echo $HCX_TOKEN` and `echo $HCX_MANAGER`. |
    | `curl: (7) Failed to connect to <manager-ip> port 443: Connection refused` | Confirm the HCX Manager is running and accessible at the specified endpoint with `curl -sk https://${HCX_MANAGER}/hybridity/api/health`. |
### Migration Job Status

```bash
curl -sk -H "x-hm-authorization: ${HCX_TOKEN}" \
  "${HCX_MANAGER}/hybridity/api/vmotion/jobs" | \
  python3 -c "
import sys, json
d = json.load(sys.stdin)
for job in d.get('data', []):
    print(job.get('displayName',''), job.get('state',''), job.get('progressPercent',''), '%')
"
```


```text title="Expected output"
vMotion-VM-prod-01 COMPLETED 100 %
vMotion-VM-prod-02 COMPLETED 100 %
vMotion-VM-staging-03 IN_PROGRESS 67 %
vMotion-VM-dev-04 QUEUED 0 %
vMotion-VM-prod-05 FAILED 45 %
vMotion-VM-prod-06 COMPLETED 100 %
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `curl: (7) Failed to connect to <ip>: Connection refused` | Ensure HCX Manager is running and accessible; verify HCX_MANAGER environment variable is set to the correct IP/hostname and port (e.g., `export HCX_MANAGER="https://192.168.1.100:443"`). |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1` | Verify the HCX_TOKEN is valid and not expired; check that the API endpoint returns valid JSON by testing `curl -sk -H "x-hm-authorization: ${HCX_TOKEN}" "${HCX_MANAGER}/hybridity/api/vmotion/jobs"` directly. |
### Start a vMotion Migration

```bash
curl -sk -X POST \
  -H "x-hm-authorization: ${HCX_TOKEN}" \
  -H "Content-Type: application/json" \
  "${HCX_MANAGER}/hybridity/api/vmotion" \
  -d '{
    "migrationType": "vMotion",
    "migrations": [
      {
        "srcVM": {
          "objectType": "VirtualMachine",
          "id": "vm-123",
          "name": "myvm"
        },
        "destNetworkMapping": [
          {
            "srcNetwork": { "name": "on-prem-pg" },
            "destNetwork": { "name": "evs-segment-prod" }
          }
        ],
        "destDatastore": { "name": "vsanDatastore" },
        "destFolder": { "name": "Migrated-VMs" },
        "destCluster": { "name": "EVS-Management-Cluster" }
      }
    ]
  }'
```


```text title="Expected output"
{
  "id": "migration-task-8f4a2c91-7e3d-4b9a-a1c2-5d8e9f2b3a4c",
  "status": "QUEUED",
  "migrationType": "vMotion",
  "startTime": "2024-01-15T14:32:18.456Z",
  "migrations": [
    {
      "id": "mig-001",
      "srcVM": {
        "id": "vm-123",
        "name": "myvm"
      },
      "destCluster": "EVS-Management-Cluster",
      "destDatastore": "vsanDatastore",
      "status": "PENDING",
      "progress": 0
    }
  ]
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (7) Failed to connect to hcx-manager.corp.local port 443: Connection refused` | Verify HCX_MANAGER environment variable is set correctly and the HCX Manager appliance is running and network-accessible. |
    | `{"error": "Invalid token", "code": 401}` | Ensure HCX_TOKEN is valid and not expired; regenerate the token from the HCX Manager UI if necessary. |
    | `{"error": "Network 'on-prem-pg' not found", "code": 404}` | Confirm the source network name matches exactly in the on-premises vCenter and that network mappings are configured in HCX before initiating migration. |
## esxcli — ESXi Host Diagnostics

SSH to an ESXi host (enable SSH via vCenter or DCUI first):

```bash
ssh root@evs-host-01.vcf.internal
```


```text title="Expected output"
The authenticity of host 'evs-host-01.vcf.internal (10.42.18.15)' can't be established.
ECDSA key fingerprint is SHA256:aBcD1EfGhIjKlMnOpQrStUvWxYz2A3B4C5D6E7F8G.
Are you sure you want to continue connecting (yes/no)? yes
Warning: Permanently added 'evs-host-01.vcf.internal,10.42.18.15' (ECDSA) to the list of known hosts.
Last login: Wed Jan 15 14:32:18 2025 from 10.42.10.8
[root@evs-host-01 ~]#
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ssh: Could not resolve hostname evs-host-01.vcf.internal: Name or service not known` | Verify DNS resolution with `nslookup evs-host-01.vcf.internal` or update `/etc/hosts` with the correct IP address. |
    | `Permission denied (publickey,gssapi-keyex,gssapi-with-mic)` | Ensure your SSH key is added to the remote host's `~/.ssh/authorized_keys` or configure password authentication in `/etc/ssh/sshd_config`. |
    | `ssh: connect to host evs-host-01.vcf.internal port 22: Connection timed out` | Check network connectivity and firewall rules; verify the host is reachable with `ping evs-host-01.vcf.internal` or `nc -zv evs-host-01.vcf.internal 22`. |
```bash
# Storage adapter list
esxcli storage core adapter list

# vSAN disk list on this host
esxcli vsan storage list

# NVMe device list (hosts with local NVMe use it for vSAN ESA; r7i hosts are diskless)
esxcli nvme device list

# VMkernel interface list
esxcli network ip interface list

# VMkernel routing table
esxcli network ip route list

# vSAN health check from host level
esxcli vsan health cluster list

# Test VMkernel reachability (MTU-aware)
vmkping -I vmk0 <target-ip>
vmkping -I vmk1 <vtep-gateway-ip>   # NSX-T VTEP VMkernel

# Check NVMe device health
esxcli nvme device get -A vmhba1

# List running VMs on this host
vim-cmd vmsvc/getallvms
```


```text title="Expected output"
Name    Driver      Link  Speed  Duplex  MTU  Description
vmhba0  ahci        Up    Unknown Unknown 1500 AHCI Controller
vmhba1  nvme        Up    Unknown Unknown 1500 NVMe Controller
vmhba2  nvme        Up    Unknown Unknown 1500 NVMe Controller

Host UUID: 5a3c8e2f-b1d4-4e9a-8c2b-7f9d1a4e6b3c
Disk UUID: 6b4d9f3g-c2e5-5f0b-9d3c-8g0e2b5f7c4d
Disk Group UUID: 7c5e0g4h-d3f6-6g1c-0e4d-9h1f3c6g8d5e
Disk Group Health: Healthy
Disk Group Status: Healthy

Device: nvme0n1
Model: Samsung PM1735 3.2TB
Serial: S6GXNF0R900001
Firmware: GXS7502Q
Health Status: OK

Device: nvme1n1
Model: Samsung PM1735 3.2TB
Serial: S6GXNF0R900002
Firmware: GXS7502Q
Health Status: OK

Name  Portset  IP Address      Netmask         Broadcast       MTU  MAC Address
vmk0  0        10.50.12.45     255.255.255.0   10.50.12.255    1500 00:0c:29:a4:5e:2f
vmk1  0        172.16.100.50   255.255.255.0   172.16.100.255  1500 00:0c:29:a4:5e:30

Destination     Netmask         Gateway         VMknic  MTU  Metric
0.0.0.0         0.0.0.0         10.50.12.1      vmk0    1500 0
172.16.100.0    255.255.255.0   0.0.0.0         vmk1    1500 0

Cluster Status: Healthy
Node UUID: 5a3c8e2f-b1d4-4e9a-8c2b-7f9d1a4e6b3c
Node Health: Healthy
Disk Group Count: 2
Disk Count: 4

PING 10.50.12.1 (10.50.12.1): 56 data bytes
64 bytes from 10.50.12.1: icmp_seq=0 time=0.456 ms
64 bytes from 10.50.12.1: icmp_seq=1 time=0.412 ms
64 bytes from 10.50.12.1: icmp_seq=2 time=0.389 ms
--- 10.50.12.1 statistics ---
3 packets transmitted, 3 packets received, 0% packet loss

Device: vmhba1
Model: Samsung PM1735 3.2TB
Serial: S6GXNF0R900001
Firmware: GXS7502Q
Health Status: OK
Temperature: 42C

Vmid  Name
```
---

## See also

- [Amazon EVS — Procedures](../procedures/)
- [Amazon EVS — Scripts](../scripts/)
- [Amazon EVS — Health Checks](../health-checks/)

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record
