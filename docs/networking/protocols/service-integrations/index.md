---
tags:
  - networking
description: "Connect services with each other: what to write down, accounts and secrets, the order of checks, and quick tests for monitoring, directory and databases."
---
# Service Integrations

<div class="kb-summary">
Most systems depend on others: directory, DNS, time, email, monitoring, backup. Write down each connection, give it an account of its own, and test it after every change.

*Applies to: connections between infrastructure services*
</div>

```d2
direction: down

s: "Your service" {style.bold: true}
b: "It can't start without these" {
  dns: "DNS"
  ntp: "Time"
  ad: "Directory"
  db: "Database"
}
o: "It runs without these for some time" {
  mail: "Email"
  mon: "Monitoring"
  log: "Logs"
  bak: "Backup"
}

s -> b
s -> o
```

## What to write down

| Question | Example |
|---|---|
| From where to where? | `app01` to `db01`, TCP 5432 |
| Which account? | `svc-app-db`, only for this connection |
| Where is the password, and when does it change? | Vault, every 90 days |
| Which certificate, and until when? | `db01`, renewed automatically |
| What happens if it's down? | No orders. Priority 1 |
| Who is responsible on **both** sides? | Team names, not people |

## Accounts

- **One account for each connection.** Then you can change a password without breaking ten other things, and the log shows who it was.
- **Only the rights it needs.** Reading is enough for monitoring.
- **No personal accounts.** The connection stops when the person leaves.
- **Better without a password:** group managed service accounts (gMSA) in Windows, managed identities in Azure, and roles in AWS.

### Change a password without an outage

1. Create a **second** account or a second key.
2. Change the service, and check that it works.
3. See in the log that nobody uses the old one any more.
4. Turn off the old one. Delete it some days later.

## Order of checks

If a connection stops, go from the bottom to the top:

1. [Name](../dns/index.md): `getent hosts db01`
2. Port: `nc -vz db01 5432`
3. [Time](../ntp/validation/index.md): Kerberos and tokens need the right one
4. [Certificate](../tls/validation/index.md): valid, and trusted?
5. Account: locked, expired, or a new password?
6. Rights: sign-in works, but the action is refused

Ask first: **what has changed?** Often it's a password, a certificate, a firewall rule or an update on the **other** side.

## Quick tests

### Monitoring

```bash
# Prometheus: targets that can't be reached
curl -sS 'https://prometheus.example.com/api/v1/targets?state=active' \
  | jq -r '.data.activeTargets[] | select(.health!="up") | [.labels.job, .labels.instance, .lastError] | @tsv'

# Alertmanager: send a test alarm the whole way to the phone
amtool alert add TestAlarm severity=warning --annotation=summary="Test, please ignore" --alertmanager.url=https://alertmanager.example.com
```

### Directory

```bash
sssctl domain-status corp.example.com
getent passwd jsmith@corp.example.com
sudo wbinfo -t                  # only with Winbind: is the computer account valid?
```

```powershell
Test-ComputerSecureChannel
```

If a new group isn't visible, refresh only this user with `sudo sss_cache -u jsmith@corp.example.com`, and sign in again. Don't delete the whole cache: if the directory can't be reached, nobody can sign in after that.

### Databases

```bash
pg_isready -h db01 -p 5432                             # PostgreSQL
psql -h 127.0.0.1 -p 6432 -U pgbouncer pgbouncer -c 'SHOW POOLS;'   # PgBouncer: is cl_waiting above 0?
mysqladmin -h db01 -u svc_monitor -p ping              # MySQL, asks for the password
```

If `cl_waiting` stays above 0, clients are waiting for a connection. Look for slow queries before you raise the limit.

!!! warning "Change default passwords"
    ProxySQL, Grafana and many other programs start with `admin`/`admin`. Change it before you connect them to anything, and don't offer the administration port to the network.

## Restarting isn't the first step

A restart of the pooler, the directory service or the backup agent interrupts everybody who's connected, and running jobs. Save the log first, then find the reason. If you do restart it, tell the users.

## Sources

- [Prometheus: HTTP API](https://prometheus.io/docs/prometheus/latest/querying/api/)
- [PgBouncer: usage](https://www.pgbouncer.org/usage.html)
- [sss_cache(8)](https://man7.org/linux/man-pages/man8/sss_cache.8.html)
- [Microsoft: Group managed service accounts](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/group-managed-service-accounts/group-managed-service-accounts/group-managed-service-accounts-overview)

## See also

- [API connectivity](../api-connectivity/index.md)
- [Email relay](../email-relay/index.md)
- [LDAP](../ldap/index.md)
