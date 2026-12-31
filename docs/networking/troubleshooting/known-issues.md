---
tags:
  - networking
  - troubleshooting
search:
  boost: 1.5
description: "Known issues for each network protocol: DNS, NFS, SMB, iSCSI, Fibre Channel, TLS and LDAP, and how to find the right page."
---
# Networking — Known Issues Reference

<div class="kb-summary">
Known problems and error codes, one page for each protocol.

*Applies to: DNS, NFS, SMB, iSCSI, Fibre Channel, TLS and LDAP*
</div>

## Before you begin

Write down the **exact error text**, the time, and which computers have the problem.

## Which page?

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
q: "What does the\nerror talk about?"
n: "A name:\nDNS"
c: "A certificate:\nTLS"
l: "A login:\nLDAP"
s: "A share or disk:\nsee the table"
q -> n
q -> c
q -> l
q -> s
```

| The error says | Page |
|---|---|
| `NXDOMAIN`, `SERVFAIL`, *unknown host* | [DNS](../protocols/dns/troubleshooting/known-issues.md) |
| *certificate expired*, *unknown authority*, *handshake failure* | [TLS](../protocols/tls/troubleshooting/known-issues.md) |
| *Invalid credentials (49)*, *Can't contact LDAP server* | [LDAP](../protocols/ldap/troubleshooting/known-issues.md) |
| *Stale file handle*, *access denied by server while mounting* | [NFS](../protocols/nfs/troubleshooting/known-issues.md) |
| `STATUS_ACCESS_DENIED`, *network path was not found* | [SMB](../protocols/smb/troubleshooting/known-issues.md) |
| *login failed*, *no active sessions* | [iSCSI](../protocols/iscsi/troubleshooting/known-issues.md) |
| Link down, CRC errors, paths lost | [Fibre Channel](../protocols/fibre-channel/troubleshooting/known-issues.md) |

## See also

- [Networking — Troubleshooting](index.md)
- [Network connection problems](network-connectivity/index.md)
