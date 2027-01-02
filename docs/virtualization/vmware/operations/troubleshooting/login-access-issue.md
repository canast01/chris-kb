---
tags:
  - operations
  - troubleshooting
search:
  boost: 1.5
description: "Login to vCenter fails, only domain users cannot log in, an account is locked, or a user has too few rights."
---
# Login and Access Issues

<div class="kb-summary">
Login to vCenter fails, or a user can log in but has too few rights.

*Applies to: vSphere 8.0, checked against the 8.0 manuals*
</div>

```d2
direction: down

a: "Does the login\npage open?" {shape: diamond}
b: "vCenter problem,\nnot a login problem"
c: "Can administrator@\nvsphere.local log in?" {shape: diamond}
d: "Time, STS certificate\nor locked account"
e: "Can domain\nusers log in?" {shape: diamond}
f: "Identity source: password,\ncertificate, DNS, time"
g: "Permissions"

a -> b: no
a -> c: yes
c -> d: no
c -> e: yes
e -> f: no
e -> g: yes
```

## Before you begin

- **Access:** the password of `administrator@vsphere.local`, and `root` on the appliance. Your domain may have another name
- **Check the time first.** It takes one minute: [Time problems](../../topics/scenarios/ntp-drift-sso-certificate.md)
- **Backup:** have a new vCenter backup before you reset a password or change a certificate

If the page doesn't open at all, go to [vCenter Down](../../topics/scenarios/vcenter-down.md).

## Nobody can log in

1. Compare the clocks: `date -u` on vCenter and on a time server.
2. Check the login service:

    ```bash
    service-control --status vmware-stsd
    ```

3. Check the STS certificate. If you see *Signing certificate is not valid*, it has expired ([KB 316619](https://knowledge.broadcom.com/external/article/316619)): [Certificate Issues](certificate-issue.md#nobody-can-log-in).
4. Only if the time and the certificate are good, restart the service. Logins stop for a moment:

    ```bash
    service-control --stop vmware-stsd
    service-control --start vmware-stsd
    ```

The logs are `websso.log` (web login) and `vmware-identity-sts.log` (API login), both in `/var/log/vmware/sso/` ([KB 322366](https://knowledge.broadcom.com/external/article/322366)).

`vmware-sts-idmd` in older guides is from vCenter 6. Don't look for it on vCenter 7 or 8.

## The account is locked

| Account | Do this |
|---|---|
| Domain account | Unlock it in Active Directory |
| Account in `vsphere.local` | Another SSO administrator opens **Administration → Single Sign-On → Users and Groups → Users**, selects the user, then **More → Unlock** |
| No SSO administrator can log in | Reset the password, see below |

**Reset the password** ([KB 326186](https://knowledge.broadcom.com/external/article/326186)):

1. Log in to the appliance as `root`, and type `shell`.
2. Run `/usr/lib/vmware-vmdir/bin/vdcadmintool`.
3. Choose **3** (*Reset account password*), and enter the full name, for example `administrator@vsphere.local`.
4. Log in with the password that it shows, and change it at once.

**Is the password of `root` lost?** See [Forgotten Root Password](../../topics/scenarios/forgotten-root-password.md).

**It locks again?** Then some script or product still uses the old password. Find it before you reset again.

## Only domain users can't log in

Log in as `administrator@vsphere.local`, and open **Administration → Single Sign-On → Configuration → Identity Sources**.

| Check | How | Fix |
|---|---|---|
| Domain controller's certificate | See the command below | If it's new, load it into the identity source ([KB 371578](https://knowledge.broadcom.com/external/article/371578)) |
| Account that vCenter uses to read the directory | `Invalid credentials` in the log | Enter the new password in the identity source ([KB 401985](https://knowledge.broadcom.com/external/article/401985)) |
| DNS | `dig SRV _ldap._tcp.<domain>` on vCenter | Repair DNS |
| Time | `date -u` on both sides | Repair NTP |
| User name | `user@domain` or `DOMAIN\user` | Without a domain, only the default identity source works |

```bash
openssl s_client -connect <dc-fqdn>:636 -showcerts </dev/null 2>/dev/null | openssl x509 -noout -subject -enddate
/opt/vmware/bin/sso-config.sh -get_identity_sources
```

The first command shows the certificate that the domain controller uses now. The second shows the one that vCenter knows ([KB 396118](https://knowledge.broadcom.com/external/article/396118)).

!!! warning "Before you remove an identity source"
    Take screenshots of all its fields. You may also have to add the permissions of its groups again. Try **Edit** first.

## Login works, but something is missing

1. Select the object, for example the VM, then **Permissions**. Look for the user and all groups of the user.
2. Look at **Administration → Access Control → Global Permissions** too.
3. Ask whether somebody changed the groups of the user. Log out and in again after a change.

Two rules explain most surprises ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf)):

- A permission **lower down** in the tree replaces the one from above
- A permission for the **user** replaces the ones for their groups, on the same object

```powershell
Get-VM '<vm>' | Get-VIPermission | Select-Object Principal, Role, Propagate, Entity
Get-VIPermission | Where-Object { $_.Principal -like '*<name>*' } | Select-Object Entity, Principal, Role
```

## You're logged out too often

- The vSphere Client closes a session after **120 minutes** without activity. Change it in **Administration → Deployment → Client Configuration** ([vSphere 8.0 manual](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/vsphere/vsphere/vmware-vsphere-8-0.pdf))
- Logged out while you work? Check the time, then try without a proxy or with another browser
- Don't change the SSO token settings to solve this

## Verify

- [ ] A local **and** a domain account can log in
- [ ] The user can do the task, and not more
- [ ] Backup and monitoring can log in too
- [ ] A temporary password has been changed and stored safely

## See also

- [Certificate Issues](certificate-issue.md)
- [Management access check](../health-checks/management-access-check.md)
- [Virtualization Troubleshooting](index.md)
