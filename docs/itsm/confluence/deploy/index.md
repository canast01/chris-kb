---
tags:
  - confluence
  - deployment
description: "Install Confluence Data Center: requirements, PostgreSQL with UTF-8, installer, setup wizard, HTTPS with nginx, and a cluster."
---
# Confluence — Initial Deployment

<div class="kb-summary">
Install Confluence Data Center step by step, from an empty server to a cluster.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: right
a: "Check\nrequirements"
b: "Database"
c: "Install"
d: "Setup\nwizard"
e: "HTTPS"
f: "Cluster"
a -> b
b -> c
c -> d
d -> e
e -> f
```

!!! note "What was checked"
    The facts come from Atlassian's documentation and published API lists, read in December 2026. **Nothing was run on a real Confluence server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** root on the server, and an administrator of PostgreSQL
- **Changes:** a new server and a new database. Existing systems stay as they are
- **Names:** replace anything in `<angle_brackets>`, and `confluence.example.com`, with your own values

!!! warning "New customers can't buy Data Center"
    Atlassian stopped selling it to new customers on March 30, 2026. It ends on March 28, 2029. If you start today, look at Cloud first.

## 1. Check the Requirements

For Confluence 11.1. Other versions differ: open [Supported Platforms](https://confluence.atlassian.com/doc/supported-platforms-207488198.html), and choose your version at the top.

| Part | Need |
|---|---|
| System | Most Linux distributions, or Windows Server. Not Alpine 3.5 or older, and not Windows Nano |
| Database | PostgreSQL 17, MySQL 8.4 or 9.7, SQL Server 2022 or 2025, Oracle 26ai. **Not** MariaDB or Percona |
| Java | 25. The installer brings it |
| Memory | At least 10 GB for each node in a cluster |
| Disk | Local disk for the program and the home folder. No NFS |

Confluence 11 no longer supports PostgreSQL 16 or Java 21.

## 2. Create the Database

On the PostgreSQL server:

```bash
sudo -u postgres createuser --pwprompt confluence
sudo -u postgres psql -c "CREATE DATABASE confluence OWNER confluence ENCODING 'UTF8' LC_COLLATE 'en_US.utf8' LC_CTYPE 'en_US.utf8' TEMPLATE template0;"
```

The first command asks for a password, so it's not in your command history.

!!! danger "Don't use the collation C"
    The old page did. Atlassian says that it causes problems with Confluence. Use a UTF-8 one, such as `en_US.utf8`. (Jira is different: it wants `C`.)

Allow only the Confluence servers in `pg_hba.conf`:

```text
hostssl  confluence  confluence  <confluence_ip>/32  scram-sha-256
```

Check it:

```bash
psql -h <database> -U confluence -d confluence -c "SHOW server_encoding;" -c "SELECT datcollate FROM pg_database WHERE datname = 'confluence';"
```

You must see `UTF8` and `en_US.utf8`. Source: [PostgreSQL setup](https://confluence.atlassian.com/doc/database-setup-for-postgresql-173244522.html).

## 3. Install

Download the installer from [Atlassian](https://www.atlassian.com/software/confluence/download-archives), and compare its checksum with the one on that page. Take the newest bug fix version. See [Release Notes](../release-notes.md#security-fixes).

```bash
sha256sum atlassian-confluence-<version>-x64.bin
chmod u+x atlassian-confluence-<version>-x64.bin
sudo ./atlassian-confluence-<version>-x64.bin
```

- Choose **custom install** to see each folder and port
- Choose **Install as a service**. The installer makes a user for it. Confluence must never run as root
- If the installer asks for fonts, install the package `fontconfig` with at least one font

Start, stop and check:

```bash
sudo /etc/init.d/confluence start
curl -s http://localhost:8090/status
```

## 4. Setup Wizard

!!! warning "Finish the wizard at once"
    Until you finish, anyone who reaches port 8090 can become the administrator. Keep the port closed to others. Turn off the load balancer's health check until the wizard is done.

Open `http://<server>:8090`:

1. Enter the license
2. Choose **My own database**, then PostgreSQL. Use **By connection string** if you want TLS: `jdbc:postgresql://<database>:5432/confluence?sslmode=require`
3. Choose an empty site
4. Choose where people are managed. You can add a directory later
5. Create the first administrator, with a long password that you keep in the vault

## 5. HTTPS

People must never use port 8090 directly. Put nginx in front.

In `<install>/conf/server.xml`, turn off the default connector, and turn on the one under *HTTPS - Proxying Confluence via Apache or Nginx over HTTPS*. Change only `proxyName`:

```xml
<Connector port="8090" connectionTimeout="20000" redirectPort="8443"
           maxThreads="48" minSpareThreads="10"
           enableLookups="false" acceptCount="10" debug="0" URIEncoding="UTF-8"
           protocol="org.apache.coyote.http11.Http11NioProtocol"
           scheme="https" secure="true" proxyName="confluence.example.com" proxyPort="443"/>
```

Take the nginx settings from [Encryption](../security/encryption/index.md#https-for-people), and check them:

```bash
sudo nginx -t && sudo systemctl reload nginx
```

Then restart Confluence. Set **General Configuration > Server Base URL** to `https://confluence.example.com`. More: [Atlassian's nginx guide](https://confluence.atlassian.com/doc/running-confluence-behind-nginx-with-ssl-858772080.html).

## 6. Make It a Cluster

First back up the database, the home folder and the program folder. Try it on a test system.

1. Turn on clustering in **General Configuration > Clustering**. Then stop Confluence
2. Create the shared home. All nodes must reach it by the same path, and it must not be inside the local home
3. Copy everything from `<local_home>/shared-home/` to it. Keep the original until the cluster works
4. Move `<local_home>/attachments/` to `<shared_home>/attachments/`
5. Start Confluence. The wizard asks for a cluster name, the shared home, the network card, and how nodes find each other. **TCP/IP** with a list of addresses is the easiest to check
6. Wait until it's finished. **Don't restart it during this step**
7. Stop node 1. Copy the program folder **and** the local home to node 2
8. Start node 1, and wait until it works. Only then start node 2

!!! danger "Always one node at a time"
    If you start two nodes together, or if port 5801 is closed between them, Confluence can stop itself.

Load balancer: session affinity on, WebSockets on, health check `/status`.

Source: [cluster setup](https://confluence.atlassian.com/doc/set-up-a-confluence-data-center-cluster-982322030.html).

## Verify

- **General Configuration > Clustering** shows all nodes
- Create a page through the load balancer. Open it on another node, and search for it there
- Two people can edit one page at the same time
- **Troubleshooting and support tools > Instance health** has no red line
- A [backup](../operations/backup-restore/index.md) works, **and a test restore too**

## See also

- [Ports](../architecture/ports.md)
- [Hardening](../security/hardening/index.md)
- [Install and Upgrade](../operations/install-upgrade/index.md)
