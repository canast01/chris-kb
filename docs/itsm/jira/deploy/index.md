---
tags:
  - jira
  - deployment
search:
  boost: 1.5
description: "Install Jira Data Center: check requirements, prepare PostgreSQL, install, run the setup wizard, add HTTPS and build a cluster."
---
# Jira — Initial Deployment

<div class="kb-summary">
Install Jira Data Center step by step, from an empty server to a cluster.

*Applies to: Jira Data Center 10.3 LTS, 11.3 LTS and 12.0 · Jira Cloud where a section says so*
</div>

```d2
direction: right
a: "Check\nrequirements"
b: "Database"
c: "Install Jira"
d: "Setup wizard"
e: "HTTPS and\nsign-in"
f: "More nodes"
g: "Test the\nbackup"
a -> b
b -> c
c -> d
d -> e
e -> f
f -> g
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Jira server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

!!! warning "Is Data Center the right choice?"
    New customers can't buy it since March 30, 2026. For everyone else it **ends on March 28, 2029**. Plan the move to Cloud before you build something new. See [Atlassian's dates](https://www.atlassian.com/licensing/data-center-end-of-life).

## Before you begin

- **Access:** root on the servers, admin on the database, and a Data Center license
- **Changes:** a new installation. Do this on new servers, not on one that already runs Jira
- **Names:** replace anything in `<angle_brackets>`, and `jira.example.com`, with your own values

## Requirements

| | Jira 11.3 (LTS) | Jira 12.0 |
|---|---|---|
| Java | 21 only | 25 only |
| PostgreSQL | 16 (ends soon), 17 | 17 |
| MySQL | 8.4 | 8.4, 9.7 |
| SQL Server | See the link | 2022, 2025 |
| OpenSearch, if you use it | 2.19 | 3.5 |

- Look at [Supported platforms](https://confluence.atlassian.com/adminjiraserver/supported-platforms-938846830.html), and choose **your** version at the top
- **Which version?** 11.3 is the Long Term Support version. Take the newest 11.3. See [Release Notes](../release-notes.md#security-fixes)
- Processor: x86, 64 bit. Memory: 8 GB or more. Disk: fast and local
- The installer brings its own Java. MariaDB, Percona and SQL Server Express don't work

## 1. Create the Database

```bash
sudo -u postgres createuser --pwprompt jira
sudo -u postgres createdb --owner=jira --encoding=UTF8 --lc-collate=C --lc-ctype=C --template=template0 jiradb
```

The first command asks for the new password, so it isn't saved in your history. If PostgreSQL says that a name **already exists**, stop. Find out who uses it. Don't delete it.

Allow only the Jira servers to connect, in `pg_hba.conf`. See [Atlassian's PostgreSQL guide](https://confluence.atlassian.com/adminjiraserver/connecting-jira-applications-to-postgresql-938846851.html).

## 2. Install Jira

Download the installer from [Atlassian](https://www.atlassian.com/software/jira/update), and compare its checksum if the page shows one.

```bash
chmod a+x atlassian-jira-software-<version>-x64.bin
sudo ./atlassian-jira-software-<version>-x64.bin
```

Choose **Custom Install**. It asks for:

| Question | Usual answer |
|---|---|
| Installation folder | `/opt/atlassian/jira` |
| Home folder | `/var/atlassian/application-data/jira` |
| Ports | 8080 and 8005 |
| Install as a service | Yes |

!!! warning "The installer can't upgrade Jira 10 or later"
    From Jira 10, Atlassian supports only the [manual upgrade](../operations/install-upgrade/index.md).

Then allow more open files. Add this line to `<install>/bin/setenv.sh`:

```bash
ulimit -n 16384
```

## 3. Run the Setup Wizard

Jira isn't protected yet. **Until the wizard is finished, let only your own computer reach port 8080.** Open `http://<server>:8080`.

1. **I'll set it up myself**
2. **My own database**: enter the data from step 1, and select **Test connection**
3. **Mode:** *Private*. *Public* lets anyone create an account
4. **Base URL:** the address that people will use, with `https://`. There can be only one
5. Enter the license
6. Create the admin. Don't call it `admin`. Save the password in your password manager

## 4. Add HTTPS

Put a proxy or load balancer with a certificate in front. Then tell Jira about it, in `<install>/conf/server.xml`:

```xml
<Connector port="8080" maxParameterCount="10000"
           proxyName="jira.example.com" proxyPort="443" scheme="https" secure="true" />
```

This shows only the parts to add. **Keep the other settings of the line.** Restart Jira, then close port 8080 for everyone but the proxy. More: [Encryption](../security/encryption/index.md).

## 5. Set Up the Rest

| What | Where |
|---|---|
| Directory | [Integrations](../architecture/integrations/index.md#directory-ldap) |
| Single sign-on | [Authentication](../security/authentication/index.md#single-sign-on) |
| Mail | **System > Outgoing Mail**, then send a test mail |
| Memory | `JVM_MINIMUM_MEMORY` and `JVM_MAXIMUM_MEMORY` in `setenv.sh`. Set both to the same value |
| Safe settings | [Hardening](../security/hardening/index.md) |
| Backup | [Backup and Restore](../operations/backup-restore/index.md) |

Install only the apps you need. Each one can slow Jira down and make upgrades harder.

## 6. Build a Cluster

Skip this for one node. You need a load balancer with sticky sessions **and WebSockets**, and a shared folder.

1. Create the shared folder. All nodes must reach it by the same path. It must **not** be inside the local home
2. Stop Jira. Copy these from the local home to the shared folder: `data`, `plugins`, `logos`, `import`, `export`, `caches`, `keys`, `secrets-config.yaml`, `secured`
3. Create `cluster.properties` in the local home. See [How It Works](../architecture/how-it-works/index.md#local-home-and-shared-home)
4. Open ports 40001 and 40011 between the nodes, and **only** there
5. Start Jira, and add the node to the load balancer
6. Install the **same version** on the next node. Copy `dbconfig.xml`, `cluster.properties`, `server.xml` and `setenv.sh` to it. Change `jira.node.id`. Then start it

The full steps are in [Atlassian's guide](https://confluence.atlassian.com/adminjiraserver/installing-jira-data-center-938846870.html).

## Verify

```bash
curl -s https://jira.example.com/status        # {"state":"RUNNING"}
```

- **System > Troubleshooting and support tools**: all checks are green
- **System > Clustering**: all nodes are ACTIVE
- Create a ticket with an attachment. Open it on the other node, and find it with search
- Sign in with a normal account, and check that it sees no admin menu
- Make a backup, and [restore it on a test server](../operations/backup-restore/index.md#test-the-backup). Do this **before** people start to work

## See also

- [Install and Upgrade](../operations/install-upgrade/index.md)
- [Ports](../architecture/ports.md)
- [Hardening](../security/hardening/index.md)
