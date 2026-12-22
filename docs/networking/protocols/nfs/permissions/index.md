---
tags:
  - networking
description: "NFS permissions explained: user numbers, root squash, the 16-group limit, files owned by nobody, access lists, and Kerberos."
---
# NFS Permissions

<div class="kb-summary">
By default, NFS compares **numbers**, not names. If a user has the number 1001 on the client, the server gives them the files of its own number 1001, whoever that is.

*Applies to: Linux NFS servers and clients (RHEL 9 and 10, Ubuntu 22.04 and later)*
</div>

```d2
direction: down

r: "Request with\nuser number 1001"
e: "Is the client allowed\nin the export?" {shape: diamond}
z: "Is it root (0)?" {shape: diamond}
n: "Becomes nobody\n(root_squash)"
f: "Do the file rights\nallow 1001?" {shape: diamond}
ok: "Access"
no: "Permission denied"

r -> e
e -> no: "No"
e -> z: "Yes"
z -> n: "Yes"
n -> f
z -> f: "No"
f -> ok: "Yes"
f -> no: "No"
```

## Compare the numbers

```bash
# On both sides
id jsmith
ls -ln /srv/projects       # server
ls -ln /mnt/projects       # client
```

If the numbers differ, take users from a central directory (Active Directory or FreeIPA, with SSSD). With SSSD and Active Directory, use the same `ldap_id_mapping` setting on all hosts, or each one can calculate other numbers.

!!! warning "Don't just change a number"
    `usermod -u` changes the files in the home directory only. All other files keep the old number, and they belong to whoever gets that number next.

## Files belong to "nobody"

There are two different reasons:

| When | Reason | Solution |
|---|---|---|
| **New** files belong to nobody | You write as root, and `root_squash` changes that | Write as a normal user |
| **All** files look like nobody | Names can't be translated (Kerberos, or a server that sends names) | Same `Domain` in `/etc/idmapd.conf` on both sides |

With the normal setting `sec=sys` between Linux systems, version 4 sends numbers too. Then `/etc/idmapd.conf` isn't used, and changing it has no effect.

```bash
# Y = numbers are used with sec=sys (default)
cat /sys/module/nfs/parameters/nfs4_disable_idmapping

# After a change in /etc/idmapd.conf, on the client
sudo nfsidmap -c
```

## More than 16 groups

With `sec=sys`, a request can only carry 16 groups. A user in 20 groups gets "Permission denied" in some folders, and it looks random. Let the server look up the groups itself:

```text
# /etc/nfs.conf on the server
[mountd]
manage-gids=y
```

```bash
sudo systemctl restart nfs-server
```

The server then has to know all users and groups. Kerberos doesn't have this limit of 16.

## Access lists

The version decides which tool works on the **client**:

| Version | Tool on the client |
|---|---|
| 3 | `getfacl`, `setfacl` |
| 4 | `nfs4_getfacl`, `nfs4_setfacl` (package `nfs4-acl-tools`) |

`getfacl` shows only the normal rights on a version 4 mount, even if there is a list. On the server, the usual `getfacl` always works:

```bash
sudo setfacl -m g:projects:rwx /srv/projects          # existing folder
sudo setfacl -d -m g:projects:rwx /srv/projects       # everything new below it
getfacl /srv/projects
```

## Kerberos

With Kerberos, the server doesn't trust the client any more. Each user proves who they are.

| Setting | Proves the user | Detects changes | Encrypts |
|---|---|---|---|
| `sec=sys` | No | No | No |
| `sec=krb5` | Yes | No | No |
| `sec=krb5i` | Yes | Yes | No |
| `sec=krb5p` | Yes | Yes | Yes |

You need:

1. A Kerberos domain (FreeIPA or Active Directory) with both servers in it.
2. A key for `nfs/<full server name>` in `/etc/krb5.keytab` **on the server**, and a host key on the client.
3. Clocks that differ by less than 5 minutes.
4. The setting on both sides:

```bash
# Server: /srv/secure 192.168.10.0/24(rw,sync,sec=krb5p)
sudo klist -k /etc/krb5.keytab | grep nfs/

# Client
sudo systemctl status rpc-gssd
sudo mount -t nfs -o sec=krb5p nfs01.example.com:/srv/secure /mnt/secure
```

A user without a valid ticket gets "Permission denied", even as the owner of the files. For services that run at night, plan a keytab of their own.

## Sources

- [exports(5): User ID mapping](https://man7.org/linux/man-pages/man5/exports.5.html)
- [rpc.mountd(8): manage-gids](https://www.man7.org/linux/man-pages/man8/rpc.mountd.8.html)
- [nfs4_getfacl(1)](https://www.man7.org/linux/man-pages/man1/nfs4_getfacl.1.html)
- [Red Hat: NFSv4 and ID mapping](https://access.redhat.com/articles/2252881)

## See also

- [Exports](../exports/index.md)
- [NTP](../../ntp/index.md)
