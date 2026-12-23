---
tags:
  - azure
  - security
description: "Azure Key Vault keys: which type and size, create one with automatic rotation, own keys for storage and disks, bring your own key, and what happens if a key is lost."
---
# Azure — Key Vault Keys

<div class="kb-summary">
A key in Key Vault never leaves the vault. Programs and services send something there and get it back encrypted, decrypted or signed.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

st: "Storage or disk"
dk: "Data key\n(encrypts the data)"
k: "Your key in the vault\n(encrypts the data key)"

st -> dk -> k
```

## Before you begin

- **Key Vault Crypto Officer** to create keys.
- The vault needs **purge protection** if a service uses the key.
- Do you need your own key at all? Azure already encrypts everything at rest. Your own key makes sense if a rule demands it, or if you want to be able to stop access at once.

!!! danger "No key, no data"
    If the key is gone for good, the data is gone too, including backups. Nobody can help, Microsoft neither.

## Which type?

| Type | For |
|---|---|
| RSA 3072 or 4096 | Storage, disks, databases. The normal choice |
| RSA 2048 | Minimum, for old systems |
| EC P-256, P-384 | Signing. Can't encrypt data |
| `RSA-HSM`, `EC-HSM` | The same in hardware, needs a vault of the type *Premium* |

Before you choose, check what the service accepts. Not every service takes every size.

## Create, with rotation

```bash
az keyvault key create --vault-name <vault> --name cmk-storage --kty RSA --size 3072 --ops wrapKey unwrapKey

cat > policy.json <<'EOF'
{
  "lifetimeActions": [
    { "trigger": { "timeAfterCreate": "P18M" }, "action": { "type": "Rotate" } },
    { "trigger": { "timeBeforeExpiry": "P30D" }, "action": { "type": "Notify" } }
  ],
  "attributes": { "expiryTime": "P2Y" }
}
EOF
az keyvault key rotation-policy update --vault-name <vault> --name cmk-storage --value policy.json
```

Now there's a new version every 18 months. Microsoft advises at least every two years. By hand: `az keyvault key rotate --vault-name <vault> --name cmk-storage`.

**Don't delete or disable old versions** after a rotation. Data or backups may still need them.

## Your own key for a service

It's always the same three steps:

1. The service gets an identity.
2. The identity gets the role **Key Vault Crypto Service Encryption User** at the key.
3. The service gets the address of the key, **without a version**. Then it takes new versions by itself.

Examples: [Encryption](../encryption/index.md).

## Bring your own key

If a rule demands that you create the key yourself: create it in your own HSM, encrypt it with a *key exchange key* from the vault, and import it. It needs Premium and a supported HSM. **Keep a copy in your own HSM.** That's the only case where you have one outside of the vault.

## Copy of a key

```bash
az keyvault key backup --vault-name <vault> --name cmk-storage --file cmk-storage.blob
```

The file is encrypted. It can be restored only in a vault of the **same subscription and geography**. It helps against deletion, not against the loss of the subscription.

## If you disable a key

The services notice it after some time, disks for example after about an hour. Then:

| Service | Effect |
|---|---|
| Storage | All access gives an error (403) |
| VM disks | VM stops and doesn't start |
| SQL Database | Database isn't reachable |

After you enable it again, storage works again soon; VMs you must start yourself. Databases need a repair in some cases.

## Common errors

| Message | Cause | Solution |
|---|---|---|
| Service demands purge protection | It isn't turned on | Turn it on, can't be undone |
| Service has no access to the key | Role or firewall | Check role; allow trusted services |
| Service still uses the old version | Address contains a version | Enter it without a version |
| Rotation doesn't run | Policy or right is missing | `az keyvault key rotation-policy show` |

## Sources

- [Keys](https://learn.microsoft.com/azure/key-vault/keys/about-keys)
- [Rotation](https://learn.microsoft.com/azure/key-vault/keys/how-to-configure-key-rotation)
- [Bring your own key](https://learn.microsoft.com/azure/key-vault/keys/byok-specification)

## See also

- [Encryption](../encryption/index.md)
- [Key Vault](../key-vault/index.md)
