---
tags:
  - dell
  - security
description: "Access basics for APEX storage: deployment type, account reviews, API keys and the support gateway."
---
# APEX Storage as a Service — Access Control

<div class="kb-summary">
Access basics for APEX storage: deployment type, account reviews, API keys and the support gateway.

*Applies to: APEX Storage-as-a-Service*
</div>
![APEX Storage as a Service — Access Control](../../../../../assets/storage-dell-apex-storage-as-a-service-security-access-contr.svg)

!!! warning "Check who does each task"
    Dell publishes separate guides for **customer-managed** and **Dell-managed**
    deployments. Use the guide for your deployment, and ask Dell to confirm any task
    that isn't clear: [customer-managed block storage](https://www.dell.com/support/manuals/en-us/apex-data-storage-service/roles_response_cust_mgmd_adss_pub/block-storage-activities?guid=guid-657a6276-bae2-4a82-8f73-4f2f9c2f7051&lang=en-us) or
    [Dell-managed system management](https://www.dell.com/support/manuals/en-in/apex-data-storage-service/roles_responsibilities_adss_colo_onprem_pub/system-management-activities?guid=guid-232c6c9c-5697-4e6a-b0eb-b57fd180829e&lang=en-us).

## Before you begin

- **Access:** use your own account, with only the access you need
- **Agreement:** check your Dell agreement for who does each task, and for response times
- **Changes:** get approval before you change firewalls, hosts or storage

---

## Who has access

1. List who can use the Dell portals, SCG, the arrays and the hosts.
2. Record the owner, reason and role for each account. Copy role names from each
   product, because they differ between products and versions.
3. Give each person and tool only the access it needs.
4. Agree with Dell on who controls access to the arrays, including SSH and CLI access.
5. Review access regularly, and remove it quickly when someone leaves or changes jobs.

## API keys

- Use a separate key for each tool, and keep it in a password vault.
- Use the lowest role that works, and check what that role allows in Dell AIOps.
- Find out what uses a key before you revoke it, unless it may have leaked.

## Support gateway

- Limit the SCG web page (port 5700) to your admin network.
- Use named accounts where they're supported, and review sign-ins and changes.
- Don't open SCG to the internet. See [Network Requirements](../../architecture/ports/).

---

## Verify

- Every account and key has an owner and a reason
- People who left no longer have access
- Emergency access works, and each use is reviewed

---

## See also

- [Apex Storage As A Service — Authentication](../authentication/)
- [Apex Storage As A Service — Hardening](../hardening/)
- [Apex Storage As A Service — Encryption](../encryption/)
