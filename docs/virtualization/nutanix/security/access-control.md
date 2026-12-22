---
tags:
  - nutanix
  - security
  - rbac
description: "Give people the right access in Nutanix: Prism Element role mappings, Prism Central roles and authorization policies, categories, projects, and regular reviews."
---
# Nutanix — Access Control

<div class="kb-summary">
Who may do what in Prism Element and Prism Central: the built-in roles, how to limit a role to certain VMs, and how to check who has access.

*Applies to: AOS 7.x · Prism Central pc.7.x*
</div>

---

## Before you begin

- Connect a directory first. See [Authentication](../authentication/).
- Give roles to **groups**, not to people. Then you add and remove access in Active Directory.
- Prism Element and Prism Central have **separate** roles. Access in one gives nothing in the other.

```d2
direction: right

g: "Directory group"
pol: "Authorization policy" {
  role: "Role\nwhat they may do"
  scope: "Scope\non which clusters,\ncategories or projects"
}
pc: "Prism Central"
map: "Role mapping\n4 fixed roles"
pe: "Prism Element\nthe whole cluster"

g -> pol.role
pol.role -> pol.scope
pol.scope -> pc
g -> map
map -> pe
```

---

## Prism Element: four roles for the whole cluster

| Role | Can do |
|---|---|
| **Viewer** | Look, but not change anything |
| **Backup Admin** | Backup tasks |
| **Cluster Admin** | All administration, except managing user accounts |
| **User Admin** | All administration, **and** user accounts. This is the most powerful role |

These roles can't be limited to certain VMs. So keep Prism Element for the platform team, and let everyone else use Prism Central.

**Add a mapping:**

1. Go to **Settings → Role Mapping → New Mapping**.
2. Choose the directory, the type (**Group**) and the role.
3. Enter the group name exactly as it's written in Active Directory.
4. Save, and test with a member of the group.

```bash
ncli authconfig list-role-mappings name=<directory-name>
```

---

## Prism Central: roles

These are the built-in roles you'll need most. The [full list](https://portal.nutanix.com/page/documents/details?targetId=Nutanix-Security-Guide:ssp-ssp-built-in-roles-pc-r.html) has more than 50.

| Role | For |
|---|---|
| **Super Admin** | Everything, including who is an administrator. Give it to very few people |
| **Prism Admin** | Daily administration. Can't make other people administrators |
| **Prism Viewer** | Read-only access to everything, for example for auditors |
| **Virtual Machine Admin** | Full control of VMs |
| **Virtual Machine Operator** | Daily VM tasks |
| **Storage Admin** | Storage objects |
| **Network Infra Admin** / **VPC Admin** | Physical and overlay networks |
| **Flow Policy Author** | Firewall policies between VMs, without managing categories |
| **Disaster Recovery Admin** | Protection policies and recovery plans |
| **Backup Admin** | Backup operations. Use it for the backup product's account |
| **Project Manager** / **Project Admin** | Self-service. Project Manager replaces the older Self-Service Admin role |

**No role fits?** Create one under **Admin Center → IAM → Roles → Create Role → New Role**. Add the operations it needs, and accept the related operations that Prism suggests, otherwise some screens don't work. You can't change built-in roles, but you can duplicate them.

---

## Prism Central: give access

An **authorization policy** connects three things: a role, a scope and the people.

1. Go to **Admin Center → IAM → Authorization Policies → Create Authorization Policy**.
2. Choose one role.
3. Choose the scope:
    - **Full Access:** everything the role covers.
    - **Configure Access:** only certain clusters, categories or other objects.
4. Add the groups or users, and save.
5. Sign in as a test user. Check what they **can** do and what they **can't**.

!!! warning "Some objects don't follow a cluster or category limit"
    If you limit a policy to certain clusters or categories, objects that don't have those properties aren't included. Users may miss things they need. Nutanix has a list of these objects in the security guide.

### Example: operators for production VMs only

| Part | Value |
|---|---|
| Role | Virtual Machine Operator |
| Scope | Configure Access → VM → category `Environment: Production` |
| Who | Group `nutanix-prod-operators` |

A new VM is only covered **after** it gets the category. Add the category when you create the VM. Be careful who may change categories: a person who can change them can also change who has access.

---

## Categories and projects

| | Category | Project |
|---|---|---|
| What it is | A label such as `Environment: Production` | A group of resources and people, with quotas |
| Use it for | Policies: access, firewall, protection | Self-service for a team or a customer |

From pc.7.6, every category belongs to one project. Categories from older versions move to the Default Project and still work everywhere. Only categories of the Default Project can be shared with other projects.

---

## Check access regularly

Every three months:

- [ ] Compare **Super Admin** and **User Admin** with the list of people who should have them.
- [ ] Check the members of the mapped groups in Active Directory.
- [ ] Remove local accounts that nobody uses.
- [ ] Look at service accounts: who owns them, and do they still need these rights?
- [ ] Review the audit list in Prism Central for unexpected changes.

```bash
# Local users on a cluster
ncli user list

# SSH keys that give access to the CVMs
ncli cluster list-public-keys
```

SSH keys give access without a role. When an administrator leaves, remove their key too.

---

## Sources

- [Role mapping in Prism Element](https://portal.nutanix.com/page/documents/details?targetId=Nutanix-Security-Guide-v7_6:wc-security-role-permissions-wc-t.html)
- [Authorization policies](https://portal.nutanix.com/page/documents/details?targetId=Nutanix-Security-Guide-v7_6:mul-authorization-policy-iam-pc-c.html)
- [Categories per project](https://portal.nutanix.com/page/documents/details?targetId=Prism-Central-Admin-Center-Guide:ssp-project-scoped-categories-overview-c.html)

## See also

- [Nutanix — Authentication](../authentication/)
- [Nutanix — Hardening](../hardening/)
