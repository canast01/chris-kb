---
tags:
  - aws
description: "AWS CLI for IAM: who am I, show the rights of a role, find users without MFA, take on a role, and test a permission."
---
# IAM with the AWS CLI

<div class="kb-summary">
IAM commands work the same in every Region. Before you delete a user, role or policy, look at when it was used last and who uses it.

*Applies to: AWS CLI v2 · AWS IAM*
</div>

```d2
direction: right

i: "Who am I?\nget-caller-identity"
r: "Which rights?\nlist-attached-role-policies"
t: "Would it work?\nsimulate-principal-policy"
u: "Used last?\nget-role"
c: "Change"

i -> r -> t -> u -> c
```

## Who am I?

```bash
aws sts get-caller-identity
```

## Rights of a role

```bash
aws iam get-role --role-name <role> --query 'Role.[Arn,RoleLastUsed,AssumeRolePolicyDocument]'
aws iam list-attached-role-policies --role-name <role> --query 'AttachedPolicies[].PolicyArn'
aws iam list-role-policies --role-name <role>
aws iam get-role-policy --role-name <role> --policy-name <policy>

# Text of a managed policy
V=$(aws iam get-policy --policy-arn <policy-arn> --query Policy.DefaultVersionId --output text)
aws iam get-policy-version --policy-arn <policy-arn> --version-id "$V" --query PolicyVersion.Document
```

Who uses a policy? `aws iam list-entities-for-policy --policy-arn <policy-arn>`

## Users

```bash
aws iam list-users --query 'Users[].[UserName,CreateDate,PasswordLastUsed]' --output table

# Without MFA
for U in $(aws iam list-users --query 'Users[].UserName' --output text); do
  [ -z "$(aws iam list-mfa-devices --user-name "$U" --query 'MFADevices[].SerialNumber' --output text)" ] && echo "$U"
done
```

Access keys have [their own page](../../identity/access-keys/index.md).

## Take on a role

With a profile, it's simple. See [Cross-account access](../../identity/cross-account-access/index.md#use-it). To test the trust policy only:

```bash
aws sts assume-role --role-arn <role-arn> --role-session-name test --query 'AssumedRoleUser.Arn'
```

The `--query` part prevents that the temporary keys are shown on the screen.

## Test a right

```bash
aws iam simulate-principal-policy --policy-source-arn <role-arn> --action-names ec2:StopInstances \
  --query 'EvaluationResults[].[EvalActionName,EvalDecision]' --output table
```

## Change a policy, with a way back

```bash
aws iam create-policy-version --policy-arn <policy-arn> --policy-document file://new.json --set-as-default
aws iam set-default-policy-version --policy-arn <policy-arn> --version-id v3      # back to the old one
```

A policy can have five versions. Delete the oldest one if there's no space.

## Errors

| Message | Meaning |
|---|---|
| `DeleteConflict` | Something is still attached, such as policies, keys or an instance profile |
| `EntityAlreadyExists` | The name is already used |
| `MalformedPolicyDocument` | Error in the text. Check it with `aws accessanalyzer validate-policy` |
| `LimitExceeded` | Too many versions, policies or roles |
| `NoSuchEntity` just after creating | Wait some seconds. IAM is distributed worldwide |

## Sources

- [IAM commands](https://docs.aws.amazon.com/cli/latest/reference/iam/)
- [Policy simulator](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_testing-policies.html)

## See also

- [IAM policies](../../identity/iam-policies/index.md)
- [Permission review](../../identity/permission-review/index.md)
