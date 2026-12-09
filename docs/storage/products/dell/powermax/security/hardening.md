---
tags:
  - dell
  - security
description: "Dell PowerMax hardening checklist: symauth enforcement, least-privilege roles, secure reads, audit log, masking and D@RE, from Dell's Solutions Enabler 10.5 guide."
---
# PowerMax — Hardening

<div class="kb-summary">
A hardening checklist for Dell PowerMax built on controls Dell's Solutions Enabler 10.5 guide documents: user authorization in enforce mode, least-privilege roles, secure reads, audit-log review, tight masking views and Data at Rest Encryption.

*Applies to: PowerMax 2500 / 8500*
</div>

![PowerMax — Hardening](../../../../../assets/storage-dell-powermax-security-hardening.svg)

## Before you begin

<!-- b1-pm2 -->
Controls and commands come from Dell's **Solutions Enabler 10.5 Array Controls and Management CLI User Guide**. For
Unisphere, network and certificate hardening, use Dell's PowerMax Security Configuration Guide for your version;
earlier versions of this page gave settings we couldn't check, so they've been removed. Changes need the SecurityAdmin
or Admin role and an approved change.

## Checklist

| Control | How (from the guide) | Check |
|---|---|---|
| User authorization on | `symauth -sid <SymmID> enable` | `symauth -sid <SymmID> list` |
| Enforce mode | `symauth -sid <SymmID> set enforcement enforce` (the default) | Denied operations fail, not just warn |
| Least privilege | Smallest role per person; scope LocalRep, RemoteRep and DeviceManage to storage groups | `symauth -sid <SymmID> list -users -by_user` |
| Secure reads | `symauth -sid <SymmID> set secure_reads enable`: only users with security-view rights see all rules | Review with a Monitor account |
| Audit log review | Read with an Auditor account | `symaudit list -text -sid <SymmID> -function_class Security` |
| Host access | One masking view per host or cluster, only the initiators that need it | `symaccess -sid <SymmID> list view` |
| Unmasked devices | Find devices in no masking view | `symaccess -sid <SymmID> list no_assignments` |
| Encryption at rest | D@RE | `symcfg list -sid <SymmID> -v` shows Enabled |

See [Access Control](access-control.md) for the roles and [Encryption](encryption.md) for D@RE.

## Management Host

- Keep Solutions Enabler on a dedicated, patched management host with restricted logins
- Apply Dell's security advisories for Solutions Enabler and Unisphere (Dell Online Support)

## Verify

- `symauth -sid <SymmID> list` shows authorization enabled, in enforce mode
- The last audit-log review is recorded

---

## See also

- [Powermax — Authentication](../authentication/)
- [Powermax — Access Control](../access-control/)
- [Powermax — Encryption](../encryption/)
