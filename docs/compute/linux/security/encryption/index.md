---
tags:
  - linux
  - security
description: "Encrypt Linux disks with LUKS, unlock them over the network with Tang, check TLS certificates, and set the system crypto policy."
---
# Linux — Encryption

<div class="kb-summary">
Encrypt disks and connections, and keep the keys safe.

*Applies to: RHEL and Rocky 8, 9 and 10; Ubuntu 22.04, 24.04 and 26.04 LTS*
</div>

```d2
direction: right
d: "Data on disk"
l: "LUKS"
n: "Data on the network"
t: "TLS and SSH"
f: "One file to send"
g: "GPG"
d -> l
n -> t
f -> g
```

!!! note "What was checked"
    The facts come from the [Red Hat](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9) and [Ubuntu Server](https://documentation.ubuntu.com/server/) documentation. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`
- **Changes:** encrypting a disk erases it. Check the disk name twice, and have a tested backup
- **Names:** replace anything in `<angle_brackets>` with your own value

## Encrypt a New Disk

1. Find the disk, and check that it's empty. **Any output from `wipefs` means there's something on it, so stop:**

    ```bash
    lsblk -o NAME,SIZE,FSTYPE,SERIAL
    wipefs -n /dev/<new_disk>
    ```

2. Encrypt it, and open it. Choose a name without a dash, because systemd changes dashes:

    ```bash
    cryptsetup luksFormat /dev/<new_disk>
    cryptsetup open /dev/<new_disk> <name>
    mkfs.xfs /dev/mapper/<name>
    ```

3. **Save the header now.** If it's damaged, nobody can read the disk, even with the password:

    ```bash
    cryptsetup luksHeaderBackup /dev/<new_disk> --header-backup-file <safe_place>/<server>-<name>.luks
    ```

    Keep this file and the password in two different safe places, and never on the same disk. An old header backup still opens with the **old** passwords.

4. Open it at every start. Get the UUID with `cryptsetup luksUUID /dev/<new_disk>`, and add it to `/etc/crypttab`:

    ```text
    <name>  UUID=<uuid>  none
    ```

    And to `/etc/fstab`:

    ```text
    /dev/mapper/<name>  <folder>  xfs  defaults,nofail  0 0
    ```

5. Check it:

    ```bash
    systemctl daemon-reload
    findmnt --verify
    mount <folder>
    cryptsetup status <name>
    ```

With `none`, someone must type the password on the console at every start.

To encrypt a disk that already has data, follow [Red Hat's steps](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/security_hardening/encrypting-block-devices-using-luks_security-hardening). For the system disk, it's easiest to choose encryption when you install.

## Unlock Over the Network

With **Tang** and **Clevis**, the server opens its disk by itself, but only while it's on your network. A stolen disk stays closed.

1. On the Tang server:

    ```bash
    dnf install tang
    systemctl enable --now tangd.socket
    tang-show-keys
    ```

2. On the server with the disk:

    ```bash
    dnf install clevis clevis-luks clevis-systemd
    clevis luks bind -d /dev/<disk> tang '{"url":"http://<tang_server>"}'
    clevis luks list -d /dev/<disk>
    ```

    Compare the key it shows with the one from `tang-show-keys` before you say yes.

3. For a data disk, add `_netdev` to the options in **both** `/etc/crypttab` and `/etc/fstab`, and turn this on:

    ```bash
    systemctl enable clevis-luks-askpass.path
    ```

4. For the **system disk**, rebuild the start files instead:

    ```bash
    dnf install clevis-dracut
    dracut -fv --regenerate-all --hostonly-cmdline
    ```

Keep the normal password as well. If Tang is down, it's the only way in. Use two Tang servers, and never put one on a disk that needs Tang to open.

## Check a Certificate

A file:

```bash
openssl x509 -in <certificate_file> -noout -subject -issuer -enddate
```

A running service:

```bash
openssl s_client -connect <server>:443 -servername <server> </dev/null | openssl x509 -noout -subject -enddate
```

To make a request for your certificate authority:

```bash
umask 077
openssl req -new -newkey rsa:3072 -noenc -keyout <server>.key -out <server>.csr \
  -subj "/CN=<server>" -addext "subjectAltName=DNS:<server>"
```

On OpenSSL 1.1.1 (RHEL 8), use `-nodes` instead of `-noenc`. Browsers read the name from `subjectAltName`, so don't leave it out.

## Set the Rules for the Whole Server

On RHEL and Rocky, one policy sets which encryption is allowed for almost everything:

```bash
update-crypto-policies --show
```

| Policy | What it does on RHEL 9 and 10 |
|---|---|
| `DEFAULT` | TLS 1.2 and 1.3. RSA keys from 2048 bits. Right for most servers |
| `FUTURE` | Also TLS 1.2 and 1.3, but RSA keys from 3072 bits, and no 128-bit ciphers. Can break connections to others |
| `LEGACY` | For very old systems. Weaker |
| `FIPS` | Don't set this by hand. FIPS needs a full setup, best done during the install |

An older version of this page said that `FUTURE` allows only TLS 1.3. That was wrong.

To change it, test first, then restart the server so that every program uses it:

```bash
update-crypto-policies --set DEFAULT
reboot
```

## Encrypt One File

```bash
gpg --symmetric --cipher-algo AES256 <file>
gpg --output <file> --decrypt <file>.gpg
```

Send the password another way, for example by phone.

## Verify

- `lsblk -f` shows `crypto_LUKS` on the disks that should be encrypted
- You **tested** the saved password: `cryptsetup open --test-passphrase /dev/<disk>`
- The server starts with its disks open
- No certificate ends within 30 days

## See also

- [Hardening](../hardening/index.md)
- [Authentication](../authentication/index.md)
- [Backup and restore](../../operations/backup-restore/index.md)
