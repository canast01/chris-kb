---
tags:
  - netbackup
  - architecture
description: "Connect NetBackup to VMware, databases, cloud storage, tickets, SIEM and sign-in systems, with the REST API and an API key."
---
# NetBackup — Integrations

<div class="kb-summary">
What NetBackup connects to, and how to start.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: right
n: "NetBackup"
v: "vCenter"
s: "Cloud storage"
i: "Active Directory\nor SAML"
t: "Tickets\nand SIEM"
v -> n: "machines"
n -> s: "copies"
i -> n: "sign-in"
n -> t: "alerts"
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## VMware

1. Pick a **backup host**. Use the same version as the primary server. A host older than 10.5 doesn't work for adding a vCenter
2. Go to **Workloads > VMware > VMware servers > Add**
3. Enter the vCenter name **exactly as vCenter and DNS know it**
4. Save the sign-in data

**Add only the vCenter, not its ESXi hosts too.** With both, NetBackup can find each machine twice, and jobs fail. See [Add VMware servers](https://docs.cohesity.com/docs/netbackup/11.3/166027891-174067130-0/v130722420-174067130).

How the data travels ([all modes](https://docs.cohesity.com/docs/netbackup/11.3/166027891-174067130-0/v62458939-174067130)):

| Mode | Use it when | Encrypted |
|---|---|---|
| SAN | The backup host sees the same Fibre Channel or iSCSI storage | No |
| HotAdd | The backup host is itself a virtual machine | |
| NBD | Only the network is left | No |
| NBDSSL | The same, but encrypted | Yes |

NetBackup tries them in order, and takes the first that works for all disks. HotAdd needs the backup host and the machine in [the same VMware data center](https://docs.cohesity.com/docs/netbackup/11.3/166027891-174067130-0/v31193831-174067130).

**What isn't in a VMware backup:** independent disks, and iSCSI drives that the machine connects itself. The job still ends well. See [notes and limits](https://docs.cohesity.com/docs/netbackup/11.3/166027891-174067130-0/v19545451-174067130).

## Databases

SQL Server, Oracle, PostgreSQL, SAP HANA and others have their own policy types and guides. Plan them with the owner of the database. **Only one tool should back up the transaction logs.** Two tools break each other's chain.

## Sign-in

- **Active Directory or LDAP:** add the domain with the `vssat` command or the API. Then give groups a role. See [Add domains](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v134302600-173916263)
- **SAML:** works for the web UI. For scripts, use another account: Cohesity's guides don't agree on whether SAML users can use API keys. See [single sign-on](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v141689691-174078201)

See [Authentication](../../security/authentication/index.md).

## Tickets and Alerts

NetBackup can send an email to ServiceNow, Remedy or HP Service Manager when a job fails with certain codes. See [codes that send alerts](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v132377855-173916263).

**Alert on these at least:** a failed catalog backup, a disk pool that is full or down, a changed policy, and expired images.

## SIEM

Send the audit records to your SIEM. Look for sign-ins that failed, deleted policies, shorter keep times, and changes to roles. See [Access Control](../../security/access-control/index.md#who-did-what).

## REST API

Everything new works with the API. Your own server has the full list: `https://primary.example.com/api-docs/index.html`.

- Make an API key for a user that has **only the rights the script needs**
- Send it in the `Authorization` header
- Name the version in the `Accept` header. For 11.3 it's `14.0`

```bash title="Read the last ten jobs"
curl -sS --config ~/.nbu-curl \
  -H 'Accept: application/vnd.netbackup+json;version=14.0' \
  https://primary.example.com/netbackup/admin/jobs
```

The file `~/.nbu-curl` holds one line, so that the key isn't visible in the process list: `header = "Authorization: <api_key>"`. Protect it with `chmod 600`.

If curl doesn't trust the certificate, add `--cacert <ca_file>`. **Never use `-k`.** Ready scripts: [Scripts](../../operations/scripts/index.md).

## OpsCenter

Cohesity's follow-up product for OpsCenter is **IT Analytics**. The installer of the primary server can add its [data collector](https://docs.cohesity.com/docs/netbackup/11.3/27801100-174078332-0/v162244596-174078332). For daily work in one domain, the web UI is enough.

## See also

- [Ports](../ports.md)
- [Authentication](../../security/authentication/index.md)
- [Scripts](../../operations/scripts/index.md)
