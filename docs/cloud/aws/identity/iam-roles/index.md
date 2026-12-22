---
tags:
  - aws
description: "AWS IAM roles: trust policy and permissions, roles for EC2, GitHub and other accounts, AssumeRole errors, and removing old roles safely."
---
# AWS IAM Roles

<div class="kb-summary">
A role has two parts: the trust policy says **who** may use it, and the permissions say **what** it may do. If something fails, find out first which of the two is the reason.

*Applies to: AWS IAM · AWS CLI v2*
</div>

```d2
direction: right

w: "Who?\nEC2, Lambda, person,\nother account"
t: "Trust policy\nmay I use the role?"
s: "Temporary access\n15 minutes to 12 hours"
p: "Permissions\nwhat may I do?"
a: "AWS service"

w -> t -> s -> p -> a
```

## Look at a role

```bash
aws iam get-role --role-name <role> --query 'Role.[AssumeRolePolicyDocument,MaxSessionDuration,RoleLastUsed]'
aws iam list-attached-role-policies --role-name <role>
aws iam list-role-policies --role-name <role>          # policies that are written directly into the role
```

## Role for an EC2 server

```bash
aws iam create-role --role-name web-server --assume-role-policy-document '{
  "Version": "2012-10-17",
  "Statement": [{"Effect": "Allow", "Principal": {"Service": "ec2.amazonaws.com"}, "Action": "sts:AssumeRole"}]}'
aws iam attach-role-policy --role-name web-server --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore

aws iam create-instance-profile --instance-profile-name web-server
aws iam add-role-to-instance-profile --instance-profile-name web-server --role-name web-server
aws ec2 associate-iam-instance-profile --instance-id <instance-id> --iam-instance-profile Name=web-server
```

An *instance profile* is the container that connects a role with a server. The console creates it for you.

## Role for GitHub Actions

GitHub proves its identity with a token (OIDC), so there's no key to steal. Always limit the repository **and** the branch:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "Federated": "arn:aws:iam::<account-id>:oidc-provider/token.actions.githubusercontent.com" },
      "Action": "sts:AssumeRoleWithWebIdentity",
      "Condition": {
        "StringEquals": {
          "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
          "token.actions.githubusercontent.com:sub": "repo:<organization>/<repository>:ref:refs/heads/main"
        }
      }
    }
  ]
}
```

Without the condition for `sub`, any repository on GitHub could use your role.

## Role for a program outside AWS

**IAM Roles Anywhere** exchanges a certificate for temporary access. That's better than an access key on a server in the office.

## Errors

| Message | Cause |
|---|---|
| `not authorized to perform: sts:AssumeRole` | The trust policy doesn't name you, or your own policy is missing `sts:AssumeRole`. A wrong condition (MFA, external ID) gives the same message |
| `not authorized to perform: iam:PassRole` | You want to give a role to a service. You need `iam:PassRole` for exactly this role |
| `The requested DurationSeconds exceeds the MaxSessionDuration` | Raise the limit of the role. If a role uses another role, one hour is the maximum |
| `ExpiredToken` | Sign in again. In programs, let the SDK take care of it |
| The trust policy shows an ID such as `AROA…` or `AIDA…` | The role or user named there was deleted. Enter it again |

!!! warning "`iam:PassRole` with `*`"
    Whoever may pass any role to a server also gets the rights of the strongest role. Limit it to certain roles, with the condition `iam:PassedToService`.

## Remove a role

```bash
aws iam get-role --role-name <role> --query 'Role.RoleLastUsed'
```

1. Not used for 90 days? Ask the owner. Some roles are only for emergencies or for the end of the year.
2. Save the policies.
3. First take away the access, for example with the policy `AWSDenyAll`. Wait two weeks.
4. Then delete it.

Don't touch roles that begin with `AWSServiceRoleFor`. The services need them.

## A role was stolen

In the console, use **Revoke active sessions** at the role. It blocks all sessions that began before now. Programs that use the role have to get new access.

## Sources

- [IAM roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles.html)
- [OIDC for GitHub](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_create_for-idp_oidc.html)
- [Troubleshoot roles](https://docs.aws.amazon.com/IAM/latest/UserGuide/troubleshoot_roles.html)

## See also

- [Cross-account access](../cross-account-access/index.md)
- [IAM policies](../iam-policies/index.md)
