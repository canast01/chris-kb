---
tags:
  - aws
description: "AWS Backup vaults: Vault Lock in governance and compliance mode, access policies, copies in another account, and logically air-gapped vaults."
---
# AWS Backup Vaults

<div class="kb-summary">
A vault holds the backups. Without a lock, an attacker with administrator rights can delete them all. Lock the vault, and keep a copy in another account.

*Applies to: AWS Backup · AWS CLI v2*
</div>

```d2
direction: right

p: "Production account" {
  r: "Resources"
  v: "Vault"
  r -> v
}
b: "Backup account\nother administrators" {
  l: "Locked vault"
}
x: "Attacker with\nadministrator rights"

p.v -> b.l: "copy every day"
x -> p.v: "may delete" {style.stroke-dash: 4}
x -> b.l: "no access" {style.stroke-dash: 4}
```

## Look at a vault

```bash
aws backup list-backup-vaults --query 'BackupVaultList[].[BackupVaultName,NumberOfRecoveryPoints,Locked,MinRetentionDays,MaxRetentionDays]' --output table
aws backup get-backup-vault-access-policy --backup-vault-name prod
```

## Vault Lock

| | Governance mode | Compliance mode |
|---|---|---|
| Who can remove it? | People with the right permissions | **Nobody**, not even AWS, once the grace time is over |
| For | Protection from mistakes | Legal requirements and ransomware |
| Set it | Without `--changeable-for-days` | With `--changeable-for-days`, at least 3 |

```bash
# Governance mode
aws backup put-backup-vault-lock-configuration --backup-vault-name prod \
  --min-retention-days 7 --max-retention-days 400
```

A lock sets limits for the retention. A job whose retention is outside these limits **fails**. So compare them with your plans first. Backups that were in the vault before aren't affected.

!!! danger "Compliance mode can't be undone"
    The option `--changeable-for-days` alone turns it on. After this time, you can't remove the lock, shorten the retention or delete backups. You pay until the retention ends.

    - Test in a new, empty vault with a short retention.
    - Always set `--max-retention-days`. Without it, a backup without an end date can **never** be deleted.
    - Take 14 days or more instead of 3, and check all jobs during this time.

Until the date, this removes it: `aws backup delete-backup-vault-lock-configuration --backup-vault-name <vault>`. The value `LockDate` in `describe-backup-vault` shows the date.

## A copy in another account

Both accounts have to be in the same organization. In the management account, turn on **Cross-account backup** in the settings of AWS Backup. Then allow it on the target vault:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": { "AWS": "arn:aws:iam::<production-account-id>:root" },
      "Action": "backup:CopyIntoBackupVault",
      "Resource": "*"
    }
  ]
}
```

```bash
aws backup put-backup-vault-access-policy --backup-vault-name prod-copy --policy file://access.json
```

If copies fail, it's usually the **key**. For most services, the source must use your own KMS key, and the key policy has to allow the other account to use it. See [Copies fail](../backup-jobs/index.md#copies-fail).

The target vault can't be the vault with the name `Default`.

## Logically air-gapped vault

This kind of vault is always locked in compliance mode, and the copies are stored in an account that belongs to AWS. You can share it with a clean account and restore there directly, without copying first.

With **multi-party approval**, a group of trusted people can open access, even if you've lost your own accounts.

```bash
aws backup create-logically-air-gapped-backup-vault --backup-vault-name airgap \
  --min-retention-days 7 --max-retention-days 35
```

Because the lock is immediate here, start with short times.

## Delete a vault

Only an empty vault can be deleted. First ask whether somebody still needs the backups, and look at each recovery point. There's no recycle bin.

## Sources

- [AWS Backup Vault Lock](https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html)
- [Backups that can't be deleted in compliance mode](https://repost.aws/articles/ARQ9rpTCBGQfyqKWDKCvNV8g/troubleshooting-and-preventing-undeletable-recovery-points-in-aws-backup-compliance-mode-vaults)
- [Copies across accounts](https://docs.aws.amazon.com/aws-backup/latest/devguide/create-cross-account-backup.html)
- [Logically air-gapped vaults](https://docs.aws.amazon.com/aws-backup/latest/devguide/logicallyairgappedvault.html)

## See also

- [Backup plans](../backup-plans/index.md)
- [Isolated recovery environment](../../../../backup/dr-operations/ire/index.md)
