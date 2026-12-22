---
tags:
  - aws
description: "AWS access keys: better alternatives, find old and unused keys, exchange a key without downtime, and what to do if a key was published."
---
# AWS Access Keys

<div class="kb-summary">
An access key works from anywhere, without MFA, and until somebody deletes it. Replace it with a role where you can. If a key was published, deactivate it first and ask questions later.

*Applies to: AWS IAM · AWS CLI v2*
</div>

```d2
direction: right

a: "Key 1 active"
b: "Create key 2"
c: "Change the program,\nand test it"
d: "Deactivate key 1"
e: "Wait some days"
f: "Delete key 1"

a -> b -> c -> d -> e -> f
d -> a: "something fails:\nactivate again" {style.stroke-dash: 4}
```

## Better than a key

| Who needs access? | Instead of a key |
|---|---|
| A person at the command line | `aws sso login`, or `aws login` |
| EC2, Lambda, ECS, EKS | A role |
| GitHub, GitLab and others | OIDC with a [role](../iam-roles/index.md#role-for-github-actions) |
| A server in the office | IAM Roles Anywhere |
| Another company | A role with an [external ID](../cross-account-access/index.md) |

The **root user** must never have a key.

## Find old keys

```bash
for U in $(aws iam list-users --query 'Users[].UserName' --output text); do
  aws iam list-access-keys --user-name "$U" \
    --query 'AccessKeyMetadata[].[UserName,AccessKeyId,Status,CreateDate]' --output text
done | sort -k4

aws iam get-access-key-last-used --access-key-id <key-id>
```

The last use shows the date, the service and the Region. `N/A` means never.

Deactivate keys that haven't been used for 45 days, after you've asked the owner, and exchange those older than 90 days. Security Hub checks both (IAM.22 and IAM.3).

## Exchange a key

A user can have two keys, so there's no downtime. Do it step by step, not as one script:

1. Find out **which program** uses the key, and who owns it.
2. Create the second key in the console: **IAM > Users > user > Security credentials > Create access key**. The secret part is only shown **once**. Put it directly into [Secrets Manager](../../security/secrets-manager/index.md) or the vault of your build system, not into an email or a ticket.
3. Change the program to the new key, and test it.
4. Check that the old key isn't used any more. The date must be from before the change:

    ```bash
    aws iam get-access-key-last-used --access-key-id <old-key-id>
    ```

5. Turn the old key off. This can be undone with `Active`:

    ```bash
    aws iam update-access-key --user-name <user> --access-key-id <old-key-id> --status Inactive
    ```

6. Wait at least two weeks, longer if there are monthly jobs. If nothing fails, delete the old key in the console. That **can't be undone**.

## A key was published

!!! danger "Act within minutes"
    Programs search public repositories all the time and use a key they find right away. Deleting the commit doesn't help.

1. **Deactivate** the key with `update-access-key … --status Inactive`.
2. Block sessions that were made with it: attach the policy `AWSDenyAll` to the user.
3. Look in CloudTrail at what was done with the key:

    ```bash
    aws cloudtrail lookup-events --lookup-attributes AttributeKey=AccessKeyId,AttributeValue=<key-id> \
      --query 'Events[].[EventTime,EventName,Username]' --output table
    ```

    This only shows the last 90 days, one Region, and no access to files in S3.
4. Search for things that you didn't create, in **all** Regions: users, roles, keys, EC2 servers and Lambda functions.
5. Create a new key only if there's no other way.
6. Open a case at AWS Support. AWS often attaches a policy such as `AWSCompromisedKeyQuarantineV3` by itself. It limits only some actions, so it doesn't replace step 1.

## Prevent it

- Use an SCP that denies `iam:CreateAccessKey`, with an exception for a few cases.
- Turn on a check for secrets in your Git repositories, and before each commit.
- Limit a necessary key with the condition `aws:SourceIp` or `aws:SourceVpce`.

## Sources

- [Manage access keys](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_access-keys.html)
- [Suspicious activity](https://repost.aws/knowledge-center/troubleshoot-iam-user-security-activity)
- [How to rotate keys](https://aws.amazon.com/blogs/security/how-to-rotate-access-keys-for-iam-users/)

## See also

- [IAM roles](../iam-roles/index.md)
- [GuardDuty](../../security/guardduty/index.md)
