---
tags:
  - azure
  - identity
description: "Azure identity: Entra ID, groups, roles, managed identities, Conditional Access and time-limited admin rights, with a list of what to set up first."
---
# Azure Identity

<div class="kb-summary">
Who may do what in Azure. People and applications sign in through Microsoft Entra ID, and roles decide what they can do.

*Applies to: Azure CLI 2.x*
</div>

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="entra-id/">
  <strong>Entra ID</strong>
  <span>The directory: users, guests, licenses, synchronization</span>
</a>

<a class="kb-card" href="groups/">
  <strong>Groups</strong>
  <span>Give access to groups, not to single people</span>
</a>

<a class="kb-card" href="rbac/">
  <strong>RBAC</strong>
  <span>Roles, scopes and who has access</span>
</a>

<a class="kb-card" href="privileged-identity-management/">
  <strong>Privileged Identity Management</strong>
  <span>Admin rights for some hours only</span>
</a>

<a class="kb-card" href="conditional-access/">
  <strong>Conditional Access</strong>
  <span>Second factor, devices, places, old protocols</span>
</a>

<a class="kb-card" href="managed-identities/">
  <strong>Managed Identities</strong>
  <span>Applications in Azure without a password</span>
</a>

<a class="kb-card" href="app-registrations/">
  <strong>App Registrations</strong>
  <span>Applications outside Azure, secrets, permissions</span>
</a>

<a class="kb-card" href="enterprise-applications/">
  <strong>Enterprise Applications</strong>
  <span>Single sign-on for software from other companies</span>
</a>

</div>

## In one picture

```d2
direction: down

who: "Person or app"
e: "Entra ID\n(who are you?)"
ca: "Conditional Access\n(from where, with what?)"
r: "Role\n(what may you do?)"
a: "Azure resource"

who -> e -> ca -> r -> a
```


## What to set up first

1. **Two emergency accounts**, so that you never lock yourself out. See [Entra ID](entra-id/index.md#emergency-accounts).
2. **A second factor for everybody**, and a method that resists phishing for administrators.
3. **Block old sign-in protocols.** They don't know a second factor.
4. **Few administrators.** Microsoft recommends fewer than five Global Administrators.
5. **Groups for every access**, and admin rights only for some hours.
6. **Managed identities** instead of passwords for applications.

## Sources

- [Best practices for Entra roles](https://learn.microsoft.com/entra/identity/role-based-access-control/best-practices)
- [Best practices for Azure roles](https://learn.microsoft.com/azure/role-based-access-control/best-practices)

## See also

- [Azure Security](../security/index.md)
- [Identity commands](../cli-reference/identity/index.md)
