---
tags:
  - security
  - vmware
  - vsan
  - vsphere-8
description: "vSAN has no sign-in of its own. It uses vCenter: accounts for people and programs, lockout, session time, and sign-in for scripts."
---
# vSAN — Authentication

<div class="kb-summary">
vSAN has no sign-in of its own. Everything goes through vCenter.

*Applies to: vSAN 9.x (VCF/VVF 9) · vSAN 8.0 U3*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
p: "Person or\nprogram"
v: "vCenter:\nwho are you?"
r: "Role: what\nmay you do?"
s: "vSAN cluster"
p -> v -> r -> s
```
## Before you begin

- **Access:** the *Administrator* role
- **Way back:** save the current settings, and keep a second way to sign in
- **Test:** try it on one test system first, and get approval for the real one

## People

- Sign in with your **company account** and a second factor. vCenter gets both from Entra ID, Okta, AD FS or PingFederate: [MFA for vCenter](../../../../../security/mfa/operations/index.md#mfa-for-vcenter)
- Keep `administrator@vsphere.local` for **emergencies**. Put its password in a safe place, and check after each use who it was
- What people may do is on [Access Control](access-control.md)

## Programs

- **One account for each program.** Then you see who did what, and you can switch one off
- **Only the rights that its maker lists.** For monitoring, start with the role *Read-only*
- The password belongs in a vault, not in the script
- Never use `administrator@vsphere.local` for a program

!!! warning "Did you create the role vSAN-Monitor-RO?"
    An older version of this page called it read-only, but it could also **create snapshots**. Take that right away, or use *Read-only*.

## Wrong Passwords

These are for accounts **inside vCenter** (`vsphere.local`). For company accounts, your own directory decides.

| Setting | Default | Stricter |
|---|---|---|
| Wrong tries | 5 | 5 |
| Within | 3 minutes | 15 minutes |
| Locked for | 5 minutes | 0: an administrator must unlock it |

**Administration → Single Sign On → Configuration → Local Accounts → Lockout Policy**

The old page said that there's no lockout by default. That was wrong ([Broadcom](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-vcenter-server-systems/vcenter-server-password-requirements-and-lockout-behavior.html)).

## Session Time

The vSphere Client signs you out after **120 minutes** without activity. 15 minutes is safer: **Administration → Deployment → Client Configuration → Edit**.

## Scripts

PowerCLI asks for the password, and keeps the session until you end it:

```powershell
Connect-VIServer <vcenter> -Credential (Get-Credential)
# ... your commands ...
Disconnect-VIServer <vcenter> -Confirm:$false
```

With `curl`:

```bash
# The CA certificate of vCenter. Never switch the check off
CA=/path/to/vcenter-ca.pem
# curl asks for the password, so it isn't saved in the history
TOKEN=$(curl --cacert "$CA" -sS -u '<user>' -X POST "https://<vcenter>/api/session" | tr -d '"')
# Read the clusters
curl --cacert "$CA" -sS -H "vmware-api-session-id: $TOKEN" "https://<vcenter>/api/vcenter/cluster"
# End the session
curl --cacert "$CA" -sS -H "vmware-api-session-id: $TOKEN" -X DELETE "https://<vcenter>/api/session"
```

**Certificate problem?** Don't skip the check. Make sure that it's the right server, and get its CA certificate from the person who runs it.

## The Hosts

vSAN hosts are normal ESXi hosts. So these pages are for them too:

- [ESXi — Access Control](../../esxi/security/access-control.md): lockdown mode, SSH and the root password
- [ESX Admins](../../esxi/security/authentication.md#esx-admins-group-security-note): a dangerous group, before 8.0 U3
- [Certificates of the hosts](../../esxi/security/encryption.md#certificates-of-the-hosts)

**Leave SSH off.** Switch it on only for the work, and then off again. You don't need maintenance mode for that.

## Verify

- [ ] Sign in with a company account, and the second factor is asked for
- [ ] A monitoring account **can't** change anything
- [ ] Five wrong tries lock a test account
- [ ] You know where the emergency password is

## See also

- [vSAN — Access Control](access-control.md)
- [vSAN — Hardening](hardening.md)
- [LDAP Integration](../../../../../security/ldap-integration/index.md)
