---
tags:
  - netbackup
  - deployment
description: "Install NetBackup 11.3: primary server, media server, MSDP storage, client, first policy, first restore and catalog protection."
---
# NetBackup — Deploy

<div class="kb-summary">
From an empty server to the first tested restore.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: down
a: "1. Plan"
b: "2. Primary server"
c: "3. Media server\nand storage"
d: "4. Client"
e: "5. First backup\nand restore"
f: "6. Protect the catalog"
a -> b -> c -> d -> e -> f
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** root or a Windows administrator on each server, and a Cohesity account for the download
- **Changes:** **this installs software and starts services.** Use new servers, or agree on a change window
- **Names:** replace anything in `<angle_brackets>`, and `primary.example.com`, with your own values
- **Paths:** commands are for Linux. On Windows, `/usr/openv/netbackup/bin/` is `install_path\NetBackup\bin\`

## 1. Plan

- [ ] Your operating systems are in the [compatibility lists](https://support.cohesity.com/s/article/article-100040093)
- [ ] The [server sizes](../architecture/design-standards/index.md#sizes) are right
- [ ] Each server has a full DNS name that works **forwards and backwards**
- [ ] All servers have the same time (NTP)
- [ ] The [ports](../architecture/ports.md) are open
- [ ] You have the license file. The evaluation license stops all services after 60 days
- [ ] Antivirus leaves the NetBackup folders alone

**Choose the name of the primary server with care.** You can't simply change it later.

## 2. Install the Primary Server

Download NetBackup from [my.cohesity.com](https://my.cohesity.com/). Check the checksum that the site shows.

**Linux:** first make the accounts. One runs the web server, and one runs the services. Neither is an administrator:

```bash
groupadd nbwebgrp
useradd -g nbwebgrp -c 'NetBackup Web Services account' -d /usr/openv/wmc nbwebsvc
useradd -c 'NetBackup Services account' -d /usr/openv/ nbsvc
usermod -a -G nbwebgrp nbsvc
```

`nbsvc` is an example name. See [web server account](https://docs.cohesity.com/docs/netbackup/11.3/27801100-174078332-0/v124311418-174078332) and [service user](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v149824635-174078201).

Then, as root in the folder with the files:

```bash
./install
```

1. Read and accept the terms. The installer then checks the server. **Fix what it reports, then start again**
2. Answer that this host is a primary server
3. Answer **No** to disaster recovery. That's only for rebuilding a lost server
4. Give the license file and the full DNS name
5. Give the service user that you made above. If you choose `root` instead, the database needs its own user

**Windows:** start the installer as administrator, and choose the primary server.

The result is in `/usr/openv/pack/install.history`. More: [install the primary server](https://docs.cohesity.com/docs/netbackup/11.3/27801100-174078332-0/v13834345-174078332). Without questions: [silent installation](https://docs.cohesity.com/docs/netbackup/11.3/27801100-174078332-0/v136704386-174078332).

**Check it:**

```bash
/usr/openv/netbackup/bin/bpps -x
```

Then open `https://primary.example.com/webui/login`, and sign in as `root` or as the Windows administrator. See [First sign-in](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v132544019-173916263).

**Do these three things now:**

1. **Security > RBAC:** give your backup team a role. Don't share the root account
2. **Settings > Global security:** turn on multifactor authentication
3. Set the passphrase for disaster recovery, see [step 6](#6-protect-the-catalog)

## 3. Media Server and Storage

**Add the server:**

1. On the primary, open **Hosts > Host properties**, choose the primary server, **Edit primary server > Servers > Media servers > Add**. Enter the full name
2. Tell the device database about it. Set `<version>` to its NetBackup version:

```bash
/usr/openv/netbackup/bin/admincmd/nbemmcmd -addhost -machinename <media_server> \
  -machinetype media -masterserver primary.example.com \
  -netbackupversion <version> -operatingsystem linux
```

3. If your security level asks for it, make a token: **Security > Tokens > Add**
4. On the new server, run `./install`. Say that it's a media server. Compare the **CA fingerprint** with the one on the primary (**Security > Certificates > Certificate Authority**). Enter the token

More: [Add a media server](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v12945346-173916263) and [install it](https://docs.cohesity.com/docs/netbackup/11.3/27801100-174078332-0/id-SF890399007-174078332).

**Add deduplication storage (MSDP):**

1. **Storage > Disk storage > Storage servers > Add > Media Server Deduplication Pool**
2. Choose the media server, and give the storage path. Use an own disk for it
3. Turn on encryption. If you want to use KMS keys, [set up KMS first](../security/encryption/index.md)
4. At the end, choose **Create disk pool**, and then **Create storage unit**
5. Set a limit for **Maximum concurrent jobs**. Start low, and raise it

More: [MSDP storage server](https://docs.cohesity.com/docs/netbackup/11.3/25074086-173135000-0/v140867724-173135000) and [storage units](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v140872207-173916263).

## 4. Install a Client

**Linux or UNIX,** in the folder with the client files:

```bash
./install
```

**Windows:** start the installer, and choose the client. For many machines, use your software distribution, or [VxUpdate](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v132503706-173916263) for later updates.

VMware machines that you back up through vCenter need no client. See [Integrations](../architecture/integrations/index.md#vmware).

**Check it.** On the client:

```bash
/usr/openv/netbackup/bin/nbcertcmd -listCertDetails
```

On the primary:

```bash
/usr/openv/netbackup/bin/admincmd/bptestbpcd -client <client> -verbose
```

No certificate? See [Authentication](../security/authentication/index.md#certificates-between-hosts).

## 5. First Backup and Restore

1. **Protection > Policies > Add**
2. Give a name. Choose the type: **Standard** for Linux, **MS-Windows** for Windows
3. Choose your storage unit
4. **Schedules:** add a full backup each week, and a differential one each day. Set the keep time and the start window
5. **Clients:** add the test client
6. **Backup selections:** add a small folder first
7. **Create**
8. Select the policy, and choose **Manual backup**
9. Watch the job in **Activity monitor**. **You should see** status 0

**Now restore it.** A backup that you never restored is only a hope:

1. **Recovery > Regular recovery > Start recovery**
2. Choose the client, the policy type and one file
3. Restore to a **different folder**. Leave *Allow overwrite* off
4. Compare the file with the original

## 6. Protect the Catalog

1. Set the passphrase: **Settings > Global security > Disaster recovery**. **Without it, catalog backups fail.** Store it outside NetBackup, for example in the safe of your password tool
2. **Protection > Policies > Add**, type **NBU-Catalog**
3. Choose storage that isn't on the primary server
4. **Schedules:** one full backup each day
5. **Disaster recovery:** enter a folder on a **network share**, and an email address of your team
6. Create the policy, and start it by hand
7. Look into the folder. There's a recovery file and a package with the ending `.drpkg`

**Test the passphrase:**

```bash
/usr/openv/netbackup/bin/admincmd/nbhostidentity -testpassphrase -infile <path_to_file.drpkg>
```

!!! danger "Keys aren't in the catalog backup"
    If you use NetBackup's own key server (KMS), its keys are **not** part of the catalog backup by default. Without the keys, encrypted backups can't be read. See [Encryption](../security/encryption/index.md#dont-lose-the-keys).

More: [Configuring catalog backups](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v159503377-173916263).

## Done When

- [ ] A backup ended with status 0, and you restored a file from it
- [ ] The catalog backup works, and its files are on a share
- [ ] Two people know where the passphrase is
- [ ] Nobody works with `root` in the web UI
- [ ] [Daily checks](../operations/health-checks/index.md) are set up

## See also

- [Design Standards](../architecture/design-standards/index.md)
- [Backup and Restore](../operations/backup-restore/index.md)
- [Hardening](../security/hardening/index.md)
