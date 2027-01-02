---
tags:
  - dell
  - security
description: "How people sign in to use PowerPath: on the host as root or administrator, on ESXi with rpowermt, and the roles of the Management Appliance (PPMA)."
---
# PowerPath — Authentication

<div class="kb-summary">
PowerPath has no accounts of its own. The host decides. Only the Management Appliance has users and roles.

*Applies to: PowerPath 8.x, and PowerPath Management Appliance (PPMA) 3.4 and 4.0*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
h: "Linux, Windows, AIX:\nsign in to the host"
p: "powermt"
m: "PPMA:\nits own users"
e: "ESXi hosts"
h -> p: "root or administrator"
m -> e: "rpowermt"
```
## Before you begin

- **Access:** `root` or `sudo` on Linux, a local administrator on Windows
- **Way back:** keep a second session open. Security settings can lock you out
- **Test:** one test host first, and get approval for the real ones

## Where You Sign In

| System | Who can use PowerPath |
|---|---|
| Linux, AIX | `root`, or a named account with `sudo` |
| Windows | members of the local *Administrators* group |
| VMware ESXi | the PPMA, with `rpowermt`. Not on the host itself |
| PPMA | its own users, or Active Directory and LDAP |

So whoever is `root` or administrator can also remove paths. **Keep that list short.**

## Linux

Everybody signs in with their **own** account and an SSH key. Then `sudo`. That way you can see who did what.

- A rule for monitoring that only looks: [Access Control](access-control.md#a-sudo-rule-for-monitoring)
- Safe SSH settings: [Linux hardening](../../../../../compute/linux/security/hardening/index.md)

**A script needs PowerPath?** Give it its own account, its own key, and only the commands it needs. Never the `root` password.

## Windows

```powershell
# Who is administrator on this server? Only shows information
Get-LocalGroupMember -Group 'Administrators'
```

Use a group from Active Directory, not single people. Look at the list twice a year.

## The Management Appliance (PPMA)

| Role | May do |
|---|---|
| Administrator | everything |
| Host Administrator | manage hosts and vCenter servers |
| PowerPath Administrator | install and update PowerPath |
| License Administrator | manage licenses, and look |
| Monitoring | only look |

- One user or group can have several roles. A **new local user gets *Monitoring***
- `ppadmin` is the main account. Keep its password in a safe, and use named users every day
- **Active Directory or LDAP:** choose **LDAPS**, so passwords are encrypted. Then give each group a role. **Without a role, the sign-in fails**, even with the right password

Sources: [roles](https://www.dell.com/support/manuals/en-us/powerpath-management-appliance/pp_ppma_3.4_scg/roles-access-control-in-ppma?guid=guid-c665aea3-ab50-4751-9742-e1d4d09e15fb), [LDAP](https://www.dell.com/support/manuals/en-us/powerpath-management-appliance/pp_powerpath_ppma_3.4_iag/configure-the-ldap-server?guid=guid-e2eb63bb-f03b-418e-a16c-8cab5158cf44). We read them as search excerpts.

!!! note "Older versions of this page named the wrong product"
    They described a "PowerPath Management Suite (PPMS)" with three roles. The product is the **Management Appliance**, and it has these five.

## ESXi With rpowermt

Run it on the PPMA, signed in as `ppadmin` or another local user. **`root` doesn't work.** The first time, it asks for the password and keeps it in a protected file (*lockbox*):

```text
rpowermt check_registration host=<esxi-host>
```

*Unable to fetch token* (ELMC720)? In one case at Dell, setting a new `ppadmin` password helped.

## Verify

- A named account can look, but `sudo -n powermt save` is refused
- An AD user can sign in to the PPMA, and sees only what the role allows

## See also

- [Access Control](access-control.md)
- [Hardening](hardening.md)
- [LDAP Integration](../../../../../security/ldap-integration/index.md)
