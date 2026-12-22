---
tags:
  - aws
  - security
---
# AWS Authentication — SSO, MFA & Credentials

```bash
# List permission sets
aws sso-admin list-permission-sets \
  --instance-arn arn:aws:sso:::instance/ssoins-<id> \
  --query 'PermissionSets' --output text

# Provision credentials via SSO login (CLI)
aws sso login --profile prod
# Or configure SSO profile in ~/.aws/config:
```

```bash
# Attach policy that denies all actions unless MFA is present
# Apply this to IAM groups used for human console access:
aws iam put-group-policy \
  --group-name Operators \
  --policy-name RequireMFA \
  --policy-document '{
    "Version": "2012-10-17",
    "Statement": [
      {
        "Sid": "DenyAllExceptMFAManagement",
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
          "BoolIfExists": {"aws:MultiFactorAuthPresent": "false"}
        }
      }
    ]
  }'

# Check which users have MFA enabled
aws iam generate-credential-report && sleep 10
aws iam get-credential-report --output text | base64 -d | \
  awk -F',' 'NR==1 || $8!="true"' | column -t -s','
# Shows users without MFA enabled
```

```bash
# Create OIDC provider for GitHub
aws iam create-open-id-connect-provider \
  --url https://token.actions.githubusercontent.com \
  --client-id-list sts.amazonaws.com \
  --thumbprint-list 6938fd4d98bab03faadb97b34396831e3780aea1

# Create trust policy for the role
cat > github-trust.json <<'EOF'
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::<account>:oidc-provider/token.actions.githubusercontent.com"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com"
        },
        "StringLike": {
          "token.actions.githubusercontent.com:sub": "repo:myorg/myrepo:*"
        }
      }
    }
  ]
}
EOF

aws iam create-role --role-name GitHubActionsDeployRole \
  --assume-role-policy-document file://github-trust.json
```
```yaml
# GitHub Actions workflow — assume role
- name: Configure AWS credentials
  uses: aws-actions/configure-aws-credentials@v4
  with:
    role-to-assume: arn:aws:iam::<account>:role/GitHubActionsDeployRole
    aws-region: eu-west-1
```
```bash
# Enable OIDC provider for EKS cluster
eksctl utils associate-iam-oidc-provider \
  --cluster my-cluster --approve

# Get OIDC issuer URL
OIDC_URL=$(aws eks describe-cluster --name my-cluster \
  --query 'cluster.identity.oidc.issuer' --output text)

# Create trust policy for a K8s service account
OIDC_ID=$(echo $OIDC_URL | cut -d'/' -f5)
cat > irsa-trust.json <<EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {
        "Federated": "arn:aws:iam::<account>:oidc-provider/oidc.eks.eu-west-1.amazonaws.com/id/$OIDC_ID"
      },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "oidc.eks.eu-west-1.amazonaws.com/id/$OIDC_ID:sub": "system:serviceaccount:my-namespace:my-service-account"
        }
      }
    }
  ]
}
EOF

aws iam create-role --role-name eks-my-app-role \
  --assume-role-policy-document file://irsa-trust.json
```
```yaml
# Annotate Kubernetes service account to link the role
apiVersion: v1
kind: ServiceAccount
metadata:
  name: my-service-account
  namespace: my-namespace
  annotations:
    eks.amazonaws.com/role-arn: arn:aws:iam::<account>:role/eks-my-app-role
```
```bash
# Enforce IMDSv2 on existing instance
aws ec2 modify-instance-metadata-options \
  --instance-id i-0abc123 \
  --http-tokens required \
  --http-endpoint enabled

# Enforce IMDSv2 at launch (default for all new instances in account)
aws ec2 modify-instance-metadata-defaults \
  --http-tokens required \
  --region eu-west-1

# Verify
aws ec2 describe-instances \
  --instance-ids i-0abc123 \
  --query 'Reservations[0].Instances[0].MetadataOptions.HttpTokens'
```

!!! danger "Commands that created or deleted access keys removed"
    The old block created a key and **showed its secret**. It **deleted the old key first**, then tried to turn off the deleted key. If anyone used it, check that the app works, what uses each key, and whether a secret was shown or saved. **If a key may have been exposed, contact the security team straight away and let them lead.** Don't copy or share the secret.

    **AWS's steps for replacing a key without interrupting apps:**

    1. Create a second key while the first one still works. **The secret is only available when you create the key**, so store it securely. Don't print it or save it in command history or logs.
    2. Update **every** app and tool.
    3. Check when the old key was last used. AWS suggests waiting several days as one approach.
    4. **Turn the old key off. Don't delete it yet, even if it looks unused.**
    5. Make sure everything works with **only** the new key. If something breaks, AWS says you can turn the old key back on, then update that app. **If the old key may have been exposed, ask the security team first.**
    6. Wait until you're sure everything has been updated, then delete the old key.

    **Source:** AWS IAM User Guide, *Update access keys*. The advice on exposed keys, secure storage and checking for damage is general safety guidance.

```bash
# Show a user's access keys (this doesn't show the secrets)
aws iam list-access-keys --user-name <user>

# Show when a key was last used
aws iam get-access-key-last-used --access-key-id <access-key-id>
```

```text title="Expected output"
Output varies by system. If it is blank, incomplete or shows an error, the check failed.
```


!!! danger "Commands that created an emergency administrator removed"
    The old block gave a new user full administrator access **before MFA was set up**. If anyone used it, ask the security team to check the user, its access, MFA and sign-in logs. Use AWS's guide, *Create an IAM user for emergency access*. It gives access through a **group**. Get approval, protect the password, and set up MFA before you rely on the account. Set up and test alerts, and test sign-in regularly. **Don't change your only working administrator account.** AWS's guide covers the group, but that page doesn't mention MFA. The MFA, approval, alert and testing advice is general safety guidance.


```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "User / Service" as USR
participant "AWS" as SVC
participant "Identity Provider\n(LDAP / OIDC / AD)" as IDP
participant "Token / Session Store" as TOKEN

USR -> SVC: Authentication request
SVC -> IDP: Validate credentials
IDP --> SVC: Identity confirmed
SVC -> TOKEN: Issue session token
TOKEN --> SVC: Token granted
SVC --> USR: Access allowed

@enduml
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

---

## See also

- [Aws — Access Control](../access-control/)
- [Aws — Hardening](../hardening/)
- [Aws — Encryption](../encryption/)
