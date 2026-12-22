---
tags:
  - aws
  - security
  - authentication
  - vmware
description: "Sign-in for Amazon EVS: connect vCenter and NSX to a directory or identity provider, use a second factor, and keep emergency accounts."
---
# Amazon EVS: Sign-In

<div class="kb-summary">
People sign in twice: to AWS and to the VMware systems. Connect both to the same directory, so that a person who leaves loses both at once.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>

```d2
direction: right

idp: "Your directory\n(Entra ID, Okta, AD)"
ic: "IAM Identity Center"
vc: "vCenter"
nsx: "NSX Manager"
aws: "EVS console"
em: "Emergency accounts"

idp -> ic: "SAML"
ic -> aws
idp -> vc: "OIDC or LDAPS"
idp -> nsx: "LDAPS"
em -> vc: "only if the\ndirectory is down"
```

## Before you begin

- Keep one working session of an administrator open while you change sign-in.
- Test the emergency account first.
- vCenter needs a way to the directory: DNS, route and network ACL.
- Have a backup of vCenter.

## AWS side

Use IAM Identity Center with your directory and a second factor. The [AWS page](../../security/authentication/index.md) shows how. This sign-in is good for the EVS console and commands. **It doesn't sign you in to vCenter.**

## vCenter

Two ways:

| Way | Second factor | Needs |
|---|---|---|
| Identity provider (Entra ID, Okta, AD FS, PingFederate) | Yes | vCenter 7 or 8, depending on the provider |
| Active Directory over LDAPS | No | Certificate of the domain controller |

The first way is better. IAM Identity Center isn't on Broadcom's list of providers for vCenter, so connect vCenter directly to your own provider.

**Active Directory over LDAPS:**

1. Create an account in the directory that can only read.
2. In the vSphere Client: Administration → Single Sign On → Configuration → Identity Sources → Add.
3. Choose "Active Directory over LDAP".
4. Enter `ldaps://dc01.corp.example.com:636` and a second server.
5. Upload the certificate of the CA that signed the certificates of the servers.
6. Give a **group** a role: Administration → Global Permissions.
7. Sign in with a person of this group in a new browser window.

Don't use `ldap://` on port 389. Passwords would cross the network in plain text.

| Problem | Cause | Solution |
|---|---|---|
| Certificate error | The CA is missing or the name doesn't match | Upload the CA. Use the full server name |
| Timeout | Port 636 is closed in the network ACL, or the route is missing | [Ports](../architecture/ports.md). A security group doesn't matter here |
| Sign-in works, but vCenter is empty | The group has no role | Global Permissions |
| "Invalid credentials" for everybody | The password of the read account has expired | Change it in the identity source |

## NSX Manager

1. System → User Management → LDAP. Add the domain with LDAPS and its certificate.
2. On User Role Assignment, give groups their roles.
3. Test with a person who should have access and one who shouldn't.

## SDDC Manager and VCF Operations

- **VCF 5.2.x:** SDDC Manager uses the sign-in of vCenter. Give groups their role under Administration → Users.
- **VCF 9.x:** VCF Operations has a central sign-in for all parts of VCF.

## Emergency accounts

`administrator@vsphere.local`, NSX `admin` and the root accounts stay as they are. Nobody uses them for daily work.

1. Long, different passwords in a password safe that works **without** EVS and without your directory.
2. Two people know how to open it.
3. An alert when somebody signs in with one of them.
4. Change the password after each use, and [update the secret](../operations/procedures.md#change-a-password).
5. Test every half year that they work.

## Accounts for software

Backup, monitoring and connectors each get their own account with few rights. Don't share accounts. Otherwise you can't change a password without stopping something else.

## Verify

- [ ] A person of each group can sign in and sees only what they should
- [ ] A person without a group can't sign in
- [ ] The second factor is asked for
- [ ] The emergency account works with the directory disconnected
- [ ] A blocked account in the directory can't sign in any more

## Sources

- [Manage secrets](https://docs.aws.amazon.com/evs/latest/userguide/evs-env-secret-rotation.html)
- [vCenter identity providers (Broadcom)](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-authentication.html)

## See also

- [Access control](access-control.md)
- [vCenter](../../../../virtualization/vmware/products/vcenter/index.md)
