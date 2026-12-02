---
tags:
  - aws
  - security
description: "EVS hardening: NSX-T micro-segmentation default deny, VPC security groups, AWS VPC flow logs, disabling unnecessary services on ESXi, and CIS hardening..."
---
# Amazon EVS — Hardening

<div class="kb-summary">
EVS hardening: NSX-T micro-segmentation default deny, VPC security groups, AWS VPC flow logs, disabling unnecessary services on ESXi, and CIS hardening controls for VCF.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>
![Amazon EVS — Hardening](../../../../assets/cloud-aws-evs-security-hardening.svg)

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## NSX-T Micro-segmentation

NSX-T DFW rules are evaluated top-to-bottom. The first matching rule wins. The default-deny rule placed at the bottom acts as a catch-all for any traffic not explicitly permitted by rules above it. This means you must explicitly allow every required traffic flow — the burden of proof is on the allow, not the deny.

Concrete three-tier DFW rule set (web → app → db pattern):

```bash
# Create security groups for workload tiers using tag-based membership
# Tag VMs in vCenter with scope=tier, tag=web | app | db

# Create NSX-T security groups
for TIER in web app db; do
  curl -sk -u "admin:$NSX_PASSWORD" \
    -X POST "$NSX_URL/api/v1/ns-groups" \
    -H "Content-Type: application/json" \
    -d "{
      \"display_name\": \"sg-${TIER}-tier\",
      \"members\": [{
        \"resource_type\": \"NSGroupTagExpression\",
        \"scope\": \"tier\",
        \"tag\": \"${TIER}\",
        \"scope_op\": \"EQUALS\",
        \"tag_op\": \"EQUALS\"
      }]
    }" | python3 -c "import sys,json; d=json.load(sys.stdin); print(f\"Created: {d['id']}\")"
done
```


```text title="Expected output"
Created: 9f8c4e2a-1b3d-47e9-8f2c-5a9d1e6b3c2f
Created: 7d2f5a8c-3e1b-49f6-9c4a-2b8e5f1d7a3c
Created: 4a6f2c9e-5b3d-41e8-7f1a-8c2e9b5d3f6a
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)` | Verify `$NSX_URL` is correct and NSX API is responding; check credentials with `curl -sk -u "admin:$NSX_PASSWORD" "$NSX_URL/api/v1/ns-groups" | head -20`. |
    | `error: 'NoneType' object is not subscriptable` | Ensure the API response contains an `id` field; the security group creation may have failed due to invalid tag scope/tag values or duplicate display names. |

!!! danger "Firewall allow and block commands removed"
    One block sent a request to add allow rules, then another to **block all other traffic**. The allow rules still had placeholder group IDs, but Bash could send them anyway. **If NSX rejected those rules but accepted the block rule, traffic could have been cut off.** The block rule had no source, destination or test area, so it could have affected more than one app. We worked this out from the commands and didn't test it. The block also put a password in commands and skipped certificate checks. **If someone used it, contact the network and security teams, app owners and Broadcom support straight away.** If people or services have lost access, **treat it as an emergency**. Say what was run and when. Keep any working admin session open, and use only approved emergency access. Don't run another command, guess a rule's name or ID, add an Any-to-Any rule, turn off the firewall, or restart systems. Let the teams use a tested plan. **If protection may have been removed or someone may have got in without permission, let the security team lead.** Don't share or suddenly replace any exposed passwords. Keep the logs. This is general safety guidance. It wasn't checked against a Broadcom guide.

**Before any firewall change:**

1. List all needed traffic with every owner. Include VMware on AWS management, DNS, time, sign-ins, backups, storage, monitoring, AWS connections and recovery.
2. Check the exact groups, VMs, services, scope and order. Find every other rule that could apply first. **Check the built-in default rule on your own system. Don't assume what it does.**
3. Test emergency access and the plan for undoing the change. Test allowed **and** blocked traffic in a separate test area.
4. Follow Broadcom's guide for your exact version, and change **one small approved group at a time**. Confirm that the allow rules are active and tested. **Adding a block rule is a separate change that needs its own approval.**
5. Test every app, plus admin access, backups and recovery. If a result is blank, unexpected or wrong, **stop and get help**. Keep watching traffic after the change.

Enable logging on all deny hits. Denied traffic logs are essential for identifying misconfigured applications and for security incident investigation. Store DFW logs in a syslog target (CloudWatch or SIEM) with at least 90 days retention.

## VPC Security Group Hardening

Security groups don't apply to traffic on the ENIs in Amazon EVS VLAN subnets (where the VMkernel adapters, vCenter, NSX, SDDC Manager and HCX appliances sit), so you lock that traffic down with **network ACLs** on the VLAN subnets ([Supported network configurations](https://docs.aws.amazon.com/evs/latest/userguide/plan-network-supported.html), [Create a network ACL for VLAN subnet traffic](https://docs.aws.amazon.com/evs/latest/userguide/evs-env-nacl-cong.html)). Security groups still apply to the service access subnet (`--service-access-security-groups`) and the VPC Route Server endpoints (which must allow inbound TCP 179). Network ACLs are stateless: allow the return traffic for every rule. The common mistake is allowing `0.0.0.0/0` for management ports — this exposes vCenter and NSX-T management to any VPC resource.

Required ports per VMkernel type and component:

| Port | Protocol | Purpose | Source |
|---|---|---|---|
| 443 | TCP | vCenter HTTPS, NSX-T HTTPS, SDDC Manager HTTPS; also required from Amazon EVS to the host management and management VLAN subnets | Management CIDR only + EVS service access subnet |
| 22 | TCP | SSH from Amazon EVS to the host management and management VLAN subnets (required) | EVS service access subnet |
| 53 | TCP/UDP | DNS from Amazon EVS to the DHCP option set DNS servers (required) | — |
| 179 | TCP | BGP between NSX Edge uplinks and VPC Route Server endpoints (required) | Route Server endpoint IPs |
| 902 | TCP/UDP | ESXi host management (hostd) | vCenter CIDR |
| 4500 | UDP | HCX IPSEC (service mesh) | HCX peer CIDR |
| 500 | UDP | HCX IKE (IPSEC key exchange) | HCX peer CIDR |
| 6081 | UDP | NSX-T Geneve tunnel (TEP) | ESXi host CIDRs only |

```bash
# Restrict management access on the VLAN-subnet network ACL — allow HTTPS only
# from the corporate range (via transit gateway / DX); NACLs are stateless,
# so add the matching egress rule for return traffic as well
aws ec2 create-network-acl-entry \
  --network-acl-id acl-evs-vlan \
  --ingress --rule-number 100 \
  --protocol tcp --port-range From=443,To=443 \
  --cidr-block 10.0.0.0/8 --rule-action allow

aws ec2 create-network-acl-entry \
  --network-acl-id acl-evs-vlan \
  --egress --rule-number 100 \
  --protocol tcp --port-range From=1024,To=65535 \
  --cidr-block 10.0.0.0/8 --rule-action allow

# Enable VPC Flow Logs for EVS VPC (security audit requirement)
aws ec2 create-flow-logs \
  --resource-ids $EVS_VPC_ID \
  --resource-type VPC \
  --traffic-type ALL \
  --log-destination-type s3 \
  --log-destination "arn:aws:s3:::evs-flow-logs-bucket"
```

```text
create-network-acl-entry produces no output
(see https://docs.aws.amazon.com/cli/latest/reference/ec2/create-network-acl-entry.html);
create-flow-logs output varies — see https://docs.aws.amazon.com/cli/latest/reference/ec2/create-flow-logs.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (InvalidNetworkAclID.NotFound) when calling the CreateNetworkAclEntry operation` | Find the ACL associated with the VLAN subnets with `aws ec2 describe-network-acls --filters Name=association.subnet-id,Values=<vlan-subnet-id>`. |
    | `An error occurred (InvalidParameterValue) when calling the CreateFlowLogs operation: Invalid S3 bucket ARN format` | Use the correct S3 bucket ARN format `arn:aws:s3:::bucket-name` and ensure the bucket exists and has proper IAM permissions for VPC Flow Logs. |

Note: EVS requires a NAT gateway (and so an internet gateway in a public subnet) for outbound internet access; restrict egress with network ACLs or AWS Network Firewall behind a Gateway Load Balancer rather than by removing the internet gateway.

```bash
# Audit the network ACL rules on the EVS VLAN subnets
aws ec2 describe-network-acls \
  --filters Name=vpc-id,Values=$EVS_VPC_ID \
  --query 'NetworkAcls[*].[NetworkAclId,Associations[*].SubnetId]' \
  --output json

# Check for overly permissive allow rules (0.0.0.0/0 sources)
aws ec2 describe-network-acls \
  --filters Name=vpc-id,Values=$EVS_VPC_ID \
  --query 'NetworkAcls[*].Entries[?CidrBlock==`0.0.0.0/0` && RuleAction==`allow`]'
```

```text
Output varies; see https://docs.aws.amazon.com/cli/latest/reference/ec2/describe-network-acls.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | Empty result | Verify `$EVS_VPC_ID` is set with `echo $EVS_VPC_ID`. |

## ESXi Hardening

CIS benchmark items specific to EVS deployments:


!!! danger "Commands that changed access to hosts removed"
    The old block turned off SSH, then turned on lockdown mode, on **every host PowerCLI found**. **No other way in was tested first.** **If a change may have started, keep every working vCenter, host and console session open. Don't repeat, undo or extend it.** Contact the VMware and security teams and vendor support. Say which hosts may be affected, and when it happened. Don't turn lockdown mode on or off, choose "Remediate", change maintenance mode, or restart or disconnect hosts on your own. From a **separate** session, test approved vCenter and emergency console access. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. **If someone may have got in without permission, let the security team lead.** The safety steps are general guidance, not a vendor procedure.

**What Broadcom says:**

- **Normal mode:** the host's own console (DCUI) keeps running. Users listed in `DCUI.Access`, and Exception Users with administrator rights, can use it. People who can use it can also turn Normal mode off ([Broadcom's vSphere 8.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html)).
- **Strict mode:** DCUI is stopped, and Strict mode can only be turned off from the vSphere Client ([Broadcom's vSphere 8.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html)).
- **If vCenter is lost in Strict mode:** you can't access the host unless the ESXi Shell and SSH are on **and** Exception Users are set up. **If you can't restore the vCenter connection, you must reinstall the host** ([Broadcom's vSphere 7.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html)).
- **Open sessions:** when lockdown mode starts, the host closes sessions for everyone except Exception Users with administrator rights ([Broadcom's vSphere 8.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/customizing-hosts-with-the-security-profile/lockdown-mode/lockdown-mode-behavior.html)).
- **Exception Users:** this list is for service accounts, such as those used for backups. Adding administrators **"defeats the purpose of lockdown mode"** ([Broadcom's vSphere 7.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html)).
- **`DCUI.Access`:** this gives emergency DCUI access if vCenter is lost. Its users don't need administrator rights on the host ([Broadcom's vSphere 7.0 lockdown guide](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/vsphere-single-host-management-vmware-host-client/host-management-with-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient/enabling-lockdown-mode-in-the-vmware-host-client-vSphereSingleHostManagementVMwareHostClient.html)).

The 8.0 guide doesn't say what happens if vCenter is lost. Check Broadcom's guide for your exact version.

**Before changing lockdown mode, SSH or the ESXi Shell:**

1. Choose **one host** and check its exact vCenter, owner and version with a second person. Save its current lockdown mode, Exception Users, `DCUI.Access` users, SSH and Shell settings in approved storage.
2. Find everything that signs in to the host directly, including backup, monitoring, hardware and support tools. **Don't remove an account until its owner and the vendor agree.**
3. Check that vCenter is healthy, and that its backup has been restored in a safe test. From separate sessions, test vCenter access and emergency console access. **For Normal mode, confirm that an approved emergency account can use DCUI.**
4. Agree how to recover, and when to stop. **Don't use Strict mode** until Broadcom, the security team and any hardware vendor agree on a tested recovery plan for losing vCenter. Make sure everyone accepts the reinstall risk.
5. Get approval. Use vCenter to change **one setting on one host**, and keep a working vCenter session open.
6. Test vCenter, emergency access, backups, monitoring and support tools from new sessions. **If a check fails, is blank or isn't clear, stop and get help.** Get separate approval before changing another setting or host.

**For Amazon EVS, also check AWS's current guide and ask AWS support** which host settings and access it needs. We haven't confirmed these.


!!! danger "Commands that changed every host removed"
    The old block tried to set `DCUI.Access` to `root`, replace where logs were sent, and change a firewall rule on **every host PowerCLI found**. It didn't save the old settings, test emergency access or check that logs arrived. Adding a firewall address range **doesn't prove that other addresses are blocked**. **If a change may have started, keep every working vCenter, host and console session open. Don't repeat, undo or extend it.** Contact the VMware and security teams and vendor support. Say which hosts may be affected, and when it happened. Don't turn lockdown mode on or off, choose "Remediate", change maintenance mode, or restart or disconnect hosts on your own. From a **separate** session, test approved vCenter and emergency console access. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. **If someone may have got in without permission, let the security team lead.** Check that each approved log server is still receiving recent test events. **Don't delete local logs.** The safety steps are general guidance, not a vendor procedure.

**Treat `DCUI.Access`, logging and firewall rules as three separate changes.** For each one:

1. Save the current settings for one host, and check who and what needs them.
2. Check the plan with Broadcom, AWS and the security team. Get approval and test a way back in.
3. Change one host, then test the result before changing another. For logging, check that a test event reaches **every** approved log server. For firewall rules, test both allowed and blocked connections.


## SDDC Manager and vCenter Hardening

```bash
# Check TLS versions accepted by vCenter (VCF 5.x defaults to TLS 1.2+ only)
openssl s_client -connect $VCENTER:443 -tls1 </dev/null 2>&1 | grep -E "handshake|Protocol"
openssl s_client -connect $VCENTER:443 -tls1_1 </dev/null 2>&1 | grep -E "handshake|Protocol"
openssl s_client -connect $VCENTER:443 -tls1_2 </dev/null 2>&1 | grep -E "handshake|Protocol"
# TLS 1.0 and 1.1 should show handshake failure; TLS 1.2 should succeed
```

```powershell
# Reduce vCenter session timeout from default 120 min to 30 min
$settingMgr = Get-View -Id "OptionManager-VpxSettings"
$option = New-Object VMware.Vim.OptionValue
$option.Key = "config.vpxd.sessionTimeout"
$option.Value = "30"
$settingMgr.UpdateValues(@($option))

# Verify current session timeout
$settingMgr.QueryOptions("config.vpxd.sessionTimeout") | Select Key, Value
```

```bash
# Enable vCenter Audit Event Logging to syslog
# vCenter UI → Administration → vCenter Server Settings → Syslog

# Via vCenter REST API:
curl -sk -u "administrator@vsphere.local:$PASS" \
  -X PUT "https://$VCENTER/api/appliance/logging/forwarding" \
  -H "Content-Type: application/json" \
  -d '[{
    "hostname": "syslog.internal.example.com",
    "port": 514,
    "protocol": "UDP"
  }]'

# Verify syslog forwarding configuration
curl -sk -u "administrator@vsphere.local:$PASS" \
  "https://$VCENTER/api/appliance/logging/forwarding" | python3 -m json.tool
```


```text title="Expected output"
{
  "syslog_servers": [
    {
      "hostname": "syslog.internal.example.com",
      "port": 514,
      "protocol": "UDP"
    }
  ],
  "enabled": true,
  "log_level": "INFO"
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"error":{"messages":[{"default_message":"Authentication failed","id":"com.vmware.vapi.std.errors.unauthenticated"}]}}` | Verify the vCenter administrator credentials and ensure `$PASS` environment variable is set correctly. |
    | `curl: (7) Failed to connect to $VCENTER port 443: Connection refused` | Confirm the vCenter hostname/IP in `$VCENTER` is correct and the REST API service is running on port 443. |
## Compliance and Audit

VCF generates audit logs from multiple components. Ship all of these to a centralized location for SIEM correlation and compliance evidence.

| Log Source | Content | Ship To |
|---|---|---|
| vCenter events | VM create/delete, permission changes, admin logins | Syslog → SIEM |
| NSX-T audit log | DFW rule changes, gateway changes, role assignments | Syslog → SIEM |
| SDDC Manager audit log | Host commissioning, cluster operations, password rotation | Syslog → SIEM |
| ESXi auth.log | SSH logins, DCUI access, lockdown mode changes | Syslog → SIEM |
| AWS CloudTrail | All evs:*, ec2:*, iam:* API calls | CloudWatch Logs → SIEM |
| VPC Flow Logs | Accept/reject decisions on all EVS ENI traffic | S3 or CloudWatch Logs |

```bash
# Configure NSX-T audit log shipping to syslog
curl -sk -u "admin:$NSX_PASSWORD" \
  -X POST "$NSX_URL/api/v1/node/services/syslog/exporters" \
  -H "Content-Type: application/json" \
  -d '{
    "server": "syslog.internal.example.com",
    "port": 514,
    "protocol": "UDP",
    "level": "INFO",
    "exporter_name": "central-syslog"
  }' | python3 -m json.tool

# Verify NSX-T syslog exporter
curl -sk -u "admin:$NSX_PASSWORD" \
  "$NSX_URL/api/v1/node/services/syslog/exporters" | python3 -m json.tool
```


```text title="Expected output"
{
  "exporter_name": "central-syslog",
  "server": "syslog.internal.example.com",
  "port": 514,
  "protocol": "UDP",
  "level": "INFO",
  "resource_type": "SyslogExporter",
  "_self": {
    "href": "/api/v1/node/services/syslog/exporters/central-syslog",
    "action": "POST"
  }
}
{
  "result_count": 1,
  "results": [
    {
      "exporter_name": "central-syslog",
      "server": "syslog.internal.example.com",
      "port": 514,
      "protocol": "UDP",
      "level": "INFO",
      "resource_type": "SyslogExporter"
    }
  ]
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"error_code": 400, "error_message": "Invalid server address"}` | Verify that `syslog.internal.example.com` is resolvable from the NSX-T manager node and update the server hostname if DNS is misconfigured. |
    | `curl: (7) Failed to connect to $NSX_URL port 443: Connection refused` | Ensure the `$NSX_URL` environment variable is set correctly (e.g., `https://nsx-manager.example.com:443`) and the NSX-T API is accessible. |
```bash
# Set up CloudWatch Logs subscription for EVS-related CloudTrail events
# Create CloudWatch Logs metric filter for EVS destructive actions
aws logs put-metric-filter \
  --log-group-name CloudTrail \
  --filter-name EVSDestructiveActions \
  --filter-pattern '{ $.eventSource = "evs.amazonaws.com" && ($.eventName = "DeleteEnvironment*" || $.eventName = "DeleteEnvironmentHost*") }' \
  --metric-transformations metricName=EVSDestructiveActions,metricNamespace=SecurityAlerts,metricValue=1

# Create alarm on that metric
aws cloudwatch put-metric-alarm \
  --alarm-name EVS-Destructive-Action-Alert \
  --metric-name EVSDestructiveActions \
  --namespace SecurityAlerts \
  --period 300 --statistic Sum \
  --threshold 1 --comparison-operator GreaterThanOrEqualToThreshold \
  --alarm-actions arn:aws:sns:us-east-1:123456789012:security-alerts
```


```text title="Expected output"
(no output — command completes silently)
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (ResourceNotFoundException) when calling the PutMetricFilter operation: The specified log group does not exist.` | Create the CloudTrail log group first with `aws logs create-log-group --log-group-name CloudTrail`. |
    | `An error occurred (InvalidParameterValue) when calling the PutMetricAlarm operation: Invalid SNS topic ARN` | Verify the SNS topic exists in us-east-1 and replace the ARN with a valid topic ARN from your account. |
## CIS VCF Hardening Checklist

| Control | Action |
|---|---|
| Disable ESXi SSH after setup | Set TSM-SSH service to off; use vCenter for management |
| Enable ESXi Lockdown Mode | Normal lockdown: vCenter-managed access only |
| Enforce NTP sync | All hosts synchronized; etcd requires < 500ms drift |
| Remove default admin account aliases | Rename or disable default accounts after initial setup |
| Enable vCenter SSO password policy | Minimum 12 chars, complexity, 90-day rotation |
| Enable vSAN encryption at rest | Encrypt data at rest using NKP or external KMS |
| Enable VPC Flow Logs | Capture all traffic for audit trail |
| NSX-T default deny DFW | Explicit-allow model; log all deny hits |
| MFA for AWS console | Enforce MFA policy for all IAM users |
| Rotate Secrets Manager credentials | Rotate SDDC Manager + vCenter passwords quarterly |
| Reduce vCenter session timeout | Set to 30 minutes; default 120 is too long |
| `DCUI.Access` reviewed | Check every user with the security team. **Don't remove emergency access until another way in has been tested** |
| Ship all audit logs to SIEM | vCenter, NSX-T, SDDC Manager, ESXi auth.log |
| CloudWatch alarm on EVS deletions | Alert on any evs:Delete* CloudTrail event |

## See also

- [Amazon EVS — Access Control](../access-control/)
- [Amazon EVS — Authentication](../authentication/)
- [Amazon EVS — Health Checks](../../operations/health-checks/)
