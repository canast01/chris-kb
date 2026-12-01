---
tags:
  - security
---
# Data Protection — Key Management


!!! danger "Key creation and deletion commands removed"
    The old block mixed checks with creating a key, changing its rotation, scheduling it for deletion, then trying to cancel. **If cancelling failed, the key could still be deleted.** AWS says that once a key is deleted, **data encrypted with it can't be recovered**. **If a key may be scheduled for deletion, contact the security team, key owners and AWS support immediately.** Check its exact ID, status and deletion date, and agree how to cancel safely **before that date**. Cancelling might not turn it back on, so check its status before you rely on it. Don't delete, recreate or replace the key, or try to re-encrypt the data. Check CloudTrail. Keep the logs. If data was lost or people have lost access, treat it as an emergency. The deletion details come from AWS. The rest is general safety guidance.

```bash
# View only. Check the exact key ID, Region and account first
aws kms describe-key --key-id <key-id>
aws kms get-key-rotation-status --key-id <key-id>
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**Before anyone deletes a key:** check everything encrypted with it, including backups and old data. Check with its owners, the security team **and a second person**. If you aren't sure, **keep it**. AWS says to [disable a key instead of deleting it](https://docs.aws.amazon.com/kms/latest/developerguide/deleting-keys-scheduling-key-deletion.html) if you aren't sure. **Disabling it can stop apps**, so plan, test and approve that first.

```bash
# Check key manager status
security key-manager show

# Query encryption keys
security key-manager key query

# Check volume encryption state
volume show -fields encryption-state
```

```d2
direction: down

component_a: "Component A" {shape: rectangle}
component_b: "Component B" {shape: rectangle}
component_c: "Component C" {shape: rectangle}

component_a -> component_b: uses
component_b -> component_c: uses
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

