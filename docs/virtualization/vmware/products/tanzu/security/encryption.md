---
description: "vSphere Supervisor certificates: secure login, vCenter root CA, replacing the Supervisor VIP certificate with a CSR, from Broadcom's documentation."
tags:
  - security
  - tanzu
  - vmware

---
# Tanzu — Encryption

<div class="kb-summary">
Certificates for vSphere Supervisor: kubectl login requires a trusted certificate (by default signed by the vCenter root CA), so install the vCenter root CA on client machines or replace the Supervisor API endpoint certificate with one signed by a CA they trust; avoid --insecure-skip-tls-verify.

*Applies to: VMware vSphere Supervisor 8.0 (vCenter 8.0 Update 3) with vSphere Kubernetes Service 3.3.3 and earlier; release notes to 8.0 Update 3j*
</div>

## Before you begin

<!-- b1-tz -->
Facts come from Broadcom's **vSphere Supervisor 8.0** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere-supervisor/vsphere-supervisor-8-0.pdf)). Nothing was run on a real system. Certificate changes affect how users sign in; tell them first.

```mermaid
flowchart LR
    A["Generate CSR in<br/>Workload Management"] --> B["CA signs it"] --> C["Replace certificate"] --> D["Clients trust CA"]
```

## Secure Login

The vSphere Plugin for kubectl uses secure login and needs a trusted certificate, by default one signed by the vCenter
root CA. Either install the vCenter root CA on each client, or replace the endpoint certificate. Don't use
`--insecure-skip-tls-verify`.

## Replace the Endpoint Certificate

1. **Workload Management > Supervisors**, select the Supervisor, **Configure > Certificates**.
2. In **Workload Management Platform**, **Actions > Generate CSR** and enter the details. With an identity provider,
   include the full chain.
3. Have the CA sign it and replace the certificate, then make sure clients trust that CA.

---

## See also

- [Tanzu — Hardening](../hardening/)
- [Tanzu — Health Checks](../../operations/health-checks/)
