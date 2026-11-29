---
tags:
  - netapp
  - security
description: "How to manage SnapCenter certificates and protect its data and backups."
---
# SnapCenter — Encryption

<div class="kb-summary">
How to manage SnapCenter certificates and protect its data and backups.

*Applies to: NetApp SnapCenter 6.2*
</div>
![SnapCenter — Encryption](../../../../../assets/storage-netapp-snapcenter-security-encryption.svg)

## Before you begin

- **Version:** check NetApp's docs for your SnapCenter version and plug-in. Some commands
  and menus may differ
- **Access:** use your own account, with only the access you need
- **Changes:** get approval, and make sure you have a tested backup
- **Testing:** these steps follow NetApp's docs, but **weren't run on a real server**

---

## Server certificate

These steps are for **Windows** servers. Linux uses different steps. On high-availability
setups, check every server and the load balancer.

1. Get a trusted certificate that includes its private key and the server's full name.
2. In IIS Manager, select the **SnapCenter** website, then **Bindings > https > Edit**.
   Choose the certificate.
3. Check it from another computer, **with certificate checks on**.
4. If you use MFA, update AD FS too. Check the plug-in hosts and run a test backup.

Don't restart the whole web server unless NetApp's steps say to, because jobs may be running.
Source: [NetApp's certificate steps](https://docs.netapp.com/us-en/snapcenter/install/task_configure_CA_certificate_with_snapcenter_site.html)

## Check plug-in certificates

Turn on checks in **Settings > Global Settings > CA Certificate Settings**. Use
`Get-SmCertificateSettings` to see the settings. The padlock on the Managed Hosts page shows
each host's status. **Yellow doesn't mean that the certificate was checked successfully**,
even though backups may still work. Source:
[certificate checks](https://docs.netapp.com/us-en/snapcenter/install/task_enable_ca_certificates_for_snapcenter.html)

## Repository and stored passwords

Protect the repository and its backups, because they contain sensitive settings. Use the
[repository steps](../../operations/backup-restore/#protect-the-snapcenter-repository).
The old claim about how SnapCenter encrypts stored passwords was **removed because it
hasn't been verified**. Ask NetApp, and test recovery on a separate server.

## Connections to ONTAP

NetApp lists both HTTPS (443) and HTTP (80). Use **HTTPS**, and find out why before you allow
port 80. SnapCenter can use different ONTAP APIs depending on the storage system and version,
so check before you turn one off.

## Backup data

Check encryption on **both the primary and secondary volumes**, and for data being copied:

- [ONTAP encryption](../../../ontap/security/encryption/)
- [SnapMirror encryption](../../../snapmirror/security/encryption/)

---

## See also

- [Snapcenter — Hardening](../hardening/)
- [Snapcenter — Authentication](../authentication/)
- [Snapcenter — Access Control](../access-control/)
