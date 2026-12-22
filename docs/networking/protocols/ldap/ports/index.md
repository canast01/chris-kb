---
tags:
  - networking
description: "LDAP ports explained: 389 with StartTLS, 636, and the global catalog on 3268 and 3269, with firewall rules and tests for Linux and Windows."
---
# LDAP Ports

<div class="kb-summary">
LDAP uses port 389, and 636 with TLS. For a search across a whole Active Directory forest, use 3268, or 3269 with TLS.

*Applies to: Active Directory · OpenLDAP*
</div>

```d2
direction: right

app: "Application"
dc: "Domain controller" {
  p636: "636: TLS from the start"
  p389: "389: plain, or TLS\nafter StartTLS"
}
gc: "Global catalog" {
  g3269: "3269: TLS from the start"
  g3268: "3268: plain, or TLS\nafter StartTLS"
}

app -> dc.p636: "one domain"
app -> dc.p389: "one domain"
app -> gc.g3269: "whole forest"
app -> gc.g3268: "whole forest"
```

## Ports

| Port | Name | Encrypted | Searches |
|---|---|---|---|
| TCP 389 | LDAP | Only after StartTLS, or with Kerberos sealing | One domain |
| TCP 636 | LDAPS | Yes, from the first byte | One domain |
| TCP 3268 | Global catalog | Only after StartTLS, or with Kerberos sealing | The whole forest |
| TCP 3269 | Global catalog with TLS | Yes | The whole forest |
| UDP 389 | Search for a domain controller | No | Windows clients use it to find one |

## 636 or StartTLS?

Both encrypt equally well. The difference is how it starts:

- **636** is encrypted from the start, so an application can't forget it by mistake.
- **StartTLS** begins without encryption on 389 and then switches. If the application goes on when the switch fails, the password is sent as readable text. So the application must **require** it.

```bash
# -ZZ stops if StartTLS fails. A single -Z goes on without encryption
ldapsearch -x -ZZ -H ldap://dc01.corp.example.com \
  -D "svc-ldap@corp.example.com" -W \
  -b "DC=corp,DC=example,DC=com" "(sAMAccountName=jsmith)" cn
```

Don't combine `ldaps://` with `-ZZ`. The connection is already encrypted there.

## Global catalog

Use it when users from several domains of a forest sign in to one application. With one domain, 636 is enough.

It holds only **some** attributes of each object. In particular, `memberOf` isn't complete: a global catalog from another domain doesn't know about membership in that domain's global and domain local groups. If the application needs groups, use universal groups, or ask the user's own domain.

```powershell
Get-ADForest | Select-Object -ExpandProperty GlobalCatalogs
```

## Firewall

An application only needs one of the ports, normally 636, to at least two domain controllers.

| From | To | Port |
|---|---|---|
| Application server | Domain controllers | TCP 636, or 3269 for the whole forest |

A **domain member** needs many more ports: DNS, Kerberos, SMB, RPC and others. The complete list is in Microsoft's article under Sources.

```bash
# RHEL as an OpenLDAP server
sudo firewall-cmd --permanent --add-service=ldaps
sudo firewall-cmd --reload
```

On a domain controller, Windows creates the rules during promotion. You don't have to add any.

## Test

```bash
nc -zv dc01.corp.example.com 636
openssl s_client -connect dc01.corp.example.com:636 -servername dc01.corp.example.com </dev/null
```

```powershell
Test-NetConnection dc01.corp.example.com -Port 636

# On the domain controller
Get-NetTCPConnection -State Listen -LocalPort 389,636,3268,3269 | Select-Object LocalAddress, LocalPort
```

A domain controller listens on 636 even **without** a certificate. The port is open then, but the TLS connection fails. So test with `openssl` too.

## Sources

- [Microsoft: Firewall ports for Active Directory](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/config-firewall-for-ad-domains-and-trusts)
- [OpenLDAP: ldapsearch](https://www.openldap.org/software/man.cgi?query=ldapsearch)

## See also

- [LDAP over TLS](../tls/index.md)
- [Binds](../binds/index.md)
