---
tags:
  - operations
  - security
description: "How long to keep logs, and how to set it in Splunk, Elasticsearch, Graylog and Linux, with an archive."
---
# Log Retention

<div class="kb-summary">
How long to keep logs, how to set it in common log servers, and how to check that nothing is missing.

*Applies to: Splunk, Elasticsearch, Graylog, Linux and Amazon S3*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24

a: "Servers and devices"
b: "Central log server:\nsearch and alarms"
c: "Archive:\ncheap and protected"
d: "Delete when the\ntime is over"
a -> b -> c -> d
```

## Before you begin

- **Access:** administrator on the log server
- **Rules:** ask your legal or compliance team how long you **must** keep logs, and how long you **may**
- **Careful:** a shorter time deletes old logs at once, for good. Is there an investigation? Then change nothing

## How Long?

| Logs | A fair start |
|---|---|
| Logins, changes of rights, firewall, VPN | 12 months, the last 3 ready to search |
| Systems and applications | 30 to 90 days |
| Debug logs | 7 days |

[PCI DSS](../../compliance-standards/index.md) asks for exactly this: 12 months, with 3 ready to use. The GDPR gives no number. It says to keep personal data only as long as you need it, and logs often contain names and addresses.

Attackers are often inside for months before someone notices. Short logs then can't show how they came in.

## Set It

=== "Splunk"

    In `indexes.conf`, for each index:

    ```text
    [security]
    homePath   = $SPLUNK_DB/security/db
    coldPath   = $SPLUNK_DB/security/colddb
    thawedPath = $SPLUNK_DB/security/thaweddb
    frozenTimePeriodInSecs = 31536000
    maxTotalDataSizeMB = 500000
    coldToFrozenDir = /archive/splunk/security
    ```

    - Whichever limit comes **first** wins. If the size is too small, logs go earlier than you think
    - Without `coldToFrozenDir`, Splunk **deletes** old logs

=== "Elasticsearch"

    ```text
    PUT _ilm/policy/logs-security
    {
      "policy": {
        "phases": {
          "hot":    { "actions": { "rollover": { "max_age": "30d", "max_primary_shard_size": "50gb" } } },
          "delete": { "min_age": "365d", "actions": { "delete": {} } }
        }
      }
    }
    ```

    - The policy does nothing until an **index template** uses it: `"index.lifecycle.name": "logs-security"`
    - The 365 days start at the rollover, not when the log was written
    - To check: `GET <index>/_ilm/explain`

=== "Graylog"

    *System → Indices →* your index set *→ Edit*. Set how long to keep messages. To keep some logs longer, make a second index set, and send the stream there.

=== "Linux"

    For the journal, in `/etc/systemd/journald.conf`:

    ```text
    [Journal]
    Storage=persistent
    SystemMaxUse=2G
    MaxRetentionSec=30day
    ```

    Then `systemctl restart systemd-journald`. To see the size: `journalctl --disk-usage`. For files, use `logrotate`, and test it with `logrotate -d /etc/logrotate.conf`.

## Archive

An attacker who gets in will try to delete the logs. So the archive must be somewhere they can't change it:

- **Its own account**, with other administrators
- **Protection against deletion**, such as S3 Object Lock
- **Encrypted**, and in a second place

```bash
month=$(date -d 'last month' +%Y%m)
file="logs-$(hostname -s)-$month.tar.gz"
tar -czf "/var/tmp/$file" -C /var/log/archive "$month"
sha256sum "/var/tmp/$file"
aws s3 cp "/var/tmp/$file" "s3://<bucket>/logs/$file"
aws s3 ls "s3://<bucket>/logs/$file"
```

Delete the local copy only after you have opened the one in the archive.

To delete old files there, use a lifecycle rule of the bucket, not a script.

## Verify

Once a month:

- [ ] **Search for a login from 11 months ago.** This is the only real proof
- [ ] Every system on your list sent something in the last 24 hours
- [ ] The archive job ran, and one file can be opened
- [ ] The log server's disk is less than 80% full
- [ ] The rules were checked in the last 12 months

## See also

- [Security Operations — Event Correlation](../event-correlation/index.md)
- [Security Monitoring](../../security-monitoring/index.md)
- [Data Retention Policy](../../data-protection/data-retention-policy/index.md)
