---
tags:
  - aws
  - architecture
description: "Connect AWS with other systems: Active Directory, single sign-on, your data center, SIEM, GitHub Actions, Terraform state and ticket systems."
---
# AWS: Integrations

<div class="kb-summary">
How AWS works together with the systems you already have. In all cases, use a role for a short time instead of a stored access key.

*Applies to: AWS · Terraform 1.10 and later · GitHub Actions*
</div>

```d2
direction: right

ad: "Active Directory,\nEntra ID"
dc: "Data center"
gh: "GitHub Actions,\nTerraform"
a: "AWS"
si: "SIEM"
tk: "Tickets, chat"

ad -> a: "sign-in"
dc <-> a: "VPN, Direct Connect"
gh -> a: "OIDC, short-lived role"
a -> si: "CloudTrail, findings"
a -> tk: "EventBridge"
```

## Sign in with your directory

Connect **IAM Identity Center** to your identity provider with SAML and SCIM. SCIM copies users and groups, so a person who leaves loses access by itself. See [IAM](../../identity/iam/index.md).

## Active Directory for servers

| Service | What it is | Use |
|---|---|---|
| AD Connector | Passes requests on to your own domain controllers. Stores nothing | WorkSpaces, joining servers to your domain |
| AWS Managed Microsoft AD | Real domain controllers, operated by AWS | A domain in AWS, with a trust to yours |
| Your own controllers on EC2 | Like in your data center | Full control |

**AD Connector** needs two subnets in different zones, a VPN or Direct Connect, and a service account with few rights. Create it in the console. On the command line, the password would be in the history of your shell. If the connection to your data center fails, sign-ins with AD Connector fail too.

## Your data center

| | Site-to-Site VPN | Direct Connect |
|---|---|---|
| Ready in | Hours | Weeks |
| Path | Internet, encrypted | Own line, **not** encrypted by itself |
| Speed | 1.25 Gbit/s per standard tunnel | 1 to 400 Gbit/s, less through partners |

Always set up both tunnels of a VPN, because AWS does maintenance on them one after the other. Use a VPN as the reserve for Direct Connect. For several VPCs, use a Transit Gateway.

## Send logs to a SIEM

1. All accounts write [CloudTrail](../../monitoring/cloudtrail/index.md) logs into one bucket.
2. The bucket sends a message to an SQS queue for each new file.
3. The SIEM reads the queue with a role and loads the files.

Most products, such as Splunk and Elastic, support this. It's cheaper than streaming, and nothing is lost if the SIEM is off for some hours. Is the newest log old? Then check `get-trail-status`.

## GitHub Actions

No keys are stored in GitHub. The trust policy has to name the repository **and** the branch or environment. With `repo:my-org/my-repo:*`, every branch and pull request of the repository could use the role. The complete example is in [IAM roles](../../identity/iam-roles/index.md#role-for-github-actions).

## Terraform state

```hcl
terraform {
  backend "s3" {
    bucket       = "example-terraform-state"
    key          = "prod/network/terraform.tfstate"
    region       = "eu-west-1"
    encrypt      = true
    use_lockfile = true
  }
}
```

- `use_lockfile` stops two people from working at the same time. The old way with `dynamodb_table` is deprecated.
- Turn on versioning for the bucket. It's the only way back if the state is damaged.
- The state contains passwords in plain text. Only the automation should be able to read it.

## Tickets and chat

Send alarms and findings with [EventBridge](../../monitoring/eventbridge/index.md) to an SNS topic, or to Slack and Teams with *Amazon Q Developer in chat applications* (before: AWS Chatbot). Send only what somebody has to work on.

## Sources

- [AD Connector](https://docs.aws.amazon.com/directoryservice/latest/admin-guide/directory_ad_connector.html)
- [Terraform S3 backend](https://developer.hashicorp.com/terraform/language/backend/s3)
- [GitHub and AWS](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)

## See also

- [Ports](../ports.md)
- [Cross-account access](../../identity/cross-account-access/index.md)
