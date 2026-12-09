---
tags:
  - dell
  - security
description: "Dell PowerScale OneFS hardening: STIG profile, SSH, SMB signing and SMB1, services, SNMP v3 and auditing, with isi commands from Dell's OneFS 9.13 guides."
---
# PowerScale — Hardening

<div class="kb-summary">
Hardening a PowerScale cluster (OneFS 9.13): the STIG hardening profile, SSH and SMB settings, unused services, SNMP v3 and audit logging, with isi commands from Dell's OneFS guides.

*Applies to: PowerScale (Isilon) 9.x*
</div>

![PowerScale — Hardening](../../../../../assets/storage-dell-powerscale-security-hardening.svg)

## Before you begin

<!-- b1-ps -->
Facts and commands come from Dell's **PowerScale OneFS 9.13 CLI Administration Guide** and **Command Reference**.
Nothing was run on a real cluster. Use Dell's **PowerScale OneFS Security Configuration Guide** for your version as the
main reference. Every hardening change can affect clients: test it, and use an approved change.

## STIG Hardening Profile

Dell's guide says the predefined STIG profile enforces the US DoD security requirements, and that the Security Hardening
Module is licensed separately. Details and compliance reports are in the Security Configuration Guide.

```text
isi hardening list
isi hardening apply <profile>
```

## SSH

`isi ssh settings modify` controls SSH, including `--permit-root-login`, password and public-key sign-in,
`--max-auth-tries`, `--ciphers`, `--macs`, `--kex-algorithms` and `--banner`. Keep a working session open while you
change SSH settings.

## SMB

| Setting | Command |
|---|---|
| Turn off SMB1 | `isi smb settings global modify --support-smb1 no` |
| Require signing | `isi smb settings global modify --require-security-signatures yes` |

Find clients that still use SMB1 before you turn it off.

## Services

```text
isi services -a
```

Turn off protocols you don't use, after checking with their owners.

## SNMP

Prefer SNMP v3. `isi snmp settings modify` has `--snmp-v3-access`, `--snmp-v3-security-level`, `--snmp-v3-auth-protocol`
and `--snmp-v1-v2c-access`. Use the command reference's prompting option for SNMP v3 passwords, so they stay off the
command line.

## Audit Logging

```text
isi audit settings global view
```

Turn on configuration auditing with `isi audit settings global modify --config-auditing-enabled yes`, and send it to
your log server with `--config-syslog-servers`.

## Verify

- `isi hardening list` shows the expected profile state, if you use it
- Clients still work after each change

---

## See also

- [Powerscale — Authentication](../authentication/)
- [Powerscale — Access Control](../access-control/)
- [Powerscale — Encryption](../encryption/)
