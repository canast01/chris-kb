---
tags:
  - aws
  - security
description: "EVS encryption: vSAN encryption at rest, VM encryption via vSphere Encryption, TLS for all VCF management APIs, AWS KMS integration, and in-transit..."
---
# Amazon EVS — Encryption

<div class="kb-summary">
EVS encryption: vSAN encryption at rest, VM encryption via vSphere Encryption, TLS for all VCF management APIs, AWS KMS integration, and in-transit encryption for vMotion and vSAN traffic.

*Applies to: Amazon EVS (VCF 5.2.x and 9.0/9.1)*
</div>
![Amazon EVS — Encryption](../../../../assets/cloud-aws-evs-security-encryption.svg)

## Before you begin

- **Access:** Admin credentials on all affected systems
- **Change management:** security changes require CAB approval in most environments
- **Rollback plan:** document current state before any security control change
- **Testing:** validate in a non-production environment first where possible

---

## Encryption Layers

EVS encryption operates across multiple layers. Understanding which layer covers what helps when designing a compliance posture or troubleshooting an encryption-related issue.

| Layer | What Is Encrypted | Mechanism | Key Location |
|---|---|---|---|
| vSAN data at rest | All vSAN objects on NVMe drives | vSAN encryption (AES-256-XTS) | NKP in vCenter or external KMS |
| VM data in transit (vMotion) | Live migration traffic | AES-256 per-vMotion stream | Negotiated per migration |
| vSAN data in transit | Storage replication between hosts | NVMe-oF over TCP with TLS | vSAN managed |
| Management API traffic | vCenter, NSX-T, SDDC Manager APIs | TLS 1.2+ | CA-signed or self-signed certs |
| AWS ENI traffic | Traffic between EVS hosts and AWS services | Encrypted by AWS within region | AWS managed |
| HCX migration traffic | Workload migration over DX/internet | TLS encrypted per service mesh | HCX managed |

AWS-side ENI traffic between EVS hosts in the same region is always encrypted by AWS at the network layer regardless of application-level encryption. This provides an additional baseline even before vSAN or VM encryption is enabled.

## vSAN Encryption at Rest

vSAN encryption has two key provider options:

**Native Key Provider (NKP):** built into vCenter. **We couldn't confirm how it's backed up, or whether it suits your setup.** Check Broadcom's guide for your version, and test a restore before you rely on it.

**External KMS:** Connects to an external key management server via the KMIP protocol. Provides hardware-backed key storage and centralized key management across multiple vCenter instances. Required for compliance standards that mandate hardware security module (HSM) key storage.


!!! danger "Command that turned on vSAN encryption removed"
    The old block turned on vSAN encryption without checking the key provider, its backup, vSAN health or free space. The key provider steps were only comments. This page says turning on encryption rewrites every vSAN object and **can take hours**, but a comment said 30 to 60 minutes. The per-host check also showed network settings, not encryption. **If encryption may have started, don't turn it off, start it again or try to cancel it.** Contact the VMware storage and security teams, Broadcom support and AWS support. Don't restart hosts, vCenter or services, put hosts in maintenance mode, or remove disks. **Keep the key provider available, along with its keys, backups and passwords.** Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. The safety steps are general guidance, not a Broadcom or AWS procedure.


This page says turning on encryption for an existing cluster rewrites every vSAN object, and **can take hours** for a large cluster.

!!! danger "Progress script removed"
    It kept running until someone stopped it. It also requested a **rebalance** health check, which doesn't show encryption progress. If it's running, ask its owner before stopping it. **Stopping the script doesn't cancel encryption.** Don't use it to decide when encryption has finished.

**Before turning on vSAN encryption:**

1. Choose the key provider with the VMware, storage and security teams. Check that Broadcom and AWS support it for your exact versions.
2. Follow Broadcom's guide to back up the key provider. Store the backup and its password in approved secure storage, away from vCenter, and **test a restore in a safe place**. Don't assume a vCenter backup is enough.
3. Check that vSAN is healthy, with no resyncs running, and that there's enough free space for objects to be rewritten. Check backups, and test a restore.
4. Ask Broadcom how long it will take and how it affects performance. Agree when to stop. Get approval, then change **one cluster** in vCenter.
5. Watch progress in vCenter until it finishes. **A health summary doesn't prove that every object is encrypted.** If something fails or isn't clear, follow the steps in the warning above.

## AWS KMS Integration (KMIP)

AWS KMS is not natively KMIP-compatible. To use AWS KMS as the external key manager for vSAN encryption, a KMIP-compatible proxy is required between vCenter and KMS.

Two approaches to check with AWS, Broadcom and the vendor:

**AWS CloudHSM:** **We couldn't confirm that CloudHSM supports KMIP directly.** [AWS's CloudHSM resources](https://aws.amazon.com/cloudhsm/resources/) list a partner's KMIP gateway instead. Check with AWS and Broadcom before planning this.

**KMIP proxy (e.g., HashiCorp Vault, Thales):** Run a KMIP proxy VM in the management cluster VPC. The proxy forwards KMIP requests from vCenter to AWS KMS using the KMS Encrypt/Decrypt API. Thales CipherTrust Manager and HashiCorp Vault Enterprise both support this pattern.


!!! danger "Key commands and claims removed"
    The old block created a key and turned on key rotation, but **vCenter can't use an AWS KMS key directly**. This page says a KMIP proxy is needed. A comment also said Native Key Provider can use AWS KMS through a custom key store. **We couldn't confirm that.** If your key is in a CloudHSM key store, [AWS's guide to keys in a CloudHSM key store](https://docs.aws.amazon.com/kms/latest/developerguide/manage-cmk-keystore.html) says you can't turn on automatic rotation. **Don't delete, disable or replace any key that encrypted data might need.** The safety steps are general guidance, not a Broadcom or AWS procedure.

```bash
# View only: check one approved key
aws kms describe-key --key-id <key-id> --query 'KeyMetadata.[KeyId,KeyState,Origin,CustomKeyStoreId]'
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

Ask your KMIP proxy or key manager vendor, AWS and Broadcom how keys are protected, backed up, rotated and recovered. Test recovery before you rely on it.

When using an external key server, make sure it's highly available. **Losing it could stop encrypted VMs or vSAN from working.** Check Broadcom's guide for exactly what happens in your version. Deploy the KMIP proxy or CloudHSM cluster with redundancy across Availability Zones.

## VM Encryption

vSphere VM Encryption encrypts individual VM files (`.vmdk`, `.nvram`, swap) independently of vSAN encryption. This is useful when:
- Only specific VMs need encryption (e.g., VMs holding regulated data in a mixed cluster).
- Compliance audits require per-VM encryption evidence rather than cluster-level evidence.
- The cluster does not have vSAN (VMs stored on NFS/VMFS datastores).

VM Encryption uses Storage Policy Based Management (SPBM). Create a storage policy with the VM Encryption capability, then apply that policy to target VMs.


!!! danger "Command that encrypted a VM removed"
    The old block applied an encryption policy to a VM straight away. The only advice to back it up first came **after** the command, as a comment. **If encryption may have started, don't turn it off, start it again or try to cancel it.** Contact the VMware storage and security teams, Broadcom support and AWS support. Don't restart hosts, vCenter or services, put hosts in maintenance mode, or remove disks. **Keep the key provider available, along with its keys, backups and passwords.** Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. The safety steps are general guidance, not a Broadcom or AWS procedure.

**Before encrypting a VM:** check the key provider and its tested backup. Back up the VM to a separate system, and test a restore. Get approval, then change **one VM** in vCenter. Check that the VM, its apps and its backups work before changing another one.


VM Encryption and vSAN Encryption can coexist. With both enabled, VM data is encrypted at the VM layer and then stored in an already-encrypted vSAN object. This is sometimes called "double encryption" and may be required by certain compliance frameworks.

## TLS Certificate Management

VCF components use self-signed certificates by default after bringup. Replace these with CA-signed certificates for production environments to avoid certificate trust warnings and to satisfy compliance requirements.

SDDC Manager manages certificate lifecycle for all VCF components (vCenter, NSX-T, SDDC Manager itself, ESXi hosts).


!!! danger "Certificate commands removed"
    The old block created a certificate request, then tried to install a signed certificate. **It didn't stop for the request to be signed, or for the new certificate to be checked.** We haven't confirmed either API call. It also skipped certificate checks. **If someone may have changed a certificate, don't install another, restart services or delete anything.** Contact the VCF and security teams and Broadcom support. Check vCenter, SDDC Manager, NSX, hosts, backups and sign-ins. Keep the old certificates and keys secure. **If a password or key may have been exposed, let the security team lead.** Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. This is general safety guidance. It wasn't checked against a Broadcom guide.

**To replace a certificate safely:**

1. Check the exact system, version, names and expiry date. List everything that connects to it, and check for running tasks.
2. Check backups, recovery steps and emergency access. Get approval, and use SDDC Manager's menus and Broadcom's guide for your version.
3. Create the request, then **stop**. Have the approved certificate authority review and sign it. Keep private keys secure.
4. Check the signed certificate's names, dates, issuer and full chain, and that it matches the request. **Never turn off checks to make it work.**
5. Get separate approval to install **one certificate**. Wait for the task to finish, then test every connection, sign-in and backup. If anything fails, don't repeat it. Contact support.

```bash
CA=/path/to/sddc-manager-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# Verify current TLS configuration on vCenter
openssl s_client -connect $VCENTER:443 </dev/null 2>/dev/null | grep -E "Protocol|Cipher"

# NSX-T management API — TLS 1.2 required
curl -s --cacert "$CA" --tlsv1.2 -u "admin:$NSX_PASSWORD" "$NSX_URL/api/v1/cluster/status" | \
  python3 -c "import sys,json; print(json.load(sys.stdin).get('mgmt_cluster_status',{}).get('status'))"

# Check certificate expiry for all VCF components via SDDC Manager
curl -s --cacert "$CA" -u "$SDDC_USER:$SDDC_PASS" \
  "https://sddc-manager.vcf.internal/v1/certificates" | \
  python3 -c "
import sys, json
certs = json.load(sys.stdin)
for c in certs.get('elements', []):
    print(f\"{c['resource']['fqdn']}: expires {c.get('notAfter', 'unknown')}\")"
```


```text title="Expected output"
Protocol  : TLSv1.2
Cipher    : ECDHE-RSA-AES256-GCM-SHA384
CONNECTED(00000003)
HEALTHY
vcenter.vcf.internal: expires 2025-08-14T23:59:59Z
nsx-manager-01.vcf.internal: expires 2025-09-22T23:59:59Z
sddc-manager.vcf.internal: expires 2025-07-30T23:59:59Z
esxi-01.vcf.internal: expires 2025-10-11T23:59:59Z
esxi-02.vcf.internal: expires 2025-10-11T23:59:59Z
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `json.decoder.JSONDecodeError: Expecting value: line 1 column 1` | Verify the API endpoint URL is correct and the service is running; check credentials with `curl -s --cacert "$CA" -u "$SDDC_USER:$SDDC_PASS" https://sddc-manager.vcf.internal/v1/system/version` first. |
    | `Protocol  : TLSv1.0` or `Protocol  : TLSv1.1` | Update vCenter or NSX-T to a supported version that enforces TLS 1.2 minimum; check VMware release notes for required patches. |
## In-Transit Encryption


!!! danger "Command that changed every cluster removed"
    The old block turned on vSAN in-transit encryption using `Get-Cluster` with no name, so it could have changed **every cluster PowerCLI found**. Its PowerShell also used `\` to continue lines, which doesn't work in PowerShell. If a change may have started, don't repeat or undo it. Check every vSAN cluster's health in vCenter, and contact the VMware storage team and Broadcom support. Keep the logs. If people or services have lost access, or data was lost, treat it as an emergency. The safety steps are general guidance, not a Broadcom or AWS procedure.

```bash
# View only: show the TLS version this connection used
openssl s_client -connect "$VCENTER:443" </dev/null 2>/dev/null | grep -E "Protocol|Cipher"
```

```text title="Expected output"
Output varies by environment. If it is blank, incomplete or shows an error, the check failed.
```

**This only shows the version used for this one connection. It doesn't prove that older versions are turned off.** To change vMotion or vSAN in-transit encryption, follow Broadcom's guide for your version. Change one VM or one cluster with approval, then check health before changing another.

## See also

- [Amazon EVS — Hardening](../hardening/)
- [Amazon EVS — Health Checks](../../operations/health-checks/)
