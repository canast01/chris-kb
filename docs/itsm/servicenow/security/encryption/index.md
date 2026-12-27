---
tags:
  - servicenow
  - security
description: "ServiceNow encryption: in transit, on disk, single fields with Column Level Encryption and the Key Management Framework, and safe storage of credentials."
---
# ServiceNow Encryption

<div class="kb-summary">
Connections are always encrypted. For especially sensitive fields, you can add your own encryption, but it has a price in functions.

*Applies to: ServiceNow, checked against the Brazil release*
</div>

```d2
direction: right

b: "Browser"
i: "Instance"
f: "Field,\nencrypted"
d: "Disk,\nencrypted"
m: "MID Server"

b -> i: "TLS"
m -> i: "TLS"
i -> f: "only for certain roles"
f -> d
```

## Which protects against what?

| Kind | Protects against | Doesn't protect against |
|---|---|---|
| TLS in transit | Listening on the network | Somebody who's signed in |
| Disk or database encryption | Stolen disks | Anybody with access to the application |
| Single fields | Administrators and users **without the role** | Users with the role, and scripts that you allow |
| Edge encryption | ServiceNow itself sees no plain text | Costs many functions and your own proxy |

Which of them is included depends on the contract. Ask your ServiceNow contact, and get it in writing for an audit.

**First question: does it have to be in ServiceNow at all?** What isn't stored doesn't have to be encrypted. Passwords, credit card numbers and medical data don't belong in tickets.

## Before you begin

- Role `security_admin` or `sn_kmf.admin`.
- Decide with the data protection team which fields need it.
- **Test everything that uses the field**: reports, search, imports, integrations, flows.

## Encrypt single fields

1. Give yourself `sn_kmf.admin` in the *Key Management Framework*.
2. Create a **cryptographic module**: what's protected, with which method (AES-256).
3. Key from ServiceNow or your own? With your own, **you** are responsible for not losing it.
4. **Module access policy:** which roles and which scripts may read it?
5. Assign the field, and encrypt the existing data.

What it costs you: searching, sorting, grouping and calculating with this field only work in a limited way. Integrations without the role get nothing or unreadable text.

**If the key is lost, the data is lost.** Write down who may delete or replace keys. Two people.

## Certificates and outgoing connections

| Property | Recommended |
|---|---|
| `com.glide.communications.httpclient.verify_hostname` | `true` |
| `com.glide.communications.httpclient.verify_revoked_certificate` | `true` |
| `com.glide.communications.trustmanager_trust_all` | `false` |

If a connection to an internal system fails because of its certificate: upload **your company's root certificate** in **System Definition** → **Certificates**. Never set *trust all*: then ServiceNow accepts every certificate, also an attacker's.

## Credentials

- Accounts for Discovery and integrations belong in **Connections & Credentials**, never in scripts, properties or descriptions.
- Better still: they stay in your own vault, such as CyberArk or HashiCorp Vault, and the **MID Server** collects them there (*external credential storage*). Then they're never in ServiceNow.
- For Discovery: a separate account that can only read.
- On the MID Server, `config.xml` contains its password. The program encrypts it at the first start. Check it, and restrict the file to the service account.

## Verify

- [ ] User without the role sees asterisks or nothing, also in reports, exports and through the API
- [ ] User with the role can work with it
- [ ] Integrations still run
- [ ] Rotation of the key was tested on a test instance

Find secrets that somebody wrote into tickets: search the work notes for words such as `password`, `BEGIN PRIVATE KEY` or `AKIA`. **Replace what you find.** Deleting the text isn't enough: it's in the history, in mails and in backups.

## Sources

- [Key Management Framework](https://www.servicenow.com/docs/r/platform-security/platform-encryption/explore-kmf.html)
- [Column Level Encryption](https://www.servicenow.com/docs/r/platform-security/exploring-column-level-encryption.html)
- [Full disk encryption](https://www.servicenow.com/docs/r/platform-security/full-disk-encryption.html)
- [Certificate chain and host name](https://www.servicenow.com/docs/r/platform-security/instance-security-hardening-settings/sc-verify-certificate-chain-and-hostname.html)

## See also

- [ServiceNow Hardening](../hardening/index.md)
- [ServiceNow Authentication](../authentication/index.md)
