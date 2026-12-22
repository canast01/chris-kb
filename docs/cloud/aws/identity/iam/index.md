---
tags:
  - aws
description: "AWS IAM basics: users, roles and policies, how AWS decides about a request, first settings for a new account, and the root user."
---
# AWS IAM

<div class="kb-summary">
IAM decides who may do what. Everything is forbidden until a policy allows it, and a single "deny" always wins.

*Applies to: AWS IAM · AWS CLI v2*
</div>

```d2
direction: down

r: "Request"
d: "Is there a Deny anywhere?"
o: "Do the rules of the\norganization allow it?"
a: "Does a policy allow it?\n(identity or resource)"
b: "Do the permissions boundary\nand session policy allow it?"
y: "Allowed"
n: "Denied"

r -> d
d -> n: "yes"
d -> o: "no"
o -> n: "no"
o -> a: "yes"
a -> n: "no"
a -> b: "yes"
b -> n: "no"
b -> y: "yes"
```

This picture is simplified. For another account, **both** sides have to allow the request.

## Terms

| Term | Meaning |
|---|---|
| User | One person or program with permanent access. Avoid it |
| Role | Rights that somebody takes on for a certain time |
| Group | Several users with the same rights |
| Policy | The text with the rules |
| Permissions boundary | The maximum that a user or role can ever have |
| SCP, RCP | Limits for whole accounts, see [SCPs](../../governance/service-control-policies/index.md) |

## Who am I?

```bash
aws sts get-caller-identity
```

Many "Access Denied" errors come from the wrong profile or the wrong account. So start here.

## A new account

1. **Root user**: turn on MFA with a passkey or security key, and delete its access keys. With AWS Organizations, you can remove the root passwords of the member accounts and manage them centrally.
2. **People**: connect IAM Identity Center with your directory, such as Entra ID. Turn on MFA.
3. **Emergency access**: one or two users with a long password and a security key, kept in a safe. Set an alarm for each use.
4. **Log**: turn on [CloudTrail](../../monitoring/cloudtrail/index.md) for all Regions.
5. **Check**: create an external access analyzer. It's free, and shows what others can reach.

Only use the root user for the few tasks that nobody else can do, such as closing the account or removing a bucket policy that locks out everybody.

## Quick check

```bash
aws iam get-account-summary --query 'SummaryMap.{RootMFA:AccountMFAEnabled,RootKeys:AccountAccessKeysPresent,Users:Users,Roles:Roles}'
```

`RootMFA` should be `1`, and `RootKeys` `0`.

```bash
aws iam generate-credential-report
aws iam get-credential-report --query Content --output text | base64 -d | cut -d, -f1,4,5,8,9,11
```

The report shows, for each user, the password, its last use, MFA, and the first access key.

## Sign in from the command line

```bash
aws configure sso                 # once, with IAM Identity Center
aws sso login --profile <profile>
```

For accounts without Identity Center, newer versions of the CLI have `aws login`. It uses your login in the browser, so you don't need an access key.

## Good to know

- IAM is worldwide. Changes need some seconds to reach all Regions. A script that creates a role and uses it immediately should try again after a pause.
- IAM is free.
- Groups can't be named in a policy as a principal. Use a role.

## Sources

- [How AWS decides](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html)
- [Best practices](https://docs.aws.amazon.com/IAM/latest/UserGuide/best-practices.html)
- [Tasks for the root user](https://docs.aws.amazon.com/IAM/latest/UserGuide/root-user-tasks.html)

## See also

- [IAM policies](../iam-policies/index.md)
- [IAM commands](../../cli-reference/iam/index.md)
