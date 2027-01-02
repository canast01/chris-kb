---
title: NFS
tags:
  - networking
description: "NFS explained: share folders between Linux servers, which version to use, a first share in five steps, and what to plan before you start."
---

# NFS

<div class="kb-summary">
NFS lets Linux and Unix servers, and ESXi, use a folder on another server as if it were local. Use version 4.1 or later, and remember that by default the server trusts the client about who the user is.

*Applies to: RHEL 9 and 10 · Ubuntu 22.04 and later · storage systems with NFS*
</div>

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="exports/"><strong>Exports</strong><span>Share a folder, and decide who may use it.</span></a>
<a class="kb-card" href="mounts/"><strong>Mounts</strong><span>Use it on a client, now and after a restart.</span></a>
<a class="kb-card" href="permissions/"><strong>Permissions</strong><span>User numbers, root, groups and Kerberos.</span></a>
<a class="kb-card" href="versions/"><strong>Versions</strong><span>3, 4.0, 4.1 and 4.2, and their ports.</span></a>
<a class="kb-card" href="troubleshooting/"><strong>Troubleshooting</strong><span>Hanging mounts, stale handles, access denied.</span></a>
</div>

## In one picture

```d2
direction: down

app: "Program\nopens a file"
cl: "NFS client\ncache in memory"
srv: "NFS server\nTCP 2049"
exp: "Export list\nwho may do what"
fs: "File system\nowner and rights"

app -> cl
cl -> srv: "request with user number"
srv -> exp: "1. is this client allowed?"
srv -> fs: "2. is this user allowed?"
```


## First share in five steps

```bash
# Server (RHEL)
sudo dnf install nfs-utils
sudo mkdir -p /srv/projects
echo '/srv/projects 192.168.10.0/24(rw,sync)' | sudo tee -a /etc/exports
sudo systemctl enable --now nfs-server
sudo exportfs -ra && sudo exportfs -v
sudo firewall-cmd --permanent --add-service=nfs && sudo firewall-cmd --reload
```

```bash
# Client
sudo dnf install nfs-utils          # Ubuntu: sudo apt install nfs-common
sudo mkdir -p /mnt/projects
sudo mount -t nfs nfs01.example.com:/srv/projects /mnt/projects
nfsstat -m                          # shows the version in use
```

## Plan before you start

| Question | Recommendation |
|---|---|
| Which version? | 4.2 or 4.1. See [Versions](versions/index.md) |
| Who may mount it? | Only the servers that need it, never `*` for writing |
| Same user numbers everywhere? | Yes, from a central directory. See [Permissions](permissions/index.md) |
| Is the network trusted? | If not, use Kerberos with encryption (`sec=krb5p`) |
| What if the server is down? | Programs **wait** until it's back. That protects your data |

!!! warning "NFS isn't a backup and isn't encrypted by default"
    With the normal setting (`sec=sys`), everyone on the network path can read the data, and a client with root rights can pretend to be any user.

## Everyday commands

| Command | Where | Shows |
|---|---|---|
| `nfsstat -m` | Client | Mounts with version and all options |
| `exportfs -v` | Server | Active exports with all options |
| `nfsstat -s` | Server | Counters for each operation |
| `showmount -e <server>` | Client | Exports. Only works if the server offers version 3 |
| `nfsiostat 5` | Client | Speed and waiting time for each mount |

## Sources

- [nfs(5): mount options](https://man7.org/linux/man-pages/man5/nfs.5.html)
- [exports(5)](https://man7.org/linux/man-pages/man5/exports.5.html)
- [Red Hat: Deploying an NFS server](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/configuring_and_using_network_file_services/deploying-an-nfs-server_configuring-and-using-network-file-services)
