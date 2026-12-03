---
tags:
  - dell
  - operations
---
# Dell CloudIQ CLI Reference

*Applies to: Dell CloudIQ*
![Dell CloudIQ CLI Reference](../../../../../assets/storage-dell-cloudiq-operations-cli-reference.svg)

## Before you begin

- **Access:** a Dell AIOps (CloudIQ) account with the Admin or Standard role, which every user needs to sign in. Webhooks and REST API keys on the **Integrations** page also need the DevOps role (Dell white paper H15691)
- **Timing:** don't assume any step is safe during business hours, even if it has no warning. Check its impact first, and use an approved change window if it could interrupt service or change data or settings. This is a general safety rule
- **Dependencies:** no active upgrades or migrations on the same infrastructure
- **Logging:** capture command output — paste into the change record on completion

---

## REST API

The REST API is **read-only**: it reads inventory, configuration, performance and capacity data. It uses OAuth2. A user with the DevOps role creates an API key on the **Integrations** page (Admin menu) and selects **View Key** to get the Client ID and Client Secret. These are exchanged for an access token that lasts one hour; the client credentials last one year (Dell white paper H15691). Store the secret in a vault, not in scripts.

The endpoint paths and fields that were here aren't in Dell's documents used for this page. Take them from Dell's API reference: [Dell AIOps API reference](https://developer.dell.com/apis/products/analytics/cloudiq).

Tags are created, edited and assigned in the UI: **Admin > Tags**. The REST API is read-only, so it can't create, assign or delete tags.

---

## Verify

- Confirm the operation completed without errors in the log or management UI
- Verify the expected state change is visible (service running, object created, config applied)
- Document the outcome in the change record

---

## See also

- [Cloudiq — Procedures](../procedures/)
- [Cloudiq — Scripts](../scripts/)
- [Cloudiq — Health Checks](../health-checks/)
