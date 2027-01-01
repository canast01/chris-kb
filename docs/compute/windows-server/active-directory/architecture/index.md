---
tags:
  - architecture
  - windows
description: "Windows Server Active Directory forest with multi-site domain controllers, Kerberos authentication, LDAP directory services, and FSMO role delegation across primary and replica DCs."
---
# Active Directory — Architecture

<div class="kb-summary">
Windows Server Active Directory forest with multi-site domain controllers, Kerberos authentication, LDAP directory services, and FSMO role delegation across primary and replica DCs.

*Applies to: Active Directory (Windows Server 2019 / 2022)*
</div>

![Active Directory — Architecture — Diagram](../../../../assets/compute-windows-server-active-directory-architecture-diagram.svg)

!!! warning "Diagram removed: don't use old copies"
    The diagram that was here had lost some of its labels or arrows, so it could be misleading. **Don't use saved or printed copies of it to plan or make changes.** Check the vendor's guide for your exact version instead.

![Active Directory Architecture](../../../../assets/active-directory-architecture-overview.svg)

<div class="kb-grid kb-grid-3">

<a class="kb-card" href="how-it-works/">
  <strong>How It Works</strong>
  <span>Forest hierarchy, FSMO roles, Kerberos auth, replication topology, and LDAP flows.</span>
</a>

<a class="kb-card" href="integrations/">
  <strong>Integrations</strong>
  <span>Integration with other platforms and external systems.</span>
</a>

<a class="kb-card" href="design-standards/">
  <strong>Design Standards</strong>
  <span>Sizing guidelines, design standards, and best practices.</span>
</a>

<a class="kb-card" href="ports/">
  <strong>Ports</strong>
  <span>Firewall ports for clients, apps, domain controllers and admin tools.</span>
</a>

</div>

## The Five Special Roles

Only one domain controller at a time has each of these jobs. See [how it works](how-it-works.md#the-five-special-roles).

| Role | One per | Where to put it |
|---|---|---|
| PDC emulator | Domain | A fast, reliable DC at the main site |
| RID master | Domain | The same DC |
| Infrastructure master | Domain | Any DC, if all DCs are global catalogs |
| Schema master | Forest | A DC in the first domain |
| Domain naming master | Forest | The same DC as the schema master |

