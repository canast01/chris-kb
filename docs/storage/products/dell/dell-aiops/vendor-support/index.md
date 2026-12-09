---
tags:
  - dell
description: "Dell AIOps vendor support: support case opening via SupportAssist, log bundle collection, escalation to Dell Engineering, and firmware advisory tracking."
---
# Dell AIOps Vendor Support

<div class="kb-summary">
Dell AIOps vendor support: support case opening via SupportAssist, log bundle collection, escalation to Dell Engineering, and firmware advisory tracking.

*Applies to: Dell AIOps*
</div>

Dell AIOps (formerly CloudIQ) is supported by Dell through the Dell Support site (dell.com/support). For connectivity problems, include the secure connect gateway or Collector details. For a health issue or alert, include the system serial number, the issue text and when it appeared. Dell AIOps is included with ProSupport (or higher) contracts (Dell white paper H15691); open service requests are listed on the **Service Requests** page.

**Information to collect before opening an SR**

- Platform type and model (e.g., PowerStore 3000T)
- System serial number
- The health issue or alert text, and when it appeared
- Secure connect gateway or Collector details (for connectivity issues)
- Description of the issue with timestamps

| Resource | Details |
|---|---|
| Dell Support Portal | dell.com/support |
| Dell AIOps portal (formerly CloudIQ) | https://aiops.dell.com |
| SCG Download / Updates | dell.com/support > Secure Connect Gateway |
| Dell AIOps API reference | https://developer.dell.com/apis/products/analytics/cloudiq |
| ProSupport | Dell AIOps is included with ProSupport (or higher); open requests show on the **Service Requests** page |

```plantuml
@startuml
skinparam sequenceArrowThickness 1.5
skinparam roundcorner 5

actor "On-Call Engineer" as ENG
participant "Dell AIOps\nSystem" as SYS
participant "Vendor Support" as SUP

ENG -> SYS: Identify Severity
SYS --> ENG: Output
ENG -> SYS: Collect Diagnostics
SYS --> ENG: Output
ENG -> SYS: Open Support Case
SYS --> ENG: Output
ENG -> SUP: Escalate with diagnostic bundle
SUP --> ENG: Case / resolution path

@enduml
```
