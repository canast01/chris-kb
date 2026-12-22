---
tags:
  - azure
  - troubleshooting
search:
  boost: 1.5
description: "What to collect before opening a support case and how to engage Microsoft support."
---
# Azure — Escalation

<div class="kb-summary">
What to collect before opening a support case and how to engage Microsoft support.

*Applies to: Azure*
</div>

---

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "On-Call Engineer" as ENG
participant "Azure\nSystem" as SYS
participant "Vendor Support" as SUP

ENG -> SYS: Azure Vendor Support
SYS --> ENG: Output
ENG -> SYS: Before Opening a Support Ticket
SYS --> ENG: Output
ENG -> SYS: Verify resolution
SYS --> ENG: Output
ENG -> SUP: Escalate with diagnostic bundle
SUP --> ENG: Case / resolution path

@enduml
```

!!! danger "Check for secrets before you share anything with support"
    Command output, logs, screenshots and support bundles can contain **passwords, tokens, keys, customer data and details about your systems**.

    1. Only collect what support asks for. Save it somewhere private, and check **all** of it before you share it.
    2. If you find a secret, **don't send the file, or copy or share the secret. Contact the security team straight away.** Keep the original private, and let them decide how to make a safe copy. A search can miss secrets, so a clean result doesn't prove that a file is safe.
    3. Some support bundles can't be checked or edited safely. Ask the security team and the vendor what they contain **before** you send one.
    4. Get approval to share it. Only use the vendor's **official secure upload**, and check that you have the right case. Don't use email, chat or public links.
    5. **Never put passwords or tokens in commands, cases or screenshots.**

    **If a secret has already been shared, contact the security team straight away.** Ask them and the vendor to restrict or remove it. **Deleting it doesn't make it safe again**, so let the security team lead on replacing it. This is general safety guidance.

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Gather first:** recent error message text, event timestamps, and affected object names
- **Scope:** confirm whether the issue affects a single object, host, cluster, or site
- **Escalation:** open a vendor support ticket before running any destructive step
- **Logging:** document each command and output — required if escalation is needed

---

## Azure Vendor Support

Azure Support plans range from Developer (business-hours email, general guidance) through Standard (24/7 phone, <2 hr critical response) and Professional Direct (24/7 phone, <1 hr critical response, ProDirect engineer) to Premier/Unified (dedicated support, <15 min critical response, proactive services). Support tickets are opened via the Azure Portal under Help + Support or programmatically via the Azure Support API. Before opening a ticket, collect the subscription ID, affected resource IDs, region, timestamp of the issue, and relevant diagnostic logs from Azure Monitor or the Activity Log.

| Plan | Best for | Critical response SLA |
|---|---|---|
| Developer | Dev/test, non-production | < 8 hours (business hours) |
| Standard | Production workloads | < 2 hours |
| Professional Direct | Business-critical production | < 1 hour |
| Premier / Unified | Enterprise / mission-critical | < 15 minutes + TAM |

**Key resources:**

- Azure Portal Support: `portal.azure.com` → Help + Support → Create a support request
- Azure Service Health: `portal.azure.com/#blade/Microsoft_Azure_Health` — service issues, planned maintenance, health advisories
- Microsoft FastTrack for Azure: deployment guidance for eligible workloads (>= $5k/month spend)
- Support API: `az support in-subscription tickets create` (requires appropriate support plan)

---

## Before Opening a Support Ticket

Collect the following before contacting Microsoft Support:

- Subscription ID: `az account show --query id -o tsv`
- Affected resource IDs: `az resource show --name <name> -g <rg> --query id -o tsv`
- Region and time of issue (UTC)
- Activity Log events around the incident time
- Azure Monitor alert details and metric screenshots
- Diagnostic logs from the affected resource

```bash
# Collect subscription and resource info
az account show --query '{SubscriptionId:id, Name:name, TenantId:tenantId}' -o json

# Export Activity Log for the incident window
az monitor activity-log list \
  --start-time <start-utc> \
  --end-time <end-utc> \
  --resource-group <rg> \
  --output json > activity-log-export.json

# Create support ticket via CLI (requires active support plan)
az support in-subscription tickets create \
  --ticket-name "incident-$(date +%Y%m%d)" \
  --title "Description of issue" \
  --description "Detailed description" \
  --problem-classification "/providers/Microsoft.Support/services/<service>/problemClassifications/<id>" \
  --severity "critical" \
  --contact-first-name "<name>" \
  --contact-last-name "<name>" \
  --contact-method "email" \
  --contact-email "<email>" \
  --contact-country "<country-code>" \
  --contact-language "<language>" \
  --contact-timezone "<timezone>" \
  --advanced-diagnostic-consent "<Yes|No>"
```

---

## Verify resolution

- Confirm the original symptom no longer occurs
- Check logs for any residual errors related to the issue
- Monitor for 10–15 minutes to confirm the fix is stable

---

## See also

- [Azure — Diagnostics](../diagnostics/)
- [Azure — Common Issues](../common-issues/)
