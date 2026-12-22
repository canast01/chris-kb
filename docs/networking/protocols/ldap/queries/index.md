---
tags:
  - networking
description: "LDAP queries for Active Directory that work: filters, disabled accounts, nested groups, search scope, special characters and large results."
---
# LDAP Queries

<div class="kb-summary">
A query has a starting point, a depth, a filter, and a list of attributes. Keep all four small, and the search is fast.

*Applies to: Active Directory · OpenLDAP clients · Windows PowerShell with the ActiveDirectory module*
</div>

```d2
direction: right

b: "Base DN\nwhere to start"
s: "Scope\nhow deep"
f: "Filter\nwhich objects"
a: "Attributes\nwhich fields"
r: "Result"

b -> s -> f -> a -> r
```

The examples leave out the sign-in. Add `-x -H ldaps://dc01.corp.example.com -D "svc-ldap@corp.example.com" -W` to each `ldapsearch`.

## Filters

| Filter | Finds |
|---|---|
| `(sAMAccountName=jsmith)` | One user, by sign-in name |
| `(mail=*)` | Everything with a mail address |
| `(&(A)(B))` | Both conditions |
| <code>(&#124;(A)(B))</code> | One of the two |
| `(!(A))` | Not this one |
| `(&(objectCategory=person)(objectClass=user))` | People. `objectClass=user` alone finds computers too |

These need a special form in Active Directory:

| You want | Filter |
|---|---|
| Disabled accounts | `(userAccountControl:1.2.840.113556.1.4.803:=2)` |
| Enabled accounts | `(!(userAccountControl:1.2.840.113556.1.4.803:=2))` |
| Locked now | No simple filter. Use `Search-ADAccount -LockedOut` |
| Direct members of a group | `(memberOf=CN=Finance,OU=Groups,DC=corp,DC=example,DC=com)` |
| Members, nested groups included | `(memberOf:1.2.840.113556.1.4.1941:=CN=Finance,OU=Groups,DC=corp,DC=example,DC=com)` |

!!! note "There is no attribute `enabled`"
    PowerShell shows `Enabled`, but the directory doesn't have such a field. A filter with `(enabled=TRUE)` finds nothing, and you get no error.

## Examples

```bash
# One user, three fields
ldapsearch … -b "DC=corp,DC=example,DC=com" "(sAMAccountName=jsmith)" cn mail memberOf

# All enabled people with a mail address
ldapsearch … -b "OU=Users,DC=corp,DC=example,DC=com" \
  '(&(objectCategory=person)(objectClass=user)(mail=*)(!(userAccountControl:1.2.840.113556.1.4.803:=2)))' \
  sAMAccountName mail

# Members of a group
ldapsearch … -b "CN=Finance,OU=Groups,DC=corp,DC=example,DC=com" -s base member
```

Put the filter in **single** quotes. In double quotes, an interactive bash can replace the `!`.

```powershell
Get-ADUser jsmith -Properties mail, memberOf
Get-ADUser -Filter "Enabled -eq 'False'" | Select-Object Name, DistinguishedName
Get-ADUser -LDAPFilter "(mail=*@corp.example.com)" -Properties mail
Get-ADGroupMember "Finance" -Recursive
```

## Groups: what `memberOf` leaves out

- **Nested groups.** It only shows the direct ones.
- **The primary group**, normally "Domain Users".
- **Groups from other domains** in many cases.

So for permissions, use the filter with `1.2.840.113556.1.4.1941`, but on a small part of the directory, because it's slow.

## Scope

| Option | Searches |
|---|---|
| `-s base` | Only the object itself |
| `-s one` | One level below |
| `-s sub` | Everything below. This is the default |

## Large results

Active Directory returns at most 1,000 objects for each request (`MaxPageSize`). Then you get "Size limit exceeded (4)" and only a part. Ask for pages instead of raising the limit:

```bash
ldapsearch … -E pr=500/noprompt -b "DC=corp,DC=example,DC=com" "(objectCategory=person)" cn
```

`Get-ADUser` does this by itself. A group with more than 1,500 members has a second limit: `member` then comes in parts, such as `member;range=0-1499`. Many applications can't handle this and miss people.

## Special characters

These characters need a code in a filter:

| Character | Write |
|---|---|
| `*` | `\2a` |
| `(` | `\28` |
| `)` | `\29` |
| `\` | `\5c` |

!!! danger "User input in a filter"
    If your own program puts user input into a filter without these codes, a visitor can change the search (LDAP injection). Use the escape function of your LDAP library.

## Sources

- [Microsoft: Search filter syntax](https://learn.microsoft.com/en-us/windows/win32/adsi/search-filter-syntax)
- [Microsoft: LDAP policies such as MaxPageSize](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/view-set-ldap-policy-using-ntdsutil)
- [RFC 4515: LDAP search filters](https://www.rfc-editor.org/rfc/rfc4515)

## See also

- [Binds](../binds/index.md)
- [Ports: global catalog](../ports/index.md#global-catalog)
