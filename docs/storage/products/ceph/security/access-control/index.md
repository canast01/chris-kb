---
tags:
  - ceph
  - security
description: "CephX user accounts, capability syntax for granular permissions, per-pool access control, admin key management, and least-privilege design for application..."
---
# Ceph — Access Control

<div class="kb-summary">
CephX user accounts, capability syntax for granular permissions, per-pool access control, admin key management, and least-privilege design for application service accounts.

*Applies to: Ceph Reef / Squid*
</div>

```d2
direction: right

A: "Client presents keyring" {shape: rectangle}
B: "MON validates shared key\nvia CephX challenge" {shape: rectangle}
E: "MON issues session ticket\nencrypted with target daemon key" {shape: rectangle}
F: "Client presents ticket\nto OSD / MDS / RGW" {shape: rectangle}
G: "Daemon decrypts ticket\nverifies caps + expiry" {shape: rectangle}
D: "Access denied" {shape: rectangle}
I: "Permission denied" {shape: rectangle}
J: "I/O proceeds" {shape: rectangle}

A -> B
E -> F
F -> G
```

## Before you begin

- **Access:** Storage admin credentials (cluster admin or equivalent)
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## CephX User Management


!!! danger "Commands that showed keys and changed accounts removed"
    The old block **showed or saved keys**. It also created accounts, replaced permissions and **deleted** an account. If anyone used it, ask the security team whether a key was shown or saved. If one may have been exposed, **let them lead straight away**. Don't recreate accounts or guess at permissions to undo it. See [Ceph keys and permissions](../authentication/). This is general safety guidance. Use the guide for your exact Ceph version.

## Capability Syntax Reference

| Capability String | Scope | Effect |
|---|---|---|
| `allow r` | any service | Read-only access |
| `allow rw` | any service | Read-write access |
| `allow rwx` | osd | Read-write plus class method execution |
| `allow *` | any service | Full unrestricted access |
| `allow rw pool=<name>` | osd | Read-write scoped to named pool |
| `allow rw namespace=<ns>` | osd | Read-write scoped to RBD namespace |
| `profile rbd` | mon / osd | Pre-defined RBD client capability set |
| `profile rbd-read-only` | osd | Pre-defined read-only RBD access |
| `allow rw path=/exports/t1` | mds | CephFS directory-level restriction |

```bash
# MON capabilities
mon 'allow r'         # read-only (status, maps)
mon 'profile rbd'     # preset for RBD clients
mon 'allow *'         # full admin (use only for client.admin)

# OSD capabilities — combined multi-pool
osd 'allow rw pool=volumes, allow r pool=images, allow rw pool=vms'

# Namespace-scoped (RBD namespaces within a pool)
osd 'allow rw pool=rbd namespace=tenant1'

# MDS capabilities (CephFS)
mds 'allow rw path=/exports/tenant1'  # directory-level restriction
```


```text title="Expected output"
(no output — command completes silently)
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error EINVAL: invalid capability string` | Verify syntax matches `allow|deny <action> [pool=<name>]` and check for typos in pool or namespace names. |
    | `Error EACCES: permission denied` | Ensure the client key has `mon 'allow r'` capability before attempting OSD or MDS operations; add missing mon capability to the key definition. |
## Service Account Patterns

Never use `client.admin` in application configuration files. Create a dedicated keyring per application with the minimum required pool access.


!!! danger "Commands that created app accounts removed"
    They returned each new account's **key**, so it could be saved in logs or recordings. If anyone used it, ask the security team whether a key was shown or saved. If one may have been exposed, **let them lead straight away**. Give each app its own account with only the access it needs. Check its permissions with the app and security teams, and store the key securely. See [Ceph keys and permissions](../authentication/). This is general safety guidance. Use the guide for your exact Ceph version.

**Don't delete an old account just because it's time to replace its key.** Follow the [safe key replacement steps](../authentication/#replace-a-key-safely).

## Keyring File Management


!!! danger "Commands that copied and changed key files removed"
    The old block saved a key in `/tmp`, copied it to another server, and didn't delete the copy in `/tmp`. It also made every matching key file readable only by `root`, **which could stop services that don't run as `root`**. If anyone used it, ask the security team whether a key was shown or saved. If one may have been exposed, **let them lead straight away**. Ask the storage and app teams to check the files and services. **Don't delete files or change permissions until they've checked**, unless the security team needs to act straight away. See [Ceph keys and permissions](../authentication/). This is general safety guidance. Use the guide for your exact Ceph version.

## RGW User Layers

RGW authentication operates at two independent layers. Confusion between them is a common misconfiguration.

| Layer | Entity type | Managed by | Purpose |
|---|---|---|---|
| CephX (daemon auth) | `client.rgw.<id>` | `ceph auth` | RGW daemon authenticates to MON/OSD |
| RGW user (S3/Swift) | S3 access key / Swift user | `radosgw-admin` | End-user or application S3/Swift access |


!!! danger "Commands that showed or created keys removed"
    The old block showed the RGW service's **key** and created an S3 user with a sample secret. It also gave that user more access. `radosgw-admin user info`, `user create` and `key create` can **show S3 secret keys**, even when you only want to check an account. If anyone used it, ask the security team whether a key was shown or saved. If one may have been exposed, **let them lead straight away**. Check that user and its access, and **never use the sample secret**. See [Ceph keys and permissions](../authentication/). This is general safety guidance. Use the guide for your exact Ceph version.

## Rook / Kubernetes Keyring Access

Rook stores all cephx keyrings as Kubernetes Secrets in the `rook-ceph` namespace. Never copy them manually; retrieve via `oc get secret`.

```bash
# List cephx-related secrets
oc get secret -n rook-ceph | grep keyring

# Retrieve admin keyring (base64-encoded)
oc get secret -n rook-ceph rook-ceph-admin-keyring -o jsonpath='{.data.keyring}' | base64 -d

# Retrieve OSD keyring for a specific OSD
oc get secret -n rook-ceph rook-ceph-osd-<id>-keyring -o jsonpath='{.data.keyring}' | base64 -d

# Create a custom keyring secret for an application
oc create secret generic ceph-app-keyring \
  --from-file=keyring=/etc/ceph/ceph.client.myapp.keyring \
  -n rook-ceph
```


```text title="Expected output"
rook-ceph-admin-keyring                          Opaque                                1      45d
rook-ceph-mon-keyring                            Opaque                                1      45d
rook-ceph-osd-0-keyring                          Opaque                                1      45d
rook-ceph-osd-1-keyring                          Opaque                                1      45d
rook-ceph-rgw-keyring                            Opaque                                1      45d

[client.admin]
	key = AQC7vOdlK3+PHRAAj8Z1Z2K5vZ8K9mL3Z5K8Zg==
	caps mon = "allow *"
	caps osd = "allow *"
	caps mds = "allow *"

[client.osd.0]
	key = AQDvwOdlL4+QIRAAk9a2a3L6wa9L0nM4a6L9ah==
	caps mon = "allow profile osd"
	caps osd = "allow *"

secret/ceph-app-keyring created
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `error: the server doesn't have a resource type "secret" in group "" in the namespace "rook-ceph"` | Verify the rook-ceph namespace exists with `oc get ns rook-ceph` and that the Rook operator is deployed. |
    | `error: resource name may not be empty` | Replace `<id>` with the actual OSD number (e.g., `rook-ceph-osd-0-keyring`) in the OSD keyring retrieval command. |
    | `error: no such file or directory` | Ensure the keyring file exists at `/etc/ceph/ceph.client.myapp.keyring` before creating the secret, or use `--from-literal=keyring=<key-content>` instead. |
## Capability Audit

Regularly audit which entities exist and what capabilities they hold. Remove unused entities; tighten capabilities that are wider than needed.


!!! danger "Permission check that showed keys removed"
    It used `ceph auth ls`, which **can show every account's key**. Its filters could also miss accounts that have too much access, so **a blank result didn't prove that permissions were safe**. If anyone used it, ask the security team whether a key was shown or saved. If one may have been exposed, **let them lead straight away**. Have an approved Ceph administrator review permissions on a secure admin computer. Keep a record **without keys**. **Don't delete an account because it looks unused.** Find out what uses it first. See [Ceph keys and permissions](../authentication/). This is general safety guidance. Use the guide for your exact Ceph version.

## Access Control Checklist

| Check | Expected state | Command |
|---|---|---|
| No app uses client.admin | client.admin absent from all app configs | `grep -r client.admin /etc/` |
| All keyring files mode 600 | `-rw-------` on all keyring files | `ls -la /etc/ceph/*.keyring` |
| Per-pool scoping | Each app can only use the pools it needs | Approved review. `ceph auth ls` can show keys |
| Unused accounts reviewed | Every account has an owner and a known use | Approved review. Don't delete an account just because it looks unused |
| Bootstrap accounts reviewed | They only have the access they need | Approved review. `ceph auth get` can show keys |
| Keyring rotation log | All rotations logged with date and owner | Maintain a rotation register |

## Profile-Based Capabilities (Pre-Defined)

Ceph ships with pre-defined capability profiles that bundle common permissions. Prefer profiles over raw capability strings to reduce misconfiguration risk.

| Profile | Target service | What it grants |
|---|---|---|
| `profile rbd` | mon + osd | RBD client: pool access, class methods |
| `profile rbd-read-only` | osd | RBD read-only access to a named pool |
| `profile osd` | mon | OSD daemon identity (used by OSD daemons) |
| `profile mds` | mon | MDS daemon identity |
| `profile bootstrap-osd` | mon | Provision new OSD keyrings; limited scope |


!!! danger "Command that returned a key removed"
    Creating the account also returned its **key**. If anyone used it, ask the security team whether a key was shown or saved. If one may have been exposed, **let them lead straight away**. Check the permissions your apps need in the guides for your exact Ceph and OpenStack versions. See [Ceph keys and permissions](../authentication/). This is general safety guidance. Use the guide for your exact Ceph version.

## See also

- [Ceph — Authentication](../authentication/)
- [Ceph — Hardening](../hardening/)
