---
tags:
  - azure
  - storage
description: "Azure lifecycle rules: a complete example with versions, test it safely, how long it takes, typical mistakes with archive, and how to stop a rule."
---
# Azure Storage Lifecycle Management

<div class="kb-summary">
A lifecycle rule moves old blobs to a cheaper tier or deletes them. Azure runs it by itself. A wrong rule deletes data without asking.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

n: "New blob\n(hot)"
c: "Cool\nafter 30 days"
co: "Cold\nafter 90 days"
x: "Deleted\nafter 365 days"

n -> c -> co -> x
```

## Before you begin

- Does somebody have to keep the data by law or contract? Ask first.
- Turn on [soft delete](../blob-storage/index.md#protect-from-deletion). It's your only way back.
- Look at the files: how old are they, how big, and how often are they read?
- Are they small? Moving a million files of 10 KB can cost more than it saves.

## An example

```json title="policy.json"
{
  "rules": [
    {
      "name": "logs",
      "enabled": true,
      "type": "Lifecycle",
      "definition": {
        "filters": {
          "blobTypes": ["blockBlob"],
          "prefixMatch": ["logs/app-"]
        },
        "actions": {
          "baseBlob": {
            "tierToCool": {"daysAfterModificationGreaterThan": 30},
            "tierToCold": {"daysAfterModificationGreaterThan": 90},
            "delete": {"daysAfterModificationGreaterThan": 365}
          },
          "version": {"delete": {"daysAfterCreationGreaterThan": 60}},
          "snapshot": {"delete": {"daysAfterCreationGreaterThan": 60}}
        }
      }
    }
  ]
}
```

- `prefixMatch` begins with the **name of the container**, and capital letters matter. Here: container `logs`, files that begin with `app-`.
- Without `prefixMatch`, the rule applies to the **whole account**.
- Without `version`, old versions stay for ever.

## Test and turn on

1. Save the present rules. A new policy **replaces all of them**.
2. Test with a container that has only copies, and with a small number of days.
3. Show which files would be affected.
4. Turn it on, and look at the result after two days.

```bash
az storage account management-policy show --resource-group <rg> --account-name <account> > policy-before.json

# Which files are older than one year? Only shows them
az storage blob list --auth-mode login --account-name <account> --container-name logs --prefix app- \
  --num-results "*" --query "[?properties.lastModified<'2025-12-01'].{name:name, date:properties.lastModified}" --output table

az storage account management-policy create --resource-group <rg> --account-name <account> --policy @policy.json
```

The first command gives an error if there are no rules yet. That's fine.

A new or changed rule needs **up to 24 hours** until it starts. With many files, one run isn't enough.

## Typical mistakes

| Mistake | What happens |
|---|---|
| `tierToArchive` with ZRS, GZRS or RA-GZRS | Not supported |
| File was brought back from the archive | Its old date still counts, so the rule archives it again. Add `daysAfterLastTierChangeGreaterThan` |
| Delete after 60 days, but in archive since day 30 | You pay for the full 180 days |
| Rule by last access without access tracking | It doesn't work. Turn on tracking first |
| Expecting free space at once | Soft delete and versions still keep the data |
| Container with a legal hold | Deleting doesn't work there. That's correct |
| Premium block blob account | Can delete, but has no tiers |

## Did it work?

- **Metrics** → **Blob Capacity** → split by **Blob tier**.
- An event `LifecyclePolicyCompleted` in Event Grid tells you how many files were changed and how many failed.
- Resource logs show single files.

## Stop a rule

In the portal: **Lifecycle management** → the rule → **Disable**. A run that has already started can continue for a while. Then restore files with soft delete.

## Sources

- [Overview](https://learn.microsoft.com/azure/storage/blobs/lifecycle-management-overview)
- [Structure of a policy](https://learn.microsoft.com/azure/storage/blobs/lifecycle-management-policy-structure)
- [Set up a policy](https://learn.microsoft.com/azure/storage/blobs/lifecycle-management-policy-configure)
- [Questions and answers](https://learn.microsoft.com/azure/storage/blobs/lifecycle-management-policy-faq)

## See also

- [Blob Storage](../blob-storage/index.md)
- [Capacity](../capacity/index.md)
