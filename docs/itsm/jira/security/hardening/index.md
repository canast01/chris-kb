---
tags:
  - jira
  - security
---
# Jira — Hardening

```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
# Audit current Jira administrators
curl -u admin \
  "https://jira.corp.example.com/rest/api/2/group/member?groupname=jira-administrators&maxResults=100" \
  | jq -r '.values[] | "\(.displayName) - \(.emailAddress)"'

# Cloud: audit administrators
curl -u user@corp.example.com \
  "https://your-org.atlassian.net/rest/api/3/group/member?groupname=jira-administrators" \
  | jq -r '.values[] | "\(.displayName) - \(.emailAddress)"'
```

```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
# List all installed plugins
curl -u admin \
  "https://jira.corp.example.com/rest/plugins/1.0/" \
  | jq '.plugins[] | {key: .key, name: .name, version: .version, enabled: .enabled}'

# Identify plugins with vendor != Atlassian
curl -u admin \
  "https://jira.corp.example.com/rest/plugins/1.0/" \
  | jq '.plugins[] | select(.vendor.name != "Atlassian") | {name: .name, vendor: .vendor.name}'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
# Disable a plugin
curl -u admin \
  -X PUT \
  "https://jira.corp.example.com/rest/plugins/1.0/{plugin-key}-key/enabled" \
  -H "Content-Type: application/vnd.atl.plugins+json" \
  -d '{"enabled": false}'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
# Export audit log entries via API
curl -u admin \
  "https://jira.corp.example.com/rest/api/2/auditing/record?limit=1000" \
  | jq '.records[] | {created, summary, category, objectItem: .objectItem.name, author: .authorKey}'

# Filter by category
curl -u admin \
  "https://jira.corp.example.com/rest/api/2/auditing/record?category=USER_MANAGEMENT&limit=500"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: (null) is not defined at line 1, column 0` | Verify the API token is valid and the endpoint URL is correct; test with `curl -u admin https://jira.corp.example.com/rest/api/2/auditing/record -v` to see the actual response. |

```bash
# Forward Jira audit logs to SIEM (example: syslog export)
# Jira Data Center: catalina.out + audit logs in /var/atlassian/application-data/jira/log/

# Automated log shipping with rsyslog
cat >> /etc/rsyslog.d/jira.conf << 'EOF'
# Ship Jira access logs
input(type="imfile"
      File="/var/atlassian/application-data/jira/log/atlassian-jira-audit.log"
      Tag="jira-audit"
      Severity="info"
      Facility="local3")

local3.*  @siem.corp.example.com:514
EOF

systemctl restart rsyslog
```

```bash
# DANGER: a "drop everything" rule can cut off SSH, the database and DNS.
# Use your network firewall if you can, and have console access ready. First allow:
#   Both ways: loopback, and replies to existing connections
#   Inbound:   SSH from your management network
#              443 or 8080 from the proxy only (whichever Jira uses)
#              the cluster's cache and node ports, between Jira nodes only
#   Outbound:  the database, shared storage, DNS, NTP, LDAPS (636), SMTP (587), syslog
#              and any other systems Jira connects to
# Test SSH in a NEW session and check Jira before you add any block rule.

# Save the current rules, then review them (this changes nothing)
iptables-save > /root/iptables.before
iptables -L -n -v --line-numbers
```

```text title="Expected output"
Output varies. See: https://man7.org/linux/man-pages/man8/iptables.8.html
```

```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
# Disable issue votes if not used
curl -u admin \
  -X PUT \
  "https://jira.corp.example.com/rest/api/2/configuration" \
  -H "Content-Type: application/json" \
  -d '{"votingEnabled": false, "watchingEnabled": false}'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (35) OpenSSL SSL_connect: SSL: CERTIFICATE_VERIFY_FAILED in connection to jira.corp.example.com:443` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
# /opt/atlassian/jira/bin/setenv.sh — JVM hardening options
JAVA_OPTS="$JAVA_OPTS -Djava.awt.headless=true"
JAVA_OPTS="$JAVA_OPTS -Djava.security.egd=file:/dev/./urandom"
JAVA_OPTS="$JAVA_OPTS -Dfile.encoding=UTF-8"

# Disable HTTP TRACE method
JAVA_OPTS="$JAVA_OPTS -Dorg.apache.tomcat.util.http.HeaderParser=false"
```
```xml
<!-- server.xml — remove or secure connectors -->
<!-- Remove AJP connector (CVE-2020-1938 Ghostcat) -->
<!-- <Connector port="8009" protocol="AJP/1.3" redirectPort="8443" /> -->

<!-- Add security headers to ErrorReportValve -->
<Valve className="org.apache.catalina.valves.ErrorReportValve"
       showReport="false"
       showServerInfo="false"/>
```
```bash
# curl asks for the password or API token (-u with a user name only), so it stays out of the command and history
# Check current Jira version
curl -u admin \
  "https://jira.corp.example.com/rest/api/2/serverInfo" \
  | jq '{version, buildNumber, deploymentType}'

# Monitor Atlassian security advisories
# RSS: https://www.atlassian.com/trust/security/advisories/rss
# Email: security@atlassian.com notification list

# Check for known CVEs against installed version
# Reference: https://jira.atlassian.com/browse/JRASERVER (Data Center)
```

```d2
direction: down

network_controls: "Network Controls" {shape: rectangle}
os_hardening: "OS Hardening" {shape: rectangle}
application_security: "Application Security" {shape: rectangle}
audit_monitoring: "Audit & Monitoring" {shape: rectangle}

network_controls -> os_hardening: hardens
os_hardening -> application_security: hardens
application_security -> audit_monitoring: hardens
```

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

---

## See also

- [Jira — Authentication](../authentication/)
- [Jira — Access Control](../access-control/)
- [Jira — Encryption](../encryption/)
