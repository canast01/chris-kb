---
tags:
  - deployment
  - veeam
search:
  boost: 1.5
description: "Install Veeam Backup & Replication 13: appliance or Windows, first setup, vCenter, proxy, repository, first job, second copy and first restore."
---
# Veeam — Initial Deployment

<div class="kb-summary">
From an empty server to the first backup that you have restored.

*Applies to: Veeam Backup & Replication 13.2 · 12.3.2 where a page says so*
</div>

```d2
direction: right
a: "Backup\nserver"
b: "vCenter"
c: "Proxy and\nrepository"
d: "First job"
e: "Second\ncopy"
f: "Test\nrestore"
a -> b
b -> c
c -> d
d -> e
e -> f
```

!!! note "What was checked"
    The facts come from Veeam's guides, release notes and API list, read in December 2026. **Nothing was run on a real Veeam server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** administrator of the new server, and a vCenter account with [these rights](https://helpcenter.veeam.com/docs/vbr/userguide/required_permissions.html)
- **Changes:** nothing on the machines that you protect. During a backup, vSphere makes a snapshot of each VM
- **Names:** replace anything in `<angle_brackets>`, and `vbr.example.com`, with your own values
- **Have ready:** a fixed IP address, names in DNS (both directions), a time server, and the license file

!!! tip "Video"
    [:fontawesome-brands-youtube: Veeam Software Appliance v13: install and configure](https://www.youtube.com/watch?v=SEWrFKeIbCQ)

## 1. Appliance or Windows?

| | Veeam Software Appliance | Your own Windows server |
|---|---|---|
| Operating system | Linux, made and updated by Veeam | You install, protect and update it |
| Other programs | Not allowed | Possible, but don't |
| Runs twice (*high availability*) | Yes, with a second appliance | No such cluster. Restore the configuration backup |
| Good for | **Most new sites** | Features that the appliance doesn't have |

Before you choose, read the [limits of the appliance](https://helpcenter.veeam.com/docs/vbr/userguide/deployment_linux_byb.html). For example, it can't use accounts of a trusted domain, and you can't back it up with Veeam itself. You can move from Windows to the appliance later. **There's no tool for the way back.**

**Size:** 8 cores and 16 GB of memory at least. See [Design Standards](../architecture/design-standards/index.md#size).

## 2a. Install the Appliance

1. Download the ISO or OVA from [Veeam](https://www.veeam.com/downloads.html), and **compare the checksum**
2. Start an **empty** machine from it. All its disks are wiped. It needs two disks of at least 240 GB
3. Choose **Veeam Backup & Replication**, then **Install**. The machine restarts
4. Open the address on the screen, and do the first setup: name, network, time server
5. Set a password for `veeamadmin`: 15 characters or more. Set up MFA
6. Set a password for the **security officer** `veeamso`. **Give it to another person**

!!! warning "Don't skip the security officer"
    You can't add this account later. You'd have to install the appliance again.

## 2b. Install on Windows

1. Use a fresh Windows Server 2019, 2022 or 2025, with all updates, **not** in the production domain
2. Mount the ISO, start `Setup.exe`, and choose **Install Veeam Backup & Replication**
3. Load the license. Without one, you get the free Community Edition
4. Keep the defaults: database **PostgreSQL** on the same server, services under **LocalSystem**
5. Restart if the installer asks for it. Then install the newest update with the **Veeam Updater**

## 3. First Settings

Do these before the first job:

- [ ] [MFA and single users](../security/authentication/index.md)
- [ ] Mail: main menu > **Options** > **E-mail Settings**. Send a test mail
- [ ] [Configuration backup](../operations/backup-restore/index.md#the-backup-server-itself): encrypted, on **another** server
- [ ] Encryption password in your password store

## 4. Add vCenter

1. **Backup Infrastructure > Managed Servers > Add Server > VMware vSphere**
2. Enter the full name of the vCenter, and the account for Veeam
3. **Compare the certificate fingerprint** with the one in vCenter. Then accept it

Veeam 13 needs vCenter and ESXi **7.0 or later**.

## 5. Add a Proxy

The backup server is already a proxy. For more than a small site, add your own.

1. **Backup Infrastructure > Backup Proxies > Add Proxy**
2. Choose the server. The easiest is a new machine from the **Veeam Infrastructure Appliance** ISO
3. Leave the transport mode at **Automatic**, and the number of tasks at the suggested value

## 6. Add a Repository

1. **Backup Infrastructure > Backup Repositories > Add Repository**
2. Choose the type. Best is a [hardened repository](../architecture/design-standards/index.md#hardened-repository)
3. Set how many days backups are locked

!!! danger "Direct SAN proxies"
    If a proxy sees the VMware disks in Windows Disk Management, **never initialize them**. That destroys the datastore.

## 7. First Job

1. **Home > Backup Job > Virtual machine > VMware vSphere**
2. Choose **one** test VM first
3. Repository and retention: 14 days is a good start
4. **Guest processing:** turn on application-aware processing for databases and domain controllers. Click **Test Now** to check the account
5. **Schedule:** daily at night. Keep the 3 retries
6. Start it. It should end with **Success**

Now change the job to a **tag** or a folder, so that new machines are included.

## 8. Second Copy

Make a **backup copy job** to another place, or a scale-out repository with a capacity tier in *copy* mode. If the target is immutable, the copy job needs GFS retention.

## 9. Test

1. Restore **one file** from the test VM
2. Start the test VM with [Instant Recovery](../operations/backup-restore/index.md#instant-recovery), **without the network**
3. Do the same from the **second copy**
4. Write down how long it took

## Finished When

- [ ] A file and a whole machine were restored, from both copies
- [ ] A failed job sends a mail to a person who reads it
- [ ] The configuration backup ran, and its password is in the password store
- [ ] The [hardening checklist](../security/hardening/index.md#checklist) is done
- [ ] Names, addresses and accounts are written down **outside** the machines that Veeam protects

## See also

- [Morning Health Check](../operations/morning-health-check/index.md)
- [Backup and Restore](../operations/backup-restore/index.md)
