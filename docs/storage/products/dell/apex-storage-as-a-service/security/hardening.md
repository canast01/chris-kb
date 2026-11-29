---
tags:
  - dell
  - security
description: "Security checklist for APEX storage: accounts, API keys, the support gateway, encryption and logs."
---
# APEX Storage as a Service — Hardening

<div class="kb-summary">
Security checklist for APEX storage: accounts, API keys, the support gateway, encryption and logs.

*Applies to: APEX Storage-as-a-Service*
</div>
![APEX Storage as a Service — Hardening](../../../../../assets/storage-dell-apex-storage-as-a-service-security-hardening.svg)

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

## Hardening Checklist

| Area | What to do |
|---|---|
| Accounts | Use named accounts, the lowest role that works, and MFA where it's supported |
| API keys | Use a separate key for each tool, and keep it in a vault. Replace keys on your security team's schedule, and revoke a leaked key straight away |
| SCG web page | Limit port 5700 to your admin network |
| SCG traffic to Dell | Allow outbound 443 **and** 8443 to the servers in Dell's guide |
| TLS inspection | Don't decrypt traffic between SCG and Dell |
| SCG updates | Follow Dell's guide for your version. Plan for a short gap in monitoring |
| Encryption | Check each array, and test key recovery. See [Encryption](../encryption/) |
| Logs | Find out which logs each product keeps, then send them to your log system if that's supported |
| Scripts | Keep certificate checks on, and never put passwords in commands or files |

## Network Requirements Summary

Use the full [Network Requirements](../../architecture/ports/) page, and check it against
the current Dell guide before you change a firewall. Allowing only 443 isn't enough for
SCG 5.x Virtual Edition, because it also needs **8443**.

---

## Verify

- SCG is connected, and Dell AIOps shows recent data
- Port 5700 can be reached only from the admin network
- No script turns off certificate checks or contains a password

---

## See also

- [Apex Storage As A Service — Authentication](../authentication/)
- [Apex Storage As A Service — Access Control](../access-control/)
- [Apex Storage As A Service — Encryption](../encryption/)
