---
tags:
  - ceph
  - security
description: "Make a Ceph cluster safer: update, limit the network, protect the admin key and the dashboard, and keep an audit log."
---
# Ceph — Hardening

<div class="kb-summary">
The most important steps to protect a Ceph cluster, in order.

*Applies to: Ceph Tentacle (20.2) and Umbrella (21.2), installed with cephadm*
</div>

```d2
direction: down

a: "1. Update Ceph"
b: "2. Close the network"
c: "3. Protect the admin key"
d: "4. Give each app\nits own account"
e: "5. Protect the dashboard"
f: "6. Send logs\nto another server"

a -> b
b -> c
c -> d
d -> e
e -> f
```

## Before you begin

- Write down the settings before you change them, and change one thing at a time
- Test on a test cluster. A wrong firewall rule can stop the whole cluster
- Keep a second session open on a server while you change the firewall or SSH

## 1. Update Ceph

Older versions let a simple account become an admin. **Do this first.** See [which release](../../operations/install-upgrade/index.md#which-release).

## 2. Close the network

Nobody on the internet or the office network should reach the Ceph servers directly.

| Port | For | Who may connect |
|---|---|---|
| 3300, 6789 | Monitors | Ceph servers and storage clients |
| 6800–7568 | OSD, manager, MDS | Ceph servers and storage clients |
| 443 | S3 | Your apps, through the load balancer |
| 8443 | Dashboard | Admins only |
| 9283 | Metrics | **Only the Prometheus server. It has no password** |
| 22 | SSH | Admins and the Ceph servers |

If you have a separate network for the OSDs, it should [not be reachable](https://docs.ceph.com/en/latest/rados/configuration/network-config-ref/) from other networks.

```bash
# Look first
firewall-cmd --get-active-zones
firewall-cmd --list-all
ss -tlnp

# Example: only the Prometheus server may read the metrics
firewall-cmd --permanent --add-rich-rule='rule family="ipv4" source address="10.0.5.20/32" port port="9283" protocol="tcp" accept'
firewall-cmd --reload
```

This rule only helps if port 9283 isn't already open for everyone. Look for it in `--list-all`.

## 3. Protect the admin key

The file `ceph.client.admin.keyring` gives full access, also to delete everything.

```bash
# Which servers get a copy? Look for the label _admin
ceph orch host ls

# Only root may read it
ls -l /etc/ceph/ceph.client.admin.keyring
```

- Keep the `_admin` label on as few servers as possible
- Never copy this key to a client, a script or a ticket
- cephadm logs in to all servers with SSH. [After the security update, replace that SSH key](https://docs.ceph.com/en/latest/security/CVE-2026-50152/)

## 4. Give each app its own account

An app gets only the pool that it needs. See [Access Control](../access-control/index.md). Some commands [show keys on the screen](../authentication/index.md#commands-that-show-keys), so read that part first.

Don't turn off the old connection method (msgr1) before you know that nothing uses it. Follow the [safe steps](../authentication/index.md#change-encryption-and-connection-settings-safely).

## 5. Protect the dashboard

```bash
# Use your own certificate
ceph dashboard set-ssl-certificate -i dashboard.crt
ceph dashboard set-ssl-certificate-key -i dashboard.key

# A user that can only look. Put the password in a file, not in the command
(umask 077; read -rs PW; printf '%s' "$PW" > pw.txt)      # type the password, then Enter
ceph dashboard ac-user-create monitoring -i pw.txt read-only
rm pw.txt

# Who has access, and where is it?
ceph dashboard ac-user-show
ceph mgr services                                        # must say https://
```

- Give each admin a personal account
- Not used? Turn it off: `ceph mgr module disable dashboard`

**An older version of this page put the password in the command.** If you did that, change the password: it may be in the history of the shell.

## 6. Keep an audit log

Ceph writes down which admin commands were run:

```bash
ceph log last 50 info audit
```

To [write logs to files](https://docs.ceph.com/en/latest/cephadm/operations/), so you can send them to your log server:

```bash
ceph config set global log_to_file true
ceph config set global mon_cluster_log_to_file true
```

They are in `/var/log/ceph/<cluster id>/`. Watch the free space. Keep a copy on another server: an attacker can delete local logs.

## Other points

| Point | How |
|---|---|
| Data sent to the Ceph project | Off unless you turn it on. Check with `ceph telemetry status`. Stop it with `ceph telemetry off` |
| Disks that leave the building | Use [encrypted OSDs](../encryption/index.md) |
| Clocks | All servers use the same time servers |
| Linux | Install security updates, one server at a time, in [maintenance mode](../../operations/procedures/index.md#maintenance-mode) |

**Don't try to turn off `rbd_support` or `pg_autoscaler`**, as the old page said. Ceph needs these modules and [refuses to disable them](https://docs.ceph.com/en/latest/mgr/administrator/).

## Verify

- [ ] A normal office computer can't reach ports 3300, 8443 and 9283
- [ ] `ceph health detail` shows no new warnings, and all clients still work
- [ ] The dashboard uses a trusted certificate
- [ ] The audit log arrives on the log server
- [ ] No app uses `client.admin`

## See also

- [Authentication](../authentication/index.md)
- [Encryption](../encryption/index.md)
