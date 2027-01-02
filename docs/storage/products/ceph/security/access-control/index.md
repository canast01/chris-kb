---
tags:
  - ceph
  - security
description: "Who may do what in Ceph: one account for each program, with the smallest rights that work."
---
# Ceph — Access Control

<div class="kb-summary">
One account for each program, with the smallest rights that work.

*Applies to: Ceph Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "One account\nfor each program"
b: "Only its pool\nor folder"
c: "Once a year:\nstill needed?"
a -> b -> c
```
## Before you begin

- **Access:** a node with the admin key
- **Way back:** keep a second way to sign in. Wrong rights can lock you out
- **Read first:** [which commands show keys](../authentication/index.md#commands-that-show-keys)

## Which Rights?

| Program | Rights |
|---|---|
| VMs, Kubernetes (RBD) | `mon 'profile rbd' osd 'profile rbd pool=<pool>' mgr 'profile rbd pool=<pool>'` |
| The same, only reading | `mon 'profile rbd' osd 'profile rbd-read-only pool=<pool>' mgr 'profile rbd-read-only pool=<pool>'` |
| One folder in CephFS | use `ceph fs authorize`, see below |
| Monitoring | `mon 'allow r' mgr 'allow r'` |
| S3 users | none here. See below |

- **Use the profiles.** For RBD, `allow rw` isn't enough
- `allow *` is only for `client.admin`
- **Never give a program `client.admin`**

## Make an Account

This site shows **no commands to copy** for it. They print the new key, and one wrong word can give too many rights.

1. Choose the rights from the table above.
2. Use Ceph's own steps: [for RBD and others](https://docs.ceph.com/en/latest/rados/operations/user-management/#managing-users), [for a CephFS folder](https://docs.ceph.com/en/latest/cephfs/client-auth/).
3. Write the key to a file with `-o`, after `umask 077`. Then it isn't on the screen.
4. Bring the file to the server with `scp`, and delete your copy.
5. There, only the account that runs the program may read it. That isn't always `root`.

!!! danger "`ceph auth caps` replaces all rights"
    What you don't write again is gone. [How to change rights safely](../authentication/index.md#change-permissions-safely).

## S3 Users Are Something Else

| | Ceph account | S3 user |
|---|---|---|
| Example | `client.rgw.…` | `backup-app` |
| For | services and RBD/CephFS clients | programs that use S3 |
| Made with | `ceph auth` | `radosgw-admin user create` |

`radosgw-admin user create` and `user info` **show the secret key**. Don't run them where the screen is recorded.

## Kubernetes (Rook)

Rook keeps Ceph's keys in Kubernetes secrets. Whoever may read secrets in `rook-ceph` **has the whole cluster**. Base64 isn't encryption.

```bash
# Only names, no content
kubectl get secrets -n rook-ceph -o name
# May this account read them?
kubectl auth can-i get secrets -n rook-ceph --as <account>
```

## Check Once a Year

- [ ] Each account has an owner, and is still used
- [ ] No program uses `client.admin`
- [ ] No account has `allow *`, apart from the admin
- [ ] Key files: only the right account can read them

Ceph's list of accounts shows the rights, **but also all keys**. So let a Ceph admin do this, on a safe computer, and only write down the names and the rights.

An unused account? Ask its owner before you delete it.

## See also

- [Ceph — Authentication](../authentication/index.md)
- [Ceph — Hardening](../hardening/index.md)
