---
tags:
  - architecture
  - confluence
---
# Confluence — Design Standards

```bash
read -rsp 'user password or API token: ' PW; echo   # typed, not saved in shell history
# api = curl with the password sent through a curl config, not the command line
api() { curl -s -K <(printf 'user = "user:%s"\n' "$PW") "$@"; }
# List global templates
api \
  "https://your-instance.atlassian.net/wiki/rest/api/template?type=global"

# List space-level templates
api \
  "https://your-instance.atlassian.net/wiki/rest/api/template?type=space&spaceKey=ENG"

# Get a specific template by ID
api \
  "https://your-instance.atlassian.net/wiki/rest/api/template/TEMPLATE_ID"
unset PW
```

```json
// atlassian-connect.json blueprint module entry
{
  "blueprints": [{
    "key": "incident-blueprint",
    "name": "Incident Report",
    "createResult": "edit",
    "template": {"url": "/templates/incident.xml"},
    "wizard": {
      "steps": [{
        "title": "Incident Details",
        "instructions": "Fill in the key incident fields below"
      }]
    }
  }]
}
```

---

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

## See also

- [Confluence — Deploy](../../deploy/)
