---
tags:
  - dell
  - powerpath
  - security
description: "PowerPath hardening checklist: root access, saved settings, one multipath program, updates, license and appliance."
---
# PowerPath — Hardening

<div class="kb-summary">
A short checklist for hosts with PowerPath, and for the management appliance.

*Applies to: PowerPath 7.x, and the PowerPath Management Appliance (PPMA)*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "Limit root"
b: "One multipath\nprogram per disk"
c: "Update and test"
d: "Watch paths\nand license"
a -> b -> c -> d
```

## Before you begin

- Run `powermt display dev=all`, and keep the output
- Work on **one host** first. A mistake can cut it off from its disks

## Hosts

- [ ] Only a few people are root or administrator
- [ ] Monitoring uses a [small sudo rule](access-control.md#a-sudo-rule-for-monitoring), and no root password
- [ ] The saved settings belong to root, and nobody else can write to them:

    ```bash
    ls -l /etc/powermt.custom /etc/powermt_custom.xml 2>/dev/null
    ```

- [ ] **Only one program looks after each disk.** If PowerPath has it, DM-Multipath must leave it alone
- [ ] The PowerPath version supports your operating system **and kernel**. Check this before every kernel update
- [ ] Security updates for PowerPath are on your patch list
- [ ] The license is valid: `powermt check_registration`
- [ ] Monitoring warns when a path is `dead`

## Management appliance

- [ ] It's in the management network, and only [the ports it needs](../architecture/ports.md) are open
- [ ] Default passwords are changed, and in your vault
- [ ] It has its own certificate, and gets updates
- [ ] If nobody uses it, turn it off

## After each change

```bash
powermt display dev=all
powermt save
```

`powermt save` keeps the settings after a restart. Run it only when the first command shows what you want.

## Verify

- Every disk has the number of paths that you expect, through **two** separate networks
- After a test restart, the settings are still there

## See also

- [Access Control](access-control.md)
- [Health Checks](../operations/health-checks.md)
