---
tags:
  - aws
  - security
description: "vCenter SSO configuration, Active Directory integration for vSphere and NSX-T, MFA for AWS console access, SSH key rotation for EVS bare-metal hosts, and..."
---
# Amazon EVS — Authentication

<div class="kb-summary">
vCenter SSO configuration, Active Directory integration for vSphere and NSX-T, MFA for AWS console access, SSH key rotation for EVS bare-metal hosts, and service account management.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>
![Amazon EVS — Authentication](../../../../assets/cloud-aws-evs-security-authentication.svg)

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## vCenter SSO Domain

VCF bootstrap creates a `vsphere.local` SSO domain with a single administrator account (`administrator@vsphere.local`). This account has unrestricted access to all vCenter operations and cannot be deleted.

Do not use `administrator@vsphere.local` for daily operations. The account has no audit trail linkage to a person, its activity cannot be attributed, and it bypasses any AD-based password policy. Reserve it for break-glass scenarios only and store the password in AWS Secrets Manager with rotation disabled and access tightly restricted.

Normal operational flow:
1. Add AD/LDAP as an identity source to vCenter SSO.
2. Create AD security groups mapped to vCenter roles (e.g., `vsphere-admins`, `vsphere-operators`).
3. Assign vCenter permissions to the AD groups.
4. All daily logins use `username@corp.example.com` credentials — fully auditable via AD logs and vCenter events.

## AD/LDAP Integration

Both SDDC Manager and vCenter require separate AD identity source configuration. They share the same underlying AD but are configured independently.

```powershell
# Add AD as identity source in vCenter SSO
# vCenter UI → Administration → Single Sign On → Configuration → Identity Sources → Add

# Via API (recommended for automation):
$body = @{
  type = "ActiveDirectory"
  settings = @{
    userBaseDn = "OU=Users,DC=corp,DC=example,DC=com"
    groupBaseDn = "OU=Groups,DC=corp,DC=example,DC=com"
    searchTimeoutSeconds = 300
    serverEndpoints = @(@{ ldapUrl = "ldap://dc01.corp.example.com:389" })
    username = "svc-vsphere@corp.example.com"
    password = $env:AD_SVC_PASSWORD
  }
  domainAlias = "corp"
  name = "corp.example.com"
}
# Submit via vCenter REST API: POST /api/vcenter/identity/providers

# Verify AD groups appear in vCenter
# vCenter → Administration → Single Sign On → Users and Groups → select corp domain
```

Common errors when adding an AD identity source:

| Error | Likely Cause | Fix |
|---|---|---|
| SSL certificate error | vCenter cannot verify LDAP server cert | Use `ldap://` (port 389) or import DC cert into vCenter trusted store |
| Connection timeout | LDAP port blocked by Security Group | Allow TCP 389 (LDAP) or TCP 636 (LDAPS) from EVS management subnet to DC |
| Invalid credentials | Service account password wrong or expired | Reset svc-vsphere password; update in vCenter identity source config |
| Groups not resolving | Wrong `groupBaseDn` | Verify the OU path contains the security groups used for vCenter role assignment |

For LDAPS (port 636), the domain controller's SSL certificate must be trusted by vCenter. Export the root CA certificate and import it via vCenter → Administration → Certificate Management → Trusted Root Certificates.

## NSX-T LDAP Integration

```bash
# Add LDAP identity source to NSX-T
curl -sk -u "admin:$NSX_PASSWORD" \
  -X POST "$NSX_URL/api/v1/node/aaa/providers/ldap" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "corp-ad",
    "ldap_servers": [{"bind_dn": "CN=svc-nsx,OU=ServiceAccounts,DC=corp,DC=example,DC=com",
                       "bind_password": "PASSWORD",
                       "ldap_url": "ldap://dc01.corp.example.com:389"}],
    "domain_name": "corp.example.com",
    "base_dn": "OU=Users,DC=corp,DC=example,DC=com",
    "type": "ActiveDirectory",
    "enabled": true
  }' | python3 -m json.tool

# Test LDAP connectivity
curl -sk -u "admin:$NSX_PASSWORD" \
  -X POST "$NSX_URL/api/v1/node/aaa/providers/ldap?action=test" | python3 -m json.tool
```


```text title="Expected output"
{
  "resource_type": "LdapProvider",
  "id": "ldap-1",
  "display_name": "corp-ad",
  "ldap_servers": [
    {
      "bind_dn": "CN=svc-nsx,OU=ServiceAccounts,DC=corp,DC=example,DC=com",
      "ldap_url": "ldap://dc01.corp.example.com:389",
      "connection_timeout": 10,
      "search_timeout": 30
    }
  ],
  "domain_name": "corp.example.com",
  "base_dn": "OU=Users,DC=corp,DC=example,DC=com",
  "type": "ActiveDirectory",
  "enabled": true,
  "_self": {
    "href": "/api/v1/node/aaa/providers/ldap/ldap-1",
    "rel": "self"
  }
}
{
  "status": "success",
  "message": "LDAP connectivity test passed",
  "server": "dc01.corp.example.com:389",
  "response_time_ms": 145
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | Add `-k` flag to curl command to skip SSL verification (already present; if still failing, verify NSX_URL uses https://). |
    | `{"error_code": 401, "error_message": "Invalid credentials"}` | Ensure NSX_PASSWORD environment variable is set correctly and the admin user has API access permissions. |
    | `{"error_code": 400, "error_message": "Invalid bind_dn or bind_password"}` | Verify the service account credentials and DN path match your Active Directory schema exactly. |
## AWS IAM Identity Center Integration

For organizations using AWS IAM Identity Center (formerly AWS SSO), EVS console and API access is governed through IAM Identity Center permission sets. The vCenter and NSX-T UIs, however, maintain their own SSO — IAM Identity Center does not automatically provide access to these.

Architecture of authentication layers:

![Amazon EVS — Authentication — Diagram](../../../../assets/cloud-aws-evs-security-authentication-diagram.svg)

To connect IAM Identity Center to vCenter SSO using SAML federation:
1. In vCenter → Administration → SSO → Configuration → Identity Provider, configure an external SAML identity provider.
2. Point it at the IAM Identity Center SAML metadata URL for the application you create in IAM Identity Center.
3. Map SAML attributes (e.g., group membership) to vCenter SSO groups.
4. Assign vCenter roles to those SSO groups.

This gives users a single login from their corporate IdP that works for both AWS console access and vCenter access.

## Service Account Management

EVS requires several service accounts for internal component communication. These are created during VCF bringup and managed by SDDC Manager.

| Account | Used By | Managed By | Rotation |
|---|---|---|---|
| `administrator@vsphere.local` | vCenter bootstrap; break-glass | Manual | Do not rotate without planning — VCF uses this internally |
| `svc-vcenter` | SDDC Manager → vCenter API | SDDC Manager | SDDC Manager password rotation workflow |
| NSX admin local account | NSX-T management API | Manual or SDDC Manager | SDDC Manager password rotation |
| HCX admin | HCX Manager local auth | Manual | Separate rotation procedure |
| SDDC Manager admin | VCF API and lifecycle ops | Manual | Manual; store in Secrets Manager |

SDDC Manager can rotate all VCF component passwords (vCenter, NSX-T, ESXi) through a built-in workflow:

```bash
# Initiate VCF service account password rotation via SDDC Manager API
curl -sk -u "$SDDC_USER:$SDDC_PASS" \
  -X PATCH "https://sddc-manager.vcf.internal/v1/credentials" \
  -H "Content-Type: application/json" \
  -d '{
    "elements": [
      {
        "resourceType": "VCENTER",
        "credentials": [{"username": "svc-vcenter", "credentialType": "SSO"}]
      }
    ],
    "type": "ROTATE"
  }' | python3 -m json.tool

# Check rotation task status
curl -sk -u "$SDDC_USER:$SDDC_PASS" \
  "https://sddc-manager.vcf.internal/v1/tasks/<task-id>" | \
  python3 -c "import sys,json; d=json.load(sys.stdin); print(f\"Status: {d['status']} - {d.get('name','')}\")"
```


```text title="Expected output"
{
  "id": "task-a7f2c9e1-4b6d-11ee-9c2a-0050569e1234",
  "name": "Rotate credentials for VCENTER",
  "status": "RUNNING",
  "startTime": "2024-01-15T14:32:18.456Z",
  "estimatedRemainingTime": 180,
  "percentageComplete": 35
}
Status: RUNNING - Rotate credentials for VCENTER
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | Add `-k` flag to skip certificate verification (already present; if still failing, verify SDDC Manager hostname resolves correctly). |
    | `curl: (7) Failed to connect to sddc-manager.vcf.internal port 443: Name or service not known` | Ensure DNS resolution for sddc-manager.vcf.internal is configured or add the IP to `/etc/hosts`. |
    | `jq: error (at <stdin>:1): Cannot index string with string "status"` | Verify the API response is valid JSON and that `$SDDC_USER` and `$SDDC_PASS` credentials are correct (401 responses return HTML error pages). |
HCX credentials must be rotated separately because HCX Manager stores its own local admin password and the service mesh uses HCX-specific credentials for inter-site authentication:

```bash
# Rotate HCX Manager local admin password
# HCX Manager UI → Administration → User Management → Edit admin user password

# After changing HCX password, update the stored credential in AWS Secrets Manager
aws secretsmanager put-secret-value \
  --secret-id evs/hcx-admin-password \
  --secret-string '{"username":"admin","password":"NEW_PASSWORD"}'

# Verify HCX service mesh still healthy after rotation
curl -sk -u "admin:$NEW_HCX_PASSWORD" \
  "https://$HCX_MANAGER_IP/hybridity/api/interconnect/links" | \
  python3 -c "import sys,json; [print(f\"{l['label']}: {l['status']}\") for l in json.load(sys.stdin).get('items',[])]"
```


```text title="Expected output"
{
  "ARN": "arn:aws:secretsmanager:us-west-2:123456789012:secret:evs/hcx-admin-password-AbCdE",
  "Name": "evs/hcx-admin-password",
  "VersionId": "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
}
Mesh-Link-01: UP
Mesh-Link-02: UP
Mesh-Link-03: DEGRADED
Mesh-Link-04: UP
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | Add `-k` flag to curl command to skip SSL verification (already present in example, but verify HCX_MANAGER_IP is correct if error persists). |
    | `jq: error (at <stdin>:1): Cannot index string with string "items"` | Ensure the HCX API endpoint returns valid JSON and the admin credentials are correct; test with `curl -sk -u "admin:$NEW_HCX_PASSWORD" "https://$HCX_MANAGER_IP/hybridity/api/interconnect/links" | head -c 200` first. |
    | `An error occurred (InvalidParameterException) when calling the PutSecretValue operation` | Verify the secret JSON is valid by testing with `echo '{"username":"admin","password":"NEW_PASSWORD"}' | jq .` before passing to AWS Secrets Manager. |
## AWS Console MFA Enforcement

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyAllExceptListedIfNoMFA",
      "Effect": "Deny",
      "NotAction": [
        "iam:CreateVirtualMFADevice",
        "iam:EnableMFADevice",
        "iam:GetUser",
        "iam:ListMFADevices",
        "iam:ListVirtualMFADevices",
        "iam:ResyncMFADevice",
        "sts:GetSessionToken"
      ],
      "Resource": "*",
      "Condition": {
        "BoolIfExists": {
          "aws:MultiFactorAuthPresent": "false"
        }
      }
    }
  ]
}
```

```bash
# Enforce MFA for EVS operations — attach this policy to the EVS operator role/group
aws iam put-user-policy \
  --user-name evs-operator \
  --policy-name RequireMFA \
  --policy-document file://require-mfa.json

# Verify MFA is configured for user
aws iam list-mfa-devices --user-name evs-operator
```


```text title="Expected output"
(no output — command completes silently)

MFADevices:
- DeviceName: arn:aws:iam::123456789012:mfa/evs-operator
  SerialNumber: GATP4EXAMPLE1A2B
  EnableDate: 2024-01-15T10:32:47+00:00
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (NoSuchEntity) when calling the PutUserPolicy operation: The user with name evs-operator cannot be found.` | Verify the EVS operator user exists with `aws iam get-user --user-name evs-operator` before attaching the policy. |
    | `An error occurred (MalformedPolicyDocument) when calling the PutUserPolicy operation: Invalid principal in policy: "Principal": {"AWS": "arn:aws:iam::ACCOUNT:user/evs-operator"}` | Ensure the require-mfa.json file contains valid IAM policy syntax without a Principal element (use only for trust policies, not inline user policies). |
vCenter SSO cannot enforce MFA natively. The correct approach is to use AD as the identity source and enforce MFA at the AD layer (e.g., Microsoft Entra ID Conditional Access, or Okta MFA for AD-integrated login). When users authenticate to vCenter using their `username@corp.example.com` credentials, MFA is enforced by the IdP before the LDAP bind succeeds. This makes MFA coverage consistent across both AWS console and vSphere access without requiring vCenter-specific MFA configuration.

## SSH Key Management (ESXi Hosts)

```bash
# EVS hosts use the EC2 key pair for SSH access (DCUI is reachable only via the EC2 serial console).
# Rotate the key pair periodically:

# 1. Generate new key pair
aws ec2 create-key-pair --key-name evs-cluster-key-new --output text > evs-cluster-key-new.pem
chmod 400 evs-cluster-key-new.pem

# 2. Deploy new public key to each ESXi host
# Note: requires current SSH access or DCUI session
for HOST in $(aws evs list-environment-hosts --environment-id $ENV_ID \
  --query 'environmentHosts[*].hostName' --output text); do
  echo "Updating key on host: $HOST"
  # Add new public key to /etc/ssh/keys-root/authorized_keys via current SSH session
done

# 3. Update EVS host records to reference new key
# (Next host additions will use the new key name)

# 4. Delete old key pair after verification
aws ec2 delete-key-pair --key-name evs-cluster-key
```


```text title="Expected output"
-----BEGIN RSA PRIVATE KEY-----
MIIEpAIBAAKCAQEA2x8vK9pL4mN3qR7sT2uV5wX8yZ0aB1cD4eF6gH7iJ9kL0mN
1oP2qR3sT4uV5wX6yZ7aB8cD9eF0gH1iJ2kL3mN4oP5qR6sT7uV8wX9yZ0aB2cD
...
-----END RSA PRIVATE KEY-----
{
    "KeyName": "evs-cluster-key-new",
    "KeyFingerprint": "a1:b2:c3:d4:e5:f6:g7:h8:i9:j0:k1:l2:m3:n4:o5:p6"
}
Updating key on host: esx01
Updating key on host: esx02
Updating key on host: esx03
Updating key on host: esx04
(one line per hostName; all hosts of an EVS environment are in one Availability Zone)
{
    "Return": true
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `An error occurred (InvalidKeyPair.Duplicate) when calling the CreateKeyPair operation: The key pair 'evs-cluster-key-new' already exists.` | **Don't delete, remove or force anything to clear this error.** It may be in use, or hold the only copy of some data. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you update or delete it, get the owner's approval and make sure you can recover it. |
    | `An error occurred (InvalidParameterValue) when calling the ListEnvironmentHosts operation: Invalid environment ID: $ENV_ID` | Set the ENV_ID variable with `export ENV_ID=<your-environment-id>` before running the loop. |
    | `An error occurred (InvalidKeyPair.NotFound) when calling the DeleteKeyPair operation: The key pair 'evs-cluster-key' does not exist.` | Verify the old key name exists with `aws ec2 describe-key-pairs` before attempting deletion. |
## See also

- [Amazon EVS — Access Control](../access-control/)
- [Amazon EVS — Hardening](../hardening/)
