---
tags:
  - operations
  - vmware
  - vsphere-8
description: "Check each week that you can sign in to vCenter, ESXi, NSX and SDDC Manager, also when Active Directory is down."
---
# Management Access Check

<div class="kb-summary">
Check that you can still sign in to every management system, **also when Active Directory is down**.

*Applies to: vSphere 8.0*
</div>

```d2
direction: right

y: "You"
ad: "Active Directory"
e: "Emergency account\nin the vault"
v: "vCenter"
o: "NSX, SDDC Manager"
h: "ESXi hosts"
y -> ad -> v: "normal"
ad -> o: "normal"
y -> e -> v: "AD is down"
e -> o
e -> h: "vCenter is down"
```

## Before you begin

- **Access:** your own admin account. Use emergency accounts only as your rules allow
- **CA certificate:** have the file of the CA that signed the certificates. Never skip the check with `-k`

## 1. Does Each System Answer?

```bash
CA=/path/to/ca.pem
for h in <vcenter> <nsx-manager> <sddc-manager>; do
  printf '%s ' "$h"
  curl --cacert "$CA" -s -o /dev/null -m 10 -w '%{http_code}\n' "https://$h/"
done
```

A number such as `200` or `302` means that it answers. `000` means no connection, or a certificate problem: run it again without `-s` to see why.

**Then sign in to each one.** An answer doesn't prove that sign-in works.

## 2. NSX Manager

With SSH:

```text
get cluster status
get services
```

You want `Overall Status: STABLE`, and `Service state: running` for the services you use.

## 3. SDDC Manager

Only with VMware Cloud Foundation. Sign in and look at the dashboard for failed tasks and expired passwords. More: [VCF](../../products/vmware-cloud-foundation/index.md).

## 4. Active Directory

In vCenter, open **Administration → Single Sign On → Configuration → Identity Sources**, and check that your domain is there. The list doesn't prove that it works, so sign in with a domain account.

You can also test LDAP from a Linux computer. `-W` asks for the password, so it stays out of your history:

```bash
ldapsearch -H ldaps://<domain-controller>:636 -D "<service-account-dn>" -W \
  -b "<base-dn>" "(sAMAccountName=<your-user>)" sAMAccountName
```

- [ ] There's more than one domain controller
- [ ] You know when their LDAPS certificate expires. When it does, domain sign-in to vCenter stops

## 5. Emergency Accounts

- [ ] The password of `administrator@vsphere.local` is in the vault, and works
- [ ] So is `root` for vCenter and for the ESXi hosts
- [ ] Each use leaves a trace, and someone reads it
- [ ] The vault itself opens when Active Directory or vSphere is down

## 6. Failed Sign-Ins

On vCenter:

```bash
grep "com.vmware.sso.LoginFailure" /var/log/vmware/sso/websso.log | tail -20
```

Look for many failures from one account or address. Better: send the logs to a central system, and let it alert you.

## 7. Each Month: Who Has Access?

- [ ] People who left are gone
- [ ] Rights go to **groups**, not to single people
- [ ] Few people have the Administrator role
- [ ] Each service account is still needed, and has only the rights it needs
- [ ] Admins sign in with a second factor

## Verify

- [ ] You signed in to every system, not just opened the page
- [ ] The emergency account works
- [ ] Every problem has a ticket

## See also

- [Login and Access Issues](../troubleshooting/login-access-issue.md)
- [Certificate Renewal Planning](../runbooks/certificate-renewal-planning.md)
- [Daily Health Check](daily-health-check.md)
