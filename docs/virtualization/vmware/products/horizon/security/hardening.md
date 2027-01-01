---
description: "Horizon 8 hardening: certificates, ciphers, FIPS, firewall, backups, syslog protection and administrator roles, from Omnissa's documentation."
tags:
  - horizon
  - security
  - vmware

---
# Horizon — Hardening

<div class="kb-summary">
Hardening Omnissa Horizon 8 based on Omnissa's guides: CA-signed certificates, strong cipher suites, FIPS mode where required, only the documented ports, protected data recovery password and backups, encrypted transport for syslog, and few super users.

*Applies to: Omnissa Horizon 8 (documentation as of November 2026; administration guide 2603)*
</div>

## Before you begin

<!-- b1-hz -->
Facts come from Omnissa's **Horizon 8** documentation ([Installation and Upgrade](https://docs.omnissa.com/Horizon8InstallUpgrade/Horizon8InstallationandUpgrade/), [Administration 2603](https://docs.omnissa.com/Horizon-Administration-V2603/BackingUpHorizonConnectionServerData) and the [Horizon 8 architecture](https://techzone.omnissa.com/resource/horizon-8-architecture) guide). Nothing was run on a real system. Earlier versions of this page had settings we couldn't find in Omnissa's documents; they've been removed.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "CA-signed certs"
n_b: "Strong ciphers"
n_c: "FIPS if required"
n_d: "Ports, backups,\nsyslog, roles"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```

## Checklist

1. CA-signed TLS certificates on every Connection Server, gateway and vCenter.
2. Restrict cipher suites by Group Policy ([Encryption](encryption.md)); require RPC sealing for LDAP connections to AD.
3. FIPS mode, if required, is chosen at installation and needs FIPS enabled in Windows first.
4. Open only the [documented ports](../architecture/ports.md).
5. Keep the data recovery password in a vault and the backup folder protected.
6. Syslog traffic isn't encrypted and can include user names; protect it at the network layer (for example IPsec).
7. Keep the Administrators role on the root access group to a few people.

---

## See also

- [Horizon — Access Control](../access-control/)
- [Horizon — Authentication](../authentication/)
- [VMware Horizon — Health Checks](../../operations/health-checks/)
