---
tags:
  - commvault
  - security
description: "Encrypt Commvault backups on disk, in the cloud and on the network, use a key server, and never lose the keys."
---
# Commvault — Encryption

<div class="kb-summary">
How to encrypt backups, and how not to lose the keys.

*Applies to: Commvault 11.44 LTS · 11.46 where a page says so*
</div>

```d2
direction: right
c: "Server"
m: "MediaAgent"
s: "Storage"
k: "Key server"
n: "Keys in a\nsafe place"
c -> m: "tunnel, encrypted"
m -> s: "encrypted data"
k -> m: "keys"
k -> n: "backup"
```

!!! note "What was checked"
    The facts come from Commvault's guides for 11.44, its release page and its API pages, read in December 2026. **Nothing was run on a real CommCell.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** an administrator for the storage. For a key server: its administrator too
- **Changes:** **new backups are encrypted, old ones stay as they are.** Without the keys, no restore is possible
- **Names:** replace anything in `<angle_brackets>`, and `commandcenter.example.com`, with your own values
- **Menus:** paths such as **Manage > Plans** are in the Command Center, the web interface. Your menus can differ a little, depending on your rights

## Encrypt the Storage

1. **Manage > Storage > Disk**, and open the storage. For cloud storage: **Cloud**
2. **Configuration** tab, section **Encryption**, turn on **Encrypt**
3. Cipher **AES**, key length **256**
4. **Key management server:** the built-in one, or your own. See below
5. **Save**, then run a backup **and a restore**

More: [Encrypt disk storage](https://documentation.commvault.com/11.44/software/configuring_software_encryption_on_disk_storage.html), [software encryption](https://documentation.commvault.com/11.44/software/software_encryption.html).

**On the way,** Commvault uses an encrypted tunnel on port 8403. New clients send everything through it by default. **But clients that were once on 11.21 or older can send the backup data directly, on port 8400.** To change that, delete their setting `nCLNT_FORCE_TUNNEL`. To make encryption a rule for all network routes, add the setting `mandateEncryption`. More: [Automatic tunnel](https://documentation.commvault.com/11.44/software/enabling_and_encrypting_automatic_tunneling.html), [encrypt all routes](https://documentation.commvault.com/11.44/commcell-console/encrypting_network_traffic_at_commcell_level.html).

**Tape drives** can encrypt in the hardware. See [what is supported](https://documentation.commvault.com/11.44/software/data_encryption_support.html).

## Which Key Server?

| Choice | Good | Think about |
|---|---|---|
| Built-in | Nothing to run | The keys are in the CommServe's database. **Protect the DR backup** |
| [Passphrase](https://documentation.commvault.com/11.44/software/adding_passphrase_key_management_server.html) | Simple | **Lose the passphrase, lose the backups** |
| Your own key server, or one in the cloud | The keys are away from the backups | If it's down, no restores. It needs a backup too |

You add one at **Manage > Settings > Advanced > Key management servers**.

## Don't Lose the Keys

!!! danger "No key, no restore. Commvault can't help either"
    Think of the day when the CommServe and the data centre are gone. Where are the keys then?

- [ ] The DR backup is in another place, **and few people can read it.** Commvault doesn't encrypt it
- [ ] **Passphrase:** at least two export places, and written down in a safe
- [ ] **Own key server:** it has its own backup, outside Commvault
- [ ] **LiveSync:** the passphrase is on **all** SQL clients, not only on the CommServe
- [ ] Once a year: restore with only the things from the safe

## Change the Key Server

1. **Back up the old key server.** Keep it. After a DR restore, you may need the old keys
2. Add the new one
3. Change **each** storage to the new one
4. Change the password protection too, if it used the old one
5. Restore an **old** and a new backup
6. Only then remove the old one from Commvault

More: [Change the key server](https://documentation.commvault.com/11.44/software/changing_key_management_server_in_commcell_environment.html).

## See also

- [Backup and Restore](../../operations/backup-restore/index.md)
- [Hardening](../hardening/index.md)
- [Authentication](../authentication/index.md)
