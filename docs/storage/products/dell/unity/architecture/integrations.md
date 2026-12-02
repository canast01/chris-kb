---
tags:
  - architecture
  - dell
description: "Integrations reference covering Integration Map, VMware Integration, Backup Integration, CloudIQ Monitoring, Active Directory and 1 more sections."
---
# Unity — Integrations

<div class="kb-summary">
Integrations reference covering Integration Map, VMware Integration, Backup Integration, CloudIQ Monitoring, Active Directory and 1 more sections.

*Applies to: Unity XT*
</div>

!!! danger "Don't rely on the Unity commands on this page"
    Some of the commands use paths that **aren't in Dell's *Unity Unisphere CLI User Guide* (version 5.5.5, Rev. A19, September 2026)**. Other versions weren't checked. Even when a path is in the guide, the options and sample output here may be wrong. If a health check or script ignores an error, a problem can look healthy. **Don't copy commands or scripts from this page.** Use Unisphere or Dell's guide for your version.

![Unity — Integrations](../../../../../assets/storage-dell-unity-architecture-integrations.svg)

## Integration Map

![Integration Map](../../../../../assets/storage-dell-unity-architecture-integrations-mermaid-svg.svg)

## VMware Integration

Unity XT integrates with VMware vSphere via multiple paths:

**VASA Provider (vVols)**

Unity includes an embedded VASA provider that enables VMware Virtual Volumes (vVols). Register the VASA provider in vCenter under **Storage > Storage Providers**. Use the Unity management IP and credentials. With vVols, each VMDK gets its own Unity LUN, enabling per-VM snapshot and replication policies.

**NFS and VMFS Datastores**

- NFS datastores: create a Unity filesystem and NFS export, then add the NFS datastore in vCenter. Use NFS v3 or v4.1.
- VMFS datastores: provision a Unity LUN over FC or iSCSI and add it as a VMFS datastore in vCenter.
- Enable VAAI (VMware APIs for Array Integration) — Unity supports VAAI for hardware offload of VMFS clone, zero, and lock operations.

**Unity Plugin for vCenter**

Install the Dell Unity vCenter plugin to provision Unity storage directly from the vCenter UI without switching to Unisphere.

## Backup Integration

| Backup Tool | Integration Method | Notes |
|---|---|---|
| Veeam Backup & Replication | Unity storage snapshot integration (Veeam Storage Snapshots) | Veeam triggers Unity snapshots at backup time; requires Veeam Enterprise or higher |
| CommVault | Unity snapshot API integration via IntelliSnap | Configure Unity array in CommVault as an IntelliSnap-capable array |
| Veritas NetBackup | NetBackup Snapshot Manager with Unity snapshot support | Configure Unity as a snapshot array in NetBackup Snapshot Manager |
| Generic NDMP | Unity NAS servers support NDMP for file-level backup | Use any NDMP-compatible backup tool; configure NDMP on the NAS server via `uemcli /net/nas/ndmp` |

## CloudIQ Monitoring

Unity XT registers with Dell CloudIQ automatically when a Secure Connect Gateway (SCG) is deployed and connected. CloudIQ provides health scores, capacity forecasting, and proactive alerts for Unity.

Configuration steps:

1. Deploy the SCG virtual appliance and configure it with your Dell account.
2. In the SCG web UI, add the Unity array using its management IP and credentials.
3. The Unity array appears in CloudIQ within 15–30 minutes after SCG registration.
4. SupportAssist must be enabled on Unity (Unisphere > **Settings > SupportAssist**) for CloudIQ telemetry collection.

## Active Directory

Unity supports LDAP/AD integration for two distinct purposes:

| Integration | Purpose | Configuration |
|---|---|---|
| Unisphere AD authentication | Admin users log in to Unisphere with AD credentials | Unisphere: **Settings > Access > Directory Services** |
| NAS server AD domain join | CIFS/SMB shares use AD for share permissions and Kerberos auth | `uemcli /net/nas/ad join` per NAS server |

For CIFS/SMB, each NAS server must be independently joined to the AD domain with a machine account in the appropriate OU. Ensure the NAS server's DNS is configured to resolve the domain controllers.

## REST API

Unisphere for Unity exposes a REST API for all management operations. Use it for automation and integration with ITSM and monitoring tools.

```bash
CA=/path/to/sp-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Base URL
https://<sp-ip>/api/types/

# Authenticate (session-based — returns a cookie for subsequent requests)
curl -c cookie.txt -b cookie.txt --cacert "$CA" -u admin \
  -X GET "https://<sp-ip>/api/instances/system/0"

# List all storage pools
curl -c cookie.txt -b cookie.txt --cacert "$CA" \
  -X GET "https://<sp-ip>/api/types/pool/instances?fields=name,sizeTotal,sizeUsed,health"

# List all LUNs
curl -c cookie.txt -b cookie.txt --cacert "$CA" \
  -X GET "https://<sp-ip>/api/types/lun/instances?fields=name,sizeTotal,pool,health"
```


```text title="Expected output"
{
  "content": [
    {
      "id": "0",
      "model": "Unity 380",
      "serialNumber": " UNIDOS1234567890",
      "softwareVersion": "5.1.0.0.5.007",
      "health": {
        "value": 0
      }
    }
  ]
}
{
  "content": [
    {
      "id": "pool_1",
      "name": "pool_ssd_tier1",
      "sizeTotal": 10995116277760,
      "sizeUsed": 7516192522240,
      "health": {
        "value": 0
      }
    },
    {
      "id": "pool_2",
      "name": "pool_sata_tier2",
      "sizeTotal": 54975581388800,
      "sizeUsed": 32985348923392,
      "health": {
        "value": 0
      }
    }
  ]
}
{
  "content": [
    {
      "id": "sv_1",
      "name": "lun_prod_db01",
      "sizeTotal": 1099511627776,
      "pool": {
        "id": "pool_1"
      },
      "health": {
        "value": 0
      }
    },
    {
      "id": "sv_2",
      "name": "lun_prod_db02",
      "sizeTotal": 549755813888,
      "pool": {
        "id": "pool_1"
      },
      "health": {
        "value": 0
      }
    },
    {
      "id": "sv_3",
      "name": "lun_archive_tier2",
      "sizeTotal": 10995116277760,
      "pool": {
        "id": "pool_2"
      },
      "health": {
        "value": 0
      }
    }
  ]
}
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `{"error":401,"message":"Unauthorized"}` | Verify the admin credentials and ensure the password does not contain special characters that need escaping; use single quotes around the password string. |
    | `curl: (7) Failed to connect to <sp-ip> port 443: Connection refused` | Confirm the SP IP address is correct and reachable on the network, and verify the Unity management interface is running with `telnet <sp-ip> 443`. |
The API supports basic auth and session (cookie) auth. Use session auth for scripts that make multiple API calls to avoid authenticating on each request. The full API reference is available in Unisphere under **Help > REST API Reference**.

---

## See also

- [Unity — How It Works](../how-it-works/)
- [Unity — Design Standards](../design-standards/)
