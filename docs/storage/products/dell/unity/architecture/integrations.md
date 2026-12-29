---
tags:
  - architecture
  - dell
description: "How Dell Unity XT works with VMware, backup tools, CloudIQ, Active Directory and scripts, with the VASA address and REST API rules."
---
# Unity — Integrations

<div class="kb-summary">
How Unity works with VMware, backup tools, CloudIQ, Active Directory and scripts.

*Applies to: Unity XT, OE 5.x*
</div>

!!! note "What was checked"
    The `uemcli` commands come from Dell's *Unity Unisphere CLI User Guide* (version 5.5.5). Other facts come from Dell's guides and articles, some read as copies or excerpts. Nothing here was run on a real array.

```d2
direction: down
vm: "VMware vCenter"
bak: "Backup tool"
ad: "Active Directory"
scr: "Your scripts"
uni: "Unity XT"
gw: "Secure Connect Gateway"
ciq: "CloudIQ"
vm -> uni: "VASA, VAAI, datastores"
bak -> uni: "snapshots or NDMP"
uni -> ad: "sign-in and SMB shares"
scr -> uni: "REST API"
uni -> gw -> ciq
```

## VMware

| Feature | What it does | Notes |
|---|---|---|
| **VMFS datastores** | LUNs over Fibre Channel or iSCSI | Give access to every host in the cluster |
| **NFS datastores** | Unity file systems shared to ESXi | Use a NAS server on a redundant network |
| **VAAI** | Lets the array do heavy work, such as copying | Check support for your versions |
| **VASA** | Tells vCenter what the storage can do. vVols need it | Address below |
| **VAI** | Shows ESXi hosts and VMs inside Unisphere | **Access > VMware** in Unisphere |

To add Unity as a storage provider in vCenter, Dell gives this address:

```text
https://<management-address>:8443/vasa/version.xml
```

Use an account with the **Administrator** or **VMware Administrator** role. The second has fewer rights, so prefer it.

**Before you design with vVols,** check VMware's plans for them in your vSphere version.

## Backup

| Way | How it works | Check |
|---|---|---|
| **Array snapshots** | The backup tool asks Unity for a snapshot, then copies from it | That your tool's version supports your Unity OE version |
| **3-way NDMP** | File backups go over the network | Works on every OE version in Dell's article |
| **2-way NDMP** | File backups go over Fibre Channel to tape or virtual tape | Needs OE **4.4 or later**, and a **switch**. Direct cables aren't supported |

You turn NDMP on in the NAS server's properties, on the **Protection & Events** tab.

**A snapshot on the same array isn't a backup.** Keep a copy somewhere else, and test a restore.

## CloudIQ

CloudIQ is now called Dell AIOps. Unity sends its data through Secure Connect Gateway, or straight to Dell. **You set this up on the Unity system**, in its support settings. SupportAssist needs OE **5.3 or later**, and isn't for UnityVSA.

See [CloudIQ — Deploy](../../cloudiq/deploy/index.md).

## Active Directory

There are **two separate** uses, and you set up each one on its own:

| Use | Where |
|---|---|
| Admins sign in to Unisphere with their directory account | Directory services in the Unisphere settings. See [Authentication](../security/authentication.md) |
| Users open SMB shares | Each NAS server joins the domain itself |

For SMB, the NAS server needs working DNS, and its clock must match the domain controllers. A difference of more than 5 minutes stops Kerberos sign-in.

## REST API

Two rules catch most people out:

- Every request needs the header `X-EMC-REST-CLIENT: true`
- A request that **changes or deletes** something also needs the `EMC-CSRF-TOKEN` header. You get the token from an earlier read

This example only reads. `curl` asks for the password, so it isn't saved in your command history.

```bash
CA=/path/to/ca.pem   # the CA that signed the array's certificate
curl --cacert "$CA" -u '<read-only-user>' \
  -H 'X-EMC-REST-CLIENT: true' -H 'Accept: application/json' \
  'https://<management-address>/api/types/pool/instances?compact=true&fields=id,name'
```

```text title="Expected output"
Output varies by version. A blank result isn't a pass.
```

If the certificate isn't trusted, **don't turn the check off**. Fix the certificate or the CA file.

## Verify

- vCenter shows the storage provider as online
- A test restore worked, from each backup way you use
- Unity is in CloudIQ, with a recent Last Contact Time
- API scripts use a read-only account unless they need more

## See also

- [Ports](ports.md)
- [How It Works](how-it-works.md)
- [Authentication](../security/authentication.md)
- [Backup & Restore](../operations/backup-restore.md)
