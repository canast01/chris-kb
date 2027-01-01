---
tags:
  - internals
  - vmware
description: "VMware Certificate Authority (VMCA) issues all vCenter machine SSL and solution user certificates. STS signing certificates are separate and have their own renewal path."
---
# Certificate Chain

<div class="kb-summary">
VMware Certificate Authority (VMCA) issues all vCenter machine SSL and solution user certificates. STS signing certificates are separate and have their own renewal path. Expired STS certificates cause total SSO authentication failure — the most critical certificate incident in a vSphere environment.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
direction: right

r: "Root certificate\nVMCA itself, or your enterprise CA" {shape: rectangle}
v: "VMCA\nbuilt into vCenter" {shape: rectangle}
m: "Machine SSL\nvCenter on port 443" {shape: rectangle}
s: "Solution users\nvpxd, vsphere-webclient, wcp" {shape: rectangle}
e: "ESXi host certificates" {shape: rectangle}
t: "STS signing certificate\nsigns sign-in tokens" {shape: rectangle}

r -> v
v -> m
v -> s
v -> e
v -> t
```

## VMCA: VMware Certificate Authority

VMCA is embedded in vCenter Server (before vSphere 7 it could also run on a separate Platform Services Controller). It acts as an internal CA:

- Issues all machine SSL certificates (vCenter FQDN cert used for port 443/636/8443).
- Issues solution user certificates (service-to-service authentication within the vCenter stack).
- Issues per-ESXi-host machine certificates (pushed by vCenter when host is added to inventory).
- Has its own self-signed root by default; this root must be added to browser trust stores for SSL to be trusted.

**See which certificates vCenter holds** (read-only, as root on vCenter):

```bash
# List the certificate stores
/usr/lib/vmware-vmafd/bin/vecs-cli store list

# Show the certificate that browsers see
/usr/lib/vmware-vmafd/bin/vecs-cli entry list --store MACHINE_SSL_CERT --text
```

```text title="Default stores (Broadcom KB 376720)"
MACHINE_SSL_CERT
TRUSTED_ROOTS
TRUSTED_ROOT_CRLS
machine
vsphere-webclient
vpxd
vpxd-extension
hvc
data-encipherment
APPLMGMT_PASSWORD
SMS
wcp
```

Source: [vCenter Server certificate store guide](https://knowledge.broadcom.com/external/article/376720/vcenter-server-certificate-store-guide.html).

## Trust Hierarchy

| Mode | VMCA role | Enterprise CA role | Use case |
|------|-----------|-------------------|----------|
| Default (VMCA self-signed) | Root CA; issues all certs | None | Lab, small environments |
| Custom CA (VMCA as subordinate) | Subordinate CA; signed by enterprise CA | Root CA; signs VMCA cert | Enterprise environments; full PKI chain |
| Hybrid mode | Issues solution user certs; not machine SSL | Signs machine SSL cert directly | Compromise: enterprise SSL for browsers, VMCA for internals |

In custom CA mode, browsers trust the enterprise CA root, so vCenter's machine SSL cert is trusted without manual import. VMCA continues to issue solution user and ESXi host certs as a subordinate.

## Certificate Stores (VECS)

VMware Endpoint Certificate Store (VECS) is the local certificate store on vCenter.

| Store | What it's for | How to renew it |
|-------|---------------|-----------------|
| `MACHINE_SSL_CERT` | HTTPS on port 443, and the VMware Directory Service | vSphere Client, vCert, or `certificate-manager` option 3 (VMCA) or 1 (your own CA) |
| `TRUSTED_ROOTS` | The root certificates vCenter trusts | Add your CA's root here when you use your own CA |
| `machine` | License server and logging service | vCert or `certificate-manager` option 6 |
| `vpxd` | The main vCenter service | Same |
| `vpxd-extension` | Auto Deploy and other extensions | Same |
| `vsphere-webclient` | vSphere Client | Same |
| `wcp` | vSphere with Tanzu and vSphere Cluster Services | Same |

- The `machine` store and the **machine SSL** certificate are different things, even though the names look alike.
- **The STS signing certificate isn't in VECS.** It's kept in the VMware Directory Service, so checks that only read VECS or port 443 miss it.

Source: [vecs-cli Command Reference](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-authentication/managing-certificates-and-services-with-cli-commands/vecs-cli-command-reference.html).

## STS (Security Token Service) Certificate

STS signs the token that every vCenter sign-in uses. **If its certificate expires, nobody can sign in**, including `administrator@vsphere.local`. Products that sign in through vCenter fail too.

**How long it lasts:** 10 years on a fresh install of vSphere 7.0 Update 1 or later. **Older or upgraded systems can have a much shorter one, often two years**, so check the real date.

**Check the date:** in the vSphere Client, go to **Administration → Certificates → Certificate Management** and read **Valid until** on the STS signing certificate card. vCenter also raises an alarm, weekly from 90 days before it expires and daily in the last week. Broadcom recommends replacing it when it has less than six months left.

### Renew it before it expires

1. Take a snapshot of vCenter. With Enhanced Linked Mode, shut down **all** linked vCenters first and take a snapshot of each one.
2. Go to **Administration → Certificates → Certificate Management**.
3. On the STS signing certificate card, choose **Actions → Refresh with vCenter certificate**.
4. If the client asks for a restart, restart every vCenter in the sign-in domain.

**Refresh replaces a custom STS certificate with one from vCenter.** If your company needs its own, use **Import and Replace** instead.

### Fix it after it has expired

The usual signs are "Signing certificate is not valid", "No healthy upstream" or "503 Service Unavailable". You can't use the vSphere Client, so work over SSH as root:

1. Take the snapshots described above. **Remove vCenter HA first** if you use it.
2. Download **vCert** from [Broadcom KB 385107](https://knowledge.broadcom.com/external/article/385107/vcert-scripted-vcenter-expired-certific.html) and install it on vCenter.
3. Check which certificates have expired: menu 2 (**View Certificate Info**), then option 8 (**STS signing certificates**).
4. Replace the STS certificate: menu 3 (**Manage Certificates**), then option 8.
5. Restart the services from vCert, then test a sign-in.

**Don't use "Reset all certificates" just to fix STS.** It replaces every vCenter certificate and overwrites your custom ones.

Newer vCert versions warn that scheduled tasks must be removed and created again. Read that message before you confirm.

Sources: [Broadcom KB 318968](https://knowledge.broadcom.com/external/article/318968), [KB 318197](https://knowledge.broadcom.com/external/article/318197/sts-signing-certificates-are-about-to-ex.html), [KB 344201](https://knowledge.broadcom.com/external/article/344201/verify-and-resolve-expired-vcenter-serve.html), [KB 394899](https://knowledge.broadcom.com/external/article/394899/vcert-tool-reports-tenantcredential-sign.html) and [Managing the vCenter Security Token Service](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/9-0/vsphere-authentication/vsphere-authentication-with-vcenter-single-sign-on/security-token-service-sts.html).

## Renewing vCenter Certificates

1. **Find out what has expired first.** vCert menu 2 shows every certificate.
2. **Take snapshots**, as described for STS above.
3. **Replace only what needs replacing.** If STS has expired, fix it first, because the other tools need a working sign-in.
4. **Plan a maintenance window.** Services restart, and users are signed out.
5. **Check afterwards:** sign in, and make sure backup, monitoring and other connected products still work. Some need you to accept the new certificate.

The older built-in tool is still there:

```bash
/usr/lib/vmware-vmca/bin/certificate-manager
```

```text title="What to look for"
A menu with options 1 to 8. The table below explains them.
Check the text on your screen before you choose, because versions can differ.
```

| Option | What it does |
|--------|--------------|
| 1 | Replace the machine SSL certificate with one from your own CA |
| 2 | Replace the VMCA root with a signing certificate from your own CA, and replace all certificates |
| 3 | Replace the machine SSL certificate with one from VMCA |
| 4 | Create a new VMCA root and replace all certificates |
| 5 | Replace the solution user certificates with ones from your own CA |
| 6 | Replace the solution user certificates with ones from VMCA |
| 7 | Undo the last operation |
| 8 | Reset **all** certificates to VMCA ones. **This overwrites custom certificates** |

Sources: [Certificate Manager utility](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-authentication/vsphere-security-certificates-authentication/managing-certificates-with-the-vsphere-certificate-manager-utility-authentication.html), [Broadcom KB 318946](https://knowledge.broadcom.com/external/article/318946/how-to-use-vsphere-certificate-manager-t.html) and [Reset All Certificates](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-authentication/vsphere-security-certificates/managing-certificates-with-the-vsphere-certificate-manager-utility/reset-all-certificates.html).

## ESXi Certificate Management

VMCA gives each ESXi host its own certificate when you add the host to vCenter. It lasts 1,825 days (5 years), but **never longer than the root certificate**.

| Mode (`vpxd.certmgmt.mode`) | How it works | When to use it |
|------|--------------|----------------|
| `vmca` (default) | VMCA issues and renews the certificates | Most environments |
| `custom` | You get certificates from your own CA and renew them yourself | Company rules require it |
| `thumbprint` | vCenter only checks that a certificate exists and has the right format | A fallback for troubleshooting only |

**To renew a host's certificate (`vmca` mode):**

1. Check that the host is connected and **not in maintenance mode**.
2. Select the host, then **Configure → System → Certificate**.
3. On vCenter 8.0 Update 3 or later, choose **Manage with VMCA → Renew**. On earlier versions, click **Renew**.
4. Check the new **valid to** date.

**Refresh CA Certificates** is different: it only sends the trusted root certificates to the host. **In `vmca` mode, Renew can replace a custom certificate**, so set the mode to `custom` first if you use your own.

vCenter warns you 240 days before a host certificate expires and raises a red alarm at 30 days.

Sources: [Renew or Refresh ESXi Certificates](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/certificate-management-for-esxi-hosts/renew-esxi-certificates.html), [default settings](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/vsphere-security/securing-esxi-hosts/certificate-management-for-esxi-hosts/esxi-certificate-default-settings.html), [Broadcom KB 374032](https://knowledge.broadcom.com/external/article/374032) and [KB 426775](https://knowledge.broadcom.com/external/article/426775/difference-between-renew-and-refresh-ca.html).

## Common Certificate Failure Scenarios

| Failure | Root cause | Resolution |
|---------|-----------|-----------|
| STS certificate expired | Nobody checked the date | Take snapshots, then replace it with vCert (see above) |
| Browser SSL warning | VMCA root not in OS/browser trust store | Distribute VMCA root via GPO or manual import |
| Solution user auth failing | vpxd cert expired or wrong CA in TRUSTED_ROOTS | Renew solution user certs; re-add CA to TRUSTED_ROOTS |
| ESXi host not trusted by vCenter | The host certificate expired or changed | Disconnect and reconnect the host; in `vmca` mode vCenter then renews the certificate |
| Horizon/NSX SSO broken | STS cert or machine SSL renewal broke SAML trust | Re-register the product with vCenter SSO after renewal |
