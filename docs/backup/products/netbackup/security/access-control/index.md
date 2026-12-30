---
tags:
  - netbackup
  - security
description: "Roles in NetBackup: default roles, your own roles, who should get what, two-person approval, and the audit log."
---
# NetBackup — Access Control

<div class="kb-summary">
Who may do what, and who did what.

*Applies to: NetBackup 11.3 · 11.x where a page says so*
</div>

```d2
direction: right
g: "AD group"
r: "Role"
w: "What: permissions"
o: "Where: machines,\npolicies, storage"
g -> r
r -> w
r -> o
```

!!! note "What was checked"
    The facts come from Cohesity's NetBackup 11.3 guides, release notes and API files, read in December 2026. **Nothing was run on a real NetBackup server.** Scripts marked **tested** ran against a small stand-in server. Try everything on a test system first.

## Before you begin

- **Access:** the **Administrator** role, or a role for security
- **Changes:** **roles change what people can do.** Test each one with a test user
- **Names:** replace anything in `<angle_brackets>`, and `primary.example.com`, with your own values
- **Paths:** commands are for Linux. On Windows, `/usr/openv/netbackup/bin/` is `install_path\NetBackup\bin\`

!!! warning "NBAC is gone"
    The old *NetBackup Access Control* doesn't work in 11.3. **An upgrade fails while it's set up.** Use the roles on this page.

## Give Someone a Role

1. **Security > RBAC**
2. Open a role, then the **Users** tab
3. Add an **AD group**, not single people
4. The people sign out and in again. Only then does the role work

## Which Role?

| Who | Role |
|---|---|
| Two or three leaders of the backup team | Administrator |
| Backup operators | Your own role: see jobs, start backups, restore |
| VMware team | Copy of *Default VMware Administrator*, only for their vCenter |
| Storage team | Copy of *Default Storage Administrator* |
| Security team | *Default Security Administrator* |
| Monitoring and scripts | Your own role: only view |

All default roles: [Default RBAC roles](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v145628761-174078201).

## Make Your Own Role

1. **Security > RBAC > Add**
2. Start from a default role that is close, or from **Custom role**
3. Choose the permissions, then the workloads, protection plans and credentials
4. Add the users
5. Sign in as a test user. Try what should work, **and what should not**

**Copies get old.** An upgrade updates the default roles, not your copies. Check your copies after each upgrade. More: [Add a custom role](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v141178594-174078201).

## Root Is an Administrator Too

By default, root on the primary server, or a Windows administrator, can do everything in NetBackup. So control who gets root there. You can turn this off for the web UI: **Settings > Global security > Security controls**. See [the steps](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v151981309-173916263).

**Locked out?** Root can add an administrator from the command line:

```bash
/usr/openv/netbackup/bin/admincmd/bpnbaz -AddRBACPrincipal -User <type>:<domain>:<user>
```

More: [bpnbaz](https://docs.cohesity.com/docs/netbackup/11.3/15263389-173888470-0/v14664228-173888470).

## Two People for Dangerous Steps

With **multiperson authorization**, one person asks and another one agrees. Use it for expiring backups, for removing holds and for security settings.

1. Give at least **two** people the role *Default Multiperson Authorization Approver*
2. **Security > Multiperson authorization > Configure**
3. Choose the operations and how long a request stays open
4. Another approver must agree to this setup too
5. Test it: try to expire a test backup

**Exempt nobody,** if you can. That's also [Cohesity's advice](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v162576528-174078201). More: [The steps](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v162212011-174078201), [configure](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v162212049-174078201).

## Who Did What?

**Security > Security events > Audit events** shows changes and sign-ins. From the primary server:

```bash
/usr/openv/netbackup/bin/admincmd/nbauditreport -sdate "<MM/DD/YY>" -fmt DETAIL
/usr/openv/netbackup/bin/admincmd/nbauditreport -sdate "<MM/DD/YY>" -fmt DETAIL -ctgy POLICY
```

NetBackup keeps these records for **90 days**. If you need them longer:

```bash
/usr/openv/netbackup/bin/admincmd/nbseccmd -setsecurityconfig -auditretentionperiod <days>
```

**An attacker with root can remove local records.** Send them to your log system too. More: [Audit events](https://docs.cohesity.com/docs/netbackup/11.3/21733320-174078201-0/v125894395-174078201), [how long they stay](https://docs.cohesity.com/docs/netbackup/11.3/150157642-173916263-0/v47433590-173916263).

## Twice a Year

- [ ] Who has the Administrator role? Is each one still needed?
- [ ] Who has root on the primary and media servers?
- [ ] Which API keys exist, and who uses them?
- [ ] Do at least two approvers still work here?

## See also

- [Authentication](../authentication/index.md)
- [Hardening](../hardening/index.md)
