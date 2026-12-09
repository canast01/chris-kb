---
tags:
  - dell
  - security
description: "Dell VPLEX access control: CLI user accounts, role-based shell and SCP restrictions, storage views for host access, and zoning, with commands from Dell's GeoSynchrony 6.2 SP2 CLI guide."
---
# Dell VPLEX — Access Control

<div class="kb-summary">
Access control for Dell VPLEX: management accounts (admin, service and the users you add with user add), shell and SCP limits, and which hosts can reach which volumes through storage views, with commands from Dell's GeoSynchrony 6.2 SP2 CLI guide.

*Applies to: VPLEX*
</div>

![Dell VPLEX — Access Control](../../../../../assets/storage-dell-vplex-security-access-control.svg)

## Before you begin

Commands come from Dell's **VPLEX GeoSynchrony 6.2 SP2 CLI Reference Guide** (6.2.2, Rev. A00, April 2026). They
weren't run on a real system. The CLI guide doesn't list the role names you can give with `user add -r`; they're in
Dell's **VPLEX Security Configuration Guide**, which this page hasn't checked.

## Management Accounts

| Fact from Dell's CLI guide | Detail |
|---|---|
| Built-in accounts | `admin` and `service` exist on every system and can't be removed |
| First use of admin | The admin password must be reset the first time the admin account is used |
| Who manages users | Only administrators can add, remove and reset accounts |
| Metro | Accounts aren't copied between the two management servers; `user list` shows only the local ones |
| Shell access | Under role-based access, only `service` gets shell access; other users' SCP access is limited to `/diag/share/in` and `/diag/share/out` |

```text
VPlexcli:/> user list
VPlexcli:/> user add -u <username> -r <rolename>
VPlexcli:/> user passwd -u <username>
VPlexcli:/> user reset -u <username>
VPlexcli:/> user remove -u <username>
```

`user add` and `user reset` prompt for passwords; never put a password in a script or a command line. Give each
person their own account instead of sharing `admin` or `service`, and keep the service password in your password
vault. For directory accounts, use `configuration configure-auth-service` and check with
`authentication directory-service show`.

## Host Access — Storage Views

A **storage view** decides which hosts see which virtual volumes, through which VPLEX front-end ports. It ties
together registered **initiator ports** (host HBAs), **front-end ports**, and **virtual volumes**.

```text
VPlexcli:/> export initiator-port register -c cluster-1 -i <initiator-name> -p <port-wwn>
VPlexcli:/> export storage-view create -c cluster-1 -n <view> -p <fe-port>,<fe-port>
VPlexcli:/> export storage-view addinitiatorport -v <view> -i <initiator-name>
VPlexcli:/> export storage-view addvirtualvolume -v <view> -o <virtual-volume>
```

Design rules:

- One view per host or per cluster of hosts that share volumes
- At least two front-end ports per view, on different directors
- Give initiators names you can recognise (host and HBA)

## Audit and Clean Up Views

```text
VPlexcli:/> export storage-view summary
VPlexcli:/> export storage-view checkconfig
VPlexcli:/> export storage-view find-unmapped-volumes
VPlexcli:/> export initiator-port show-logins *
```

`checkconfig` finds volumes exported more than once, single-port views and disabled views. Removing a volume
(`export storage-view removevirtualvolume`) or an initiator (`export storage-view removeinitiatorport`) cuts the host
off immediately; do it only in an approved change, after checking the host no longer uses it.

## SAN Zoning

- Keep **back-end** zones (VPLEX back-end ports to array ports) separate from **front-end** zones (host HBAs to VPLEX
  front-end ports)
- Use single-initiator zones
- After zoning changes, check `connectivity validate-be -d` and `export initiator-port show-logins *`

## Privileged Access

- Store the `admin` and `service` passwords in a password vault and limit who can check them out
- Require a change record before anyone runs commands that destroy, detach or unexport
- Review `user list` on **each** management server regularly, and remove unused accounts

---

## See also

- [Vplex — Authentication](../authentication/)
- [Vplex — Hardening](../hardening/)
- [Vplex — Encryption](../encryption/)
