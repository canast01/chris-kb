---
tags:
  - security
description: "Check encryption keys in AWS KMS and NetApp ONTAP, change them safely, and avoid deleting a key that is still needed."
---
# Data Protection — Key Management

<div class="kb-summary">
Where are the encryption keys, are they healthy, and what must you never delete?

*Applies to: AWS KMS, NetApp ONTAP 9*
</div>

```d2
direction: down

q: "Is this key still used,\nalso by old backups?" {shape: diamond}
k: "Keep it"
d: "Disable it and wait"
e: "Did anything stop working?" {shape: diamond}
o: "Turn it on again"
x: "Only now plan the deletion,\nwith a second person"

q -> k: yes or not sure
q -> d: no
d -> e
e -> o: yes
e -> x: no
```

!!! danger "A deleted key means lost data"
    When an AWS KMS key is deleted, [everything encrypted with it can never be read again](https://docs.aws.amazon.com/kms/latest/developerguide/deleting-keys.html). That includes old backups. If you aren't sure, **keep the key**.

## Before you begin

- You need an account that may read keys. To stop a deletion or turn a key on, you need more rights
- Know who owns the key and which data it protects
- Disabling, deleting or rotating a key is a change. Plan it and get approval

## AWS KMS

These commands only read. Check the account and the Region first:

```bash
aws sts get-caller-identity
aws configure get region

aws kms describe-key --key-id <key-id>
aws kms get-key-rotation-status --key-id <key-id>
```

Look at `KeyState` in the first result:

| KeyState | What it means |
|---|---|
| `Enabled` | Normal |
| `Disabled` | Nothing can use it. You can turn it on again |
| `PendingDeletion` | **Urgent.** It will be deleted on the date in `DeletionDate` |

### A key is waiting to be deleted

AWS waits **7 to 30 days** before it deletes a key. The default is 30. You can only stop it before that date.

1. Write down the key ID, the account, the Region and the deletion date
2. Call the key owner and the security team **now**
3. Find out in CloudTrail who asked for it. Keep the logs
4. If the key is still needed, stop the deletion:

```bash
aws kms cancel-key-deletion --key-id <key-id>
```

5. **The key is [still off after this](https://docs.aws.amazon.com/kms/latest/APIReference/API_CancelKeyDeletion.html).** Turn it on, then check that `KeyState` is `Enabled`:

```bash
aws kms enable-key --key-id <key-id>
aws kms describe-key --key-id <key-id> --query KeyMetadata.KeyState
```

Don't create a new key as a replacement. A new key can't open the old data.

### Changing (rotating) a key

With automatic rotation, AWS makes new key material and [keeps the old material](https://docs.aws.amazon.com/kms/latest/developerguide/rotate-keys.html). Old data still opens, and you don't change your apps. This doesn't apply to keys with material that you imported yourself: if you delete that material, or it expires, the key stops working.

## NetApp ONTAP

These commands only read:

```text
security key-manager external show-status
security key-manager key query
volume show -fields is-encrypted,encryption-state
```

- `external show-status` is for [key servers outside the cluster](https://docs.netapp.com/us-en/ontap-cli/security-key-manager-external-show-status.html). Every server should say `available`
- In `key query`, the **Restored** column should say `true` for every key
- `encryption-state` says `full` for an encrypted volume and `none` for a volume that isn't

**Do you use the key manager inside the cluster?** Then keep a copy of its backup and its passphrase outside the cluster. You need them to [recover after a disaster](https://docs.netapp.com/us-en/ontap-cli/security-key-manager-onboard-show-backup.html):

```text
security key-manager onboard show-backup
```

The output is secret. Keep it in your password vault, not in a ticket.

## Rules

- Every key has an owner, and a second person who can reach it
- Keep keys away from the data that they protect
- Before you disable a key, plan and approve it. **Apps can stop**
- Test once a year that you can restore a backup with the stored keys

## Next

- [Data Encryption](../data-encryption/index.md): disks, network traffic and databases
