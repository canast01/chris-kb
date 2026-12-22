---
tags:
  - aws
description: "AWS permission review: a quarterly routine for administrators, unused roles and keys, outside access, and removing rights without breaking anything."
---
# AWS Permission Review

<div class="kb-summary">
Rights grow over the years, and nobody takes them away. Look at them every three months, in this order: administrators, access from outside, unused access, too many rights.

*Applies to: AWS IAM · IAM Access Analyzer · AWS CLI v2*
</div>

```d2
direction: right

a: "1. Who is\nadministrator?"
b: "2. Who comes\nfrom outside?"
c: "3. What isn't\nused?"
d: "4. Which rights\nare too wide?"
e: "Ask the owner"
f: "Remove, watch,\nwrite it down"

a -> b -> c -> d -> e -> f
```

## 1. Administrators

```bash
aws iam list-entities-for-policy --policy-arn arn:aws:iam::aws:policy/AdministratorAccess \
  --query '{Users:PolicyUsers[].UserName,Groups:PolicyGroups[].GroupName,Roles:PolicyRoles[].RoleName}'
```

Every name needs a reason and an owner. Also look at your own policies with `"Action": "*"`, and at `IAMFullAccess` and `PowerUserAccess`. Whoever may change IAM can become an administrator.

With IAM Identity Center, look at the assignments of the permission sets too.

## 2. Access from outside

The **external access** analyzer is free. It shows buckets, roles, keys and queues that can be reached from another account or by everybody. It works per Region:

```bash
aws accessanalyzer create-analyzer --analyzer-name external --type ACCOUNT
aws accessanalyzer list-findings-v2 --analyzer-arn <analyzer-arn> \
  --filter '{"status":{"eq":["ACTIVE"]}}' --query 'findings[].[resourceType,resource,findingType]' --output table
```

Archive what's wanted, with a comment. Solve the rest.

## 3. Unused access

The **unused access** analyzer costs money for each role and user. It finds unused roles, keys, passwords and single rights. Without it:

```bash
# When was a role used last?
aws iam get-role --role-name <role> --query 'Role.RoleLastUsed'

# Which services does it use at all?
JOB=$(aws iam generate-service-last-accessed-details --arn <role-arn> --query JobId --output text)
aws iam get-service-last-accessed-details --job-id "$JOB" \
  --query 'ServicesLastAccessed[].[ServiceNamespace,LastAuthenticated]' --output table
```

Rows without a date weren't used in the time that AWS looks back.

## 4. Too many rights

- Replace `*` in *Action* and *Resource* with what's needed. Access Analyzer can write a policy from the real use.
- Look for `iam:PassRole`, `sts:AssumeRole` and `kms:Decrypt` on `*`.
- `ReadOnlyAccess` can read data too, for example files in S3. For people who only need to see settings, use `ViewOnlyAccess`.

## Remove rights safely

1. Tell the owner, with a date.
2. Save the old policy: `aws iam get-policy-version --policy-arn <arn> --version-id <version>`
3. Create a new version. If something fails, go back with `aws iam set-default-policy-version`.
4. Watch `AccessDenied` in CloudTrail for some days.
5. Remember tasks that run rarely: month end, year end, restores, emergencies.

## Record

| Date | Account | Role or user | Finding | Decision | Owner | Done |
|---|---|---|---|---|---|---|
| | | | | | | |

An auditor wants to see that somebody looked, decided and acted. A list without decisions isn't enough.

## Sources

- [IAM Access Analyzer](https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html)
- [Last use of services](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_last-accessed.html)

## See also

- [Access keys](../access-keys/index.md)
- [Compliance review](../../governance/compliance-review/index.md)
