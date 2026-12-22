---
tags:
  - confluence
  - troubleshooting
search:
  boost: 1.5
---
# Confluence — Common Issues

```bash
# Check heap size in setenv.sh
grep -E "(Xmx|Xms)" /opt/atlassian/confluence/bin/setenv.sh

# Look for OOM events in logs
grep "OutOfMemoryError" /var/atlassian/application-data/confluence/logs/atlassian-confluence.log | tail -10

# Identify heap dump files
ls -lh /var/atlassian/application-data/confluence/dumps/*.hprof 2>/dev/null

# Live heap usage via JMX (requires jconsole or jstat)
CONF_PID=$(pgrep -f confluence | head -1)
jstat -gcutil "$CONF_PID" 5000 5   # 5 samples, 5-second interval
# "O" column = Old generation %. Alert if > 90% consistently
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `jstat: command not found` | Ensure the JDK (not just the JRE) is installed, since `jstat` ships only with the JDK; Confluence's bundled JRE does not include it. |

```bash
# 1. Run VACUUM ANALYZE on the Confluence database
psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" \
  -c "VACUUM ANALYZE;"

# 2. Rebuild the search index (reduces DB fallback queries)
# Admin > General Configuration > Content Indexing > Rebuild

# 3. Disable profiling macro or limit results in Jira Issues macros
# Edit affected pages: reduce JQL result counts, add caching

# 4. Enable macro performance warnings
# Admin > General Configuration > Logging > 
#   com.atlassian.confluence.macro = WARN
```

```bash
# Check index errors
grep -E "(IndexException|LuceneIndex|index corrupt|Lucene)" \
  /var/atlassian/application-data/confluence/logs/atlassian-confluence.log | tail -20

# Check index directory size and modification time
ls -lh /mnt/confluence-shared/index/

# Check available disk space
df -h /mnt/confluence-shared
```

```bash
# Option A: Partial re-index (faster; recovers without full rebuild)
# Admin > General Configuration > Content Indexing > Re-index

# Option B: Full index rebuild (use when corruption suspected)
# 1. Stop Confluence (or put in maintenance mode)
# 2. Rename or delete the corrupt index:
mv /mnt/confluence-shared/index /mnt/confluence-shared/index_corrupt_$(date +%Y%m%d)
# 3. Start Confluence — it will auto-detect missing index and start rebuild
# 4. Monitor: Admin > Content Indexing
# Note: Confluence is usable but search is degraded during rebuild

# Check rebuild progress via REST
curl -s -H "Authorization: Bearer $CF_TOKEN" \
  "${CF_URL}/rest/api/search/index" | jq '{status, progress}'
```

```bash
# Enable LDAP debug logging
# Admin > Logging and Profiling:
#   com.atlassian.confluence.user.crowd = DEBUG
#   com.atlassian.crowd = DEBUG

# Test LDAP connectivity from the Confluence server
ldapsearch -H ldaps://dc01.example.com:636 \
  -D "CN=svc-confluence,OU=Services,DC=example,DC=com" \
  -w "<password>" \
  -b "DC=example,DC=com" \
  "(sAMAccountName=testuser)" \
  cn mail sAMAccountName

# Check the directory sync log
grep "CrowdException\|LDAPException\|directory.*error" \
  /var/atlassian/application-data/confluence/logs/atlassian-confluence.log | tail -20
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `ldapsearch: error code 49 "80090308: LdapErr: DSID-0C090446, comment: AcceptSecurityContext error, data 52e, v3839"` | Verify the service account password is correct and the account is not locked in Active Directory. |
    | `ldapsearch: error code 1 "Operations error"` | Confirm the LDAP server hostname resolves correctly and port 636 is open from the Confluence server (test with `nc -zv dc01.example.com 636`). |
    | `LDAPException: Referral limit exceeded` | Increase the referral limit in Confluence LDAP configuration or simplify the search base to avoid excessive referral chasing across domain controllers. |

```bash
# 1. Update bind account password in Confluence:
# Admin > User Management > User Directories > [Directory] > Edit
# Update the "Password" field with the new service account password

# 2. Test connection using the "Test Connection" button in the directory config

# 3. Trigger manual sync:
# Admin > User Directories > [Directory] > Synchronise

# 4. If nested groups cause issues — flatten or enable nested group support:
# Admin > User Directories > [Directory] > Enable nested groups

# 5. Verify LDAP TLS cert if using ldaps://
openssl s_client -connect dc01.example.com:636 -showcerts 2>/dev/null \
  | openssl x509 -noout -dates
```

```bash
# Find plugin errors in the log
grep -E "(PluginException|BundleException|OSGi)" \
  /var/atlassian/application-data/confluence/logs/atlassian-confluence.log | tail -20

# Identify which macros are on a broken page:
# - View page source → search for "ac:name" attributes

# Check plugin state via REST
curl -s -H "Authorization: Bearer $CF_TOKEN" \
  "${CF_URL}/rest/api/plugins/1.0/plugins/com.example.problematic-plugin" \
  | jq '{key, version, enabled, state}'
```

```bash
# Disable the conflicting plugin via REST
curl -s -X PUT \
  -H "Authorization: Bearer $CF_TOKEN" \
  -H "Content-Type: application/vnd.atl.plugins+json" \
  "${CF_URL}/rest/api/plugins/1.0/plugins/com.example.problematic-plugin/enabled" \
  -d '{"enabled": false}'

# Stop Confluence on ALL nodes before touching the plugin cache (run this on each one)
/opt/atlassian/confluence/bin/stop-confluence.sh

# Move the cache aside instead of deleting it. Check the path for your version first.
mv /mnt/confluence-shared/plugins-osgi-cache "/mnt/confluence-shared/plugins-osgi-cache.old.$(date +%s)"
/opt/atlassian/confluence/bin/start-confluence.sh

# Update plugin to latest compatible version via Admin > Manage Apps
```

```bash
# Check security log for failed auth events
tail -50 /var/atlassian/application-data/confluence/logs/atlassian-confluence-security.log

# Verify the admin account is in the internal directory (failsafe)
# Admin > User Management > Users > search for "admin" → check directory source

# Check for cookie/session issues in Tomcat config
grep -E "(sessionCookieName|sessionCookiePath|secure)" \
  /opt/atlassian/confluence/conf/server.xml
```

```bash
# Recover admin access with Atlassian's recovery mode. Don't edit password hashes in the database.
# https://confluence.atlassian.com/doc/restore-passwords-to-recover-admin-user-rights-158390.html
# 1. Stop Confluence, then add this to the JVM options (use a strong temporary password):
#      -Datlassian.recovery.password=<temporary-password>
# 2. Start Confluence and find the generated username in atlassian-confluence-security.log
#    (look for "Recovery admin username"). Sign in with it and the temporary password,
#    then fix the admin account by following the steps at the link above.
# 3. Stop Confluence, REMOVE the option, and start it again

# For reverse proxy login loops — ensure these headers are set:
# X-Forwarded-Proto: https
# X-Forwarded-Host: confluence.example.com
# And server.xml has: proxyName="confluence.example.com" proxyPort="443" scheme="https"
```

```text title="Expected output"
(no output: these are manual steps)
```

```bash
# Check NFS mount status
mount | grep confluence
df -h /mnt/confluence-shared

# Test write access to attachments directory
touch /mnt/confluence-shared/attachments/test_write_$(date +%s) && \
  echo "Write OK" || echo "Write FAILED"

# Check attachment size limit
curl -s -H "Authorization: Bearer $CF_TOKEN" \
  "${CF_URL}/rest/api/settings/attachmentSettings" | jq '.'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `mount | grep confluence: command not found` | Ensure you're running this on the Confluence server itself, not a client machine; if using a container, verify the NFS mount exists in the pod spec. |

```bash
# 1. Increase attachment size limit
# Admin > General Configuration > Further Configuration > Attachment Size

# Or via REST:
curl -s -X PUT -H "Authorization: Bearer $CF_TOKEN" \
  -H "Content-Type: application/json" \
  "${CF_URL}/rest/api/settings/attachmentSettings" \
  -d '{"attachmentSize": 209715200}'  # 200 MB in bytes

# 2. Fix nginx body size limit (nginx.conf or site config)
# client_max_body_size 250m;
# Then: nginx -s reload

# 3. Re-mount NFS if disconnected
umount /mnt/confluence-shared
mount -t nfs nfs-server:/confluence-shared /mnt/confluence-shared
```

```bash
# Current connection count vs maximum
psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" \
  -c "SELECT count(*) AS used,
             (SELECT setting::int FROM pg_settings WHERE name='max_connections') AS max_conn
      FROM pg_stat_activity;"

# Identify long-running queries
psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" \
  -c "SELECT pid, now() - query_start AS duration, state, query
      FROM pg_stat_activity
      WHERE state != 'idle'
      AND query_start < now() - interval '30 seconds'
      ORDER BY duration DESC;"
```

```bash
# 1. Kill long-running/stuck queries
psql -h "$DB_HOST" -U "$DB_USER" -d "$DB_NAME" \
  -c "SELECT pg_terminate_backend(pid)
      FROM pg_stat_activity
      WHERE state != 'idle'
      AND query_start < now() - interval '5 minutes';"

# 2. Increase connection pool in confluence.cfg.xml
# <property name="hibernate.c3p0.max_size">60</property>
# <property name="hibernate.c3p0.min_size">20</property>
# (requires restart)

# 3. Increase PostgreSQL max_connections (requires DB restart)
psql -h "$DB_HOST" -U postgres \
  -c "ALTER SYSTEM SET max_connections = 300;"
# Then restart PostgreSQL
```

```bash
# Check cluster membership on each node
curl -s -H "Authorization: Bearer $CF_TOKEN" \
  "https://confluence.example.com/rest/api/cluster/nodes" | jq '.nodes[].address'

# Test Hazelcast port reachability between nodes
nc -zv 10.0.1.12 5801 && echo "OK" || echo "BLOCKED"

# Check Hazelcast-specific logs
grep -E "(Hazelcast|ClusterService|MemberLeft|MemberJoined)" \
  /var/atlassian/application-data/confluence/logs/atlassian-confluence.log | tail -20
```

```bash
# 1. Confirm firewall rules allow TCP 5801 between all cluster node IPs
iptables -L -n | grep 5801

# 2. Recheck NFS mount on isolated node
mount | grep /mnt/confluence-shared
# Remount if stale:
umount -l /mnt/confluence-shared && mount /mnt/confluence-shared

# 3. Restart the isolated node after fixing connectivity
/opt/atlassian/confluence/bin/stop-confluence.sh
/opt/atlassian/confluence/bin/start-confluence.sh

# 4. After node rejoin, verify cluster in Admin > Clustering
# 5. Flush caches: Admin > Cache Management > Flush All Caches
```

```bash
# Check mail queue and error queue
curl -s -H "Authorization: Bearer $CF_TOKEN" \
  "${CF_URL}/rest/api/admin/mail/queue" | jq '.'

# Check logs for mail errors
grep -E "(MailException|SMTPException|JavaMailSender)" \
  /var/atlassian/application-data/confluence/logs/atlassian-confluence.log | tail -10

# Test SMTP from the server
python3 -c "
import smtplib
s = smtplib.SMTP('smtp.example.com', 587)
s.starttls()
s.login('user@example.com', 'password')
print('SMTP login OK')
s.quit()
"
```

```bash
# 1. Flush the error queue
# Admin > Mail > Mail Error Queue > Resend All

# 2. Restart mail queue if paused
curl -s -X DELETE -H "Authorization: Bearer $CF_TOKEN" \
  "${CF_URL}/rest/api/admin/mail/queue"  # Flushes queue

# 3. Update SMTP credentials
# Admin > General Configuration > Mail Servers > Edit

# 4. Send test email from admin UI
# Admin > General Configuration > Mail Servers > Send Test Email
```

```d2
direction: down

symptom: Identify Symptom {shape: diamond}
diagnostic_flow: "Diagnostic Flow" {shape: rectangle}
verify_resolution: "Verify resolution" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> diagnostic_flow: investigate
symptom -> verify_resolution: investigate
diagnostic_flow -> resolution
verify_resolution -> resolution
```

## Diagnostic Flow

!!! danger "Flowchart removed: don't use old copies"
    The flowchart that was here had lost some of its questions, labels or arrows, so it could send you down the wrong path. **Don't use saved or printed copies of it.** During an outage or recovery, contact your incident lead and the vendor before you change, restart, reset or delete anything.

---

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Gather first:** recent error message text, event timestamps, and affected object names
- **Scope:** confirm whether the issue affects a single object, host, cluster, or site
- **Escalation:** open a vendor support ticket before running any destructive step
- **Logging:** document each command and output — required if escalation is needed

---

---

## Verify resolution

- Confirm the original symptom no longer occurs
- Check logs for any residual errors related to the issue
- Monitor for 10–15 minutes to confirm the fix is stable

---

## See also

- [Confluence — Diagnostics](../diagnostics/)
- [Confluence — Escalation](../escalation/)
- [Confluence — Health Checks](../../operations/health-checks/)
