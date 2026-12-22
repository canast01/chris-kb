---
tags:
  - aria-logs
  - monitoring
description: "Top-10 Aria Logs (Log Insight) commands for agent control, syslog configuration, and log queries via CLI and REST API."
---
# Aria Logs Cheat Sheet

*Applies to: All products*

<div class="kb-summary">
Top-10 Aria Logs (Log Insight) commands for agent control, syslog configuration, and log queries via CLI and REST API.
</div>
![Aria Logs Cheat Sheet](../../assets/reference-cheat-sheets-aria-logs.svg)

## Log Insight Agent (liagent)

```bash
# Linux agent control
systemctl status liagent                       # agent service status
systemctl restart liagent                      # restart agent
cat /var/log/liagent.log | tail -50            # recent agent log

# Agent config file: /etc/liagent.ini
# Key settings:
#   [server]
#   hostname = loginsight.lab.local
#   port = 9543
#   proto = cfapi
#   ssl = yes

/usr/lib/loginsight-agent/liagent -d            # debug mode (foreground, verbose)
```

## REST API

```bash
BASE="https://loginsight/api/v1"
CA=/path/to/loginsight-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k

# Authenticate (the password goes in through a pipe, not on the command line)
read -rsp 'Password: ' PW; echo   # typed, not saved in shell history
SESSION=$(printf '{"username":"admin","password":"%s","provider":"Local"}' "$PW" |
  curl -s --cacert "$CA" -X POST "$BASE/sessions" -H "Content-Type: application/json" --data @- |
  python3 -c "import sys,json; print(json.load(sys.stdin)['sessionId'])")
unset PW
AUTH="Authorization: Bearer $SESSION"

# Queries
curl -s --cacert "$CA" -H "$AUTH" "$BASE/events/text/CONTAINS+error?limit=100" | python3 -m json.tool

# Ingestion status
curl -s --cacert "$CA" -H "$AUTH" "$BASE/cluster/vips" | python3 -m json.tool                # VIP config
curl -s --cacert "$CA" -H "$AUTH" "$BASE/cluster" | python3 -m json.tool                     # cluster node health

# Alerts
curl -s --cacert "$CA" -H "$AUTH" "$BASE/alerts" | python3 -m json.tool                      # configured alerts
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `jq: parse error: Invalid JSON text at line 1` | Verify the sessionId was successfully extracted by testing `curl -s --cacert "$CA" -X POST $BASE/sessions ... | python3 -c "import sys,json; print(json.load(sys.stdin))"` to confirm valid JSON response before piping to sessionId extraction. |
    | `curl: (401) Unauthorized` | Confirm the SESSION variable contains a valid token by running `[ -n "$SESSION" ] && echo "SESSION is set"` (don't print the token) and verify the token hasn't expired; re-authenticate if necessary. |

## See also

- [Aria Logs Procedures](../../../virtualization/vmware/products/aria-operations-for-logs/operations/procedures/)
- [Aria Logs Troubleshooting](../../../virtualization/vmware/products/aria-operations-for-logs/troubleshooting/common-issues/)
