---
tags:
  - networking
description: "NFS versions compared: 3, 4.0, 4.1 and 4.2, with ports, locks, what happens when the server restarts, and how to turn off old versions."
---
# NFS Versions

<div class="kb-summary">
Use version 4.2 or 4.1: one port, built-in locks, and a clean recovery after a restart. Keep version 3 only for systems that need it.

*Applies to: Linux NFS servers and clients · storage systems with NFS*
</div>

```d2
direction: right

c3: "Client with\nversion 3"
s3: "Server" {
  r: "rpcbind 111"
  m: "mountd\nother port"
  l: "lockd and statd\nother ports"
  n: "nfs 2049"
}
c4: "Client with\nversion 4"
s4: "Server" {
  n: "nfs 2049\nmount, locks, data"
}

c3 -> s3.r: "1. which ports?"
c3 -> s3.m: "2. mount"
c3 -> s3.n: "3. data"
c3 -> s3.l: "4. locks"
c4 -> s4.n: "everything"
```

## Comparison

| | 3 | 4.0 | 4.1 | 4.2 |
|---|---|---|---|---|
| Ports | 2049, 111 and three more | 2049 | 2049 | 2049 |
| Locks | Separate service | Built in | Built in | Built in |
| Repeated requests are recognized safely | No | No | Yes (sessions) | Yes |
| Server can call the client back | – | Needs a port on the client | Same connection | Same connection |
| Several storage servers in parallel (pNFS) | No | No | Yes, if the server supports it | Yes |
| Copy on the server without the network | No | No | No | Yes |
| Tool for access lists on the client | `getfacl` | `nfs4_getfacl` | `nfs4_getfacl` | `nfs4_getfacl` |

Version 4.0 has no advantage over 4.1. Skip it.

pNFS isn't something that you just turn on. It needs a storage system that offers it. A normal Linux server sends all data itself.

## Which version is in use?

```bash
# Client: look for vers=
nfsstat -m

# Server: what it offers
sudo cat /proc/fs/nfsd/versions
```

In this output, `+4.2` means on and `-3` means off. Without `vers=`, a Linux client starts with 4.2 and goes down until the server agrees.

## Turn off version 3 on the server

Check first that nobody uses it:

```bash
nfsstat -s -3            # the counters must not grow
```

```text
# /etc/nfs.conf
[nfsd]
vers3=n
vers4.0=n
vers4.1=y
vers4.2=y
```

```bash
sudo systemctl restart nfs-server
sudo cat /proc/fs/nfsd/versions
```

On RHEL, you can turn off the helper services too, if nothing else on the server uses them:

```bash
sudo systemctl mask --now rpc-statd.service rpcbind.service rpcbind.socket
```

After that, `showmount -e` doesn't work any more. That's normal: it uses the version 3 services.

## If you need version 3 through a firewall

Its helper services use changing ports. Give them fixed ones, then open these and 111 and 2049:

```text
# /etc/nfs.conf
[mountd]
port=20048
[statd]
port=32765
[lockd]
port=32803
udp-port=32769
```

## When the server restarts

- **Version 4:** clients wait. After the start, they have some time, 90 seconds by default on Linux, to get their locks back. Nobody gets new locks in that time, so programs seem to hang for a moment. That's normal.
- **Version 3:** the server tells clients through a separate service (statd). If a firewall blocks it, locks can stay behind or get lost.

## Sources

- [nfs(5): mount options](https://man7.org/linux/man-pages/man5/nfs.5.html)
- [RFC 8881: NFS 4.1](https://www.rfc-editor.org/rfc/rfc8881)
- [RFC 7862: NFS 4.2](https://www.rfc-editor.org/rfc/rfc7862)
- [Red Hat: Configure an NFSv4-only server](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/10/storage-configuring_an_nfsv4_only_server)

## See also

- [Mounts](../mounts/index.md)
- [Permissions](../permissions/index.md)
