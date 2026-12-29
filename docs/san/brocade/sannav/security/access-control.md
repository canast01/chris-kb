---
tags:
  - san
  - security
description: "Give people the right role and fabrics in Brocade SANnav 3.0.x: the five built-in roles, custom roles, areas of responsibility and reviews."
---
# SANnav — Access Control

<div class="kb-summary">
The built-in roles, how to make your own, and how to limit people to certain fabrics.

*Applies to: Brocade SANnav Management Portal 3.0.x*
</div>

```d2
direction: right
u: "User"
r: "Role: what they can do"
a: "AOR: which fabrics"
o: "What they see in SANnav"
u -> r
u -> a
r -> o
a -> o
```

!!! note "What was checked"
    The facts come from Broadcom's SANnav Management Portal 3.0.1 guides. Menus can differ in other versions. Nothing here was run on a real SANnav server.

## Before you begin

- **Access:** a role with **User Management**, Read & Write
- **Storage traffic:** SANnav manages the switches. If it's down, storage traffic normally keeps going
- **Changes:** get approval, and agree on a time, before you change anything

!!! warning "Old commands and menus were removed"
    Older versions of this page had folders, commands and menu names that we couldn't find in Broadcom's guides. **Don't use saved copies.**

## How It Works

Every user needs two things:

- **A role:** what they can do. Each right is **Read-only** or **Read & Write**
- **An area of responsibility (AOR):** which fabrics they can see. The built-in one is **All Fabrics**

If someone loses their only role or AOR, their account **stops working**. SANnav accounts are separate from the accounts on the switches.

## The Built-In Roles

| Role | What it's for |
|---|---|
| **SAN System Administrator** | Everything |
| **Operator** | Daily work: configuration policies, ports, Call Home. Most other rights are Read-only, **including zoning, firmware and discovery** |
| **Zone Administrator** | Zoning |
| **Security Officer** | SANnav users and switch certificates |
| **Security Administrator** | Switch certificates and configuration policies, but not SANnav users |

!!! warning "Operator can still cause an outage"
    It can **disable switches and ports**. For people who only need to look, create a Read-only role.

## Who Can Do What

| Task | Operator | SAN System Administrator | Zone Administrator | Security Officer |
|---|---|---|---|---|
| View dashboards and make reports | Yes | Yes | Yes | Yes |
| Disable a switch or port | Yes | Yes | No | No |
| Change zoning | Read | Yes | Yes | No |
| Add fabrics | Read | Yes | No | No |
| Update firmware | Read | Yes | No | No |
| Schedule SANnav backups | Read | Yes | No | No |
| Manage users | Read | Yes | No | Yes |

See Broadcom's [full list of rights](https://techdocs.broadcom.com/us/en/fibre-channel-networking/sannav/management-portal/3-0-1x/v23724104/v26083376.html).

## Create a Read-Only Role

1. Go to **SANnav > Security > SANnav User Management > Roles**, and choose **+**
2. Give it a name with only letters and digits, such as `ReadOnly`
3. Select the rights that people need. New ones start as Read-only
4. Choose **Save**

Even with Read-only access, some rights let people **run a backup or collect support files**. Leave those out if you don't want that.

## Limit Someone to Certain Fabrics

1. On the same page, open **AOR** and choose **+**
2. Give it a name with only letters and digits, such as `EuropeFabrics`
3. Choose **Add**, pick the fabrics, then **Save**

You can only pick whole fabrics, not single switches.

## Add a User

Create the role and AOR first. Then:

1. Go to **SANnav > Security > SANnav User Management**, and choose **+**
2. Enter the name, a temporary password and an email address
3. Pick the role and the AOR
4. Choose **Save**. The person must change the password when they first log in

For scripts, use a separate local account with the fewest rights it needs. Keep its password in your password vault, and make the script **log out** at the end.

## Remove a User

- **For a while:** in the list of users, choose **Activate/Deactivate**
- **For good:** delete them. Reports can only be scheduled by the person who created them, so check for important ones first
- **From the login server:** disable them there too, and **end their open SANnav sessions**

## Review Access

Every three months, or as often as your company requires:

1. Open the list of users. It shows each person's role, AOR, status, sessions and last logout
2. Check that each person still needs access
3. Look at who logged in, and from where:

```bash
tail -n 50 <install_home>/logs/userlogintracker.log
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

4. Remove what isn't needed, and write down the result

## Verify

- Each person sees only their fabrics
- A Read-only user can't change anything

## See also

- [Brocade SANnav — Authentication](authentication.md)
- [Brocade SANnav — Hardening](hardening.md)
- [Fabric OS — Access Control](../../fabric-os/security/access-control.md)
