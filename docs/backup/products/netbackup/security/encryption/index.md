---
tags:
  - netbackup
  - security
description: "Encrypt NetBackup data on the network and on storage, choose a key server, and protect the keys and passphrases."
---
# NetBackup — Encryption

<div class="kb-summary">
Protect the data on the network and on the storage. And never lose the keys.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: down
c: "Client"
m: "Media server"
s: "Storage\n(encrypted)"
k: "Key server"
c -> m: "encrypted network (DTE)"
m -> s: "writes"
k -> m: "keys"
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** a role for security, and root on the primary server
- **Changes:** **a lost key means lost backups.** Read [Don't lose the keys](#dont-lose-the-keys) first
- **Names:** replace anything in `<angle_brackets>`, and `primary.example.com`, with your own values
- **Paths:** commands are for Linux. On Windows, `/usr/openv/netbackup/bin/` is `install_path\NetBackup\bin\`

## On the Network

NetBackup always protects its control messages. For the **backup data**, there's a global setting:

| Mode | What it means |
|---|---|
| Preferred off | Encrypted only if a client asks for it |
| **Preferred on** | Encrypted, unless a client has it off. **Default for new installations** |
| Enforced | Always. Jobs fail for clients with it off, and for hosts older than 9.1 |

An upgraded system may still have *Preferred off*. Look:

```bash
/usr/openv/netbackup/bin/admincmd/nbseccmd -getsecurityconfig -dteglobalmode
```

Change it in **Settings > Global security > Secure communication**, or with `-setsecurityconfig -dteglobalmode 0|1|2`.

**How to get to Enforced:**

1. Set *Preferred on*. Look at the speed and at the CPU of the media servers
2. Upgrade hosts older than 9.1
3. Find clients that have it off: on the client, `nbgetconfig DTE_CLIENT_MODE`
4. Set *Enforced*, and watch the jobs for a week

More: [Global setting](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v152881323-174078201), [setting for one client](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v147628584-174078201).

## On the Storage

| Storage | How |
|---|---|
| MSDP | Turn on encryption for the pool, best on the day you make it. With a key server, the keys are safer |
| Cloud | Encryption with a key server |
| Tape | The drive encrypts. The name of the volume pool starts with `ENCR_` |
| Everything, already on the client | Client encryption. **Deduplication then hardly works**, and it needs CPU on the client |

More: [Destinations for encryption](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v146051229-174078201).

## The Key Server

| Choice | Good for |
|---|---|
| NetBackup's own KMS | Easy. It runs on the primary server |
| External KMS | You already have a key server with KMIP. **The keys aren't on the backup server** |
| Cloud KMS | Storage in the same cloud |

**Set up NetBackup's own:** **Security > KMS > Configure > NetBackup KMS**. Choose **your own passphrases** for HMK and KPK, and write them into your vault. With random ones, nobody can type them in again later. Then add a key group for the storage. See [Configure](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v172898557-173916263) and [key groups](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v172898559-173916263).

**Look at the keys:**

```bash
/usr/openv/netbackup/bin/admincmd/nbkmsutil -listkgs
/usr/openv/netbackup/bin/admincmd/nbkmsutil -listkeys -kgname <group>
```

More: [nbkmsutil](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14670672-173888470), [external KMS](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v141200074-174078201).

## Don't Lose the Keys

!!! danger "The catalog backup doesn't have the KMS keys by default"
    If the primary server is lost, you can recover the catalog and still can't read one encrypted backup.

Choose at least one:

1. **Put them in the recovery package.** On the primary server, set `KMS_CONFIG_IN_CATALOG_BKUP = 1`, and run a catalog backup. The package is protected by its passphrase. See [Recovery packages](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v125243863-174078201)
2. **Export them**, and keep the file and its passphrase in two different safe places:

    ```bash
    /usr/openv/netbackup/bin/admincmd/nbkmsutil -export -path <file>
    ```

3. **Use an external key server** with its own backup

**In your vault, outside the backup system:**

- [ ] Passphrase of the recovery package. Old ones too, as long as you keep old packages
- [ ] Passphrases for HMK and KPK
- [ ] Passphrase of each key export
- [ ] Keys for client encryption, if you use it

**Test it once a year:** recover the catalog on a test server, then restore from an **encrypted** backup.

**Never delete a key** while a backup still needs it. Make a new key, and leave the old one there.

## See also

- [Recover the catalog](../../operations/backup-restore/index.md#recover-the-catalog)
- [Hardening](../hardening/index.md)
