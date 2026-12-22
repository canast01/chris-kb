---
tags:
  - aws
  - security
description: "AWS security in plain words: the order in which to turn things on, which service finds what, and what to do if you were attacked."
---
# AWS Security

<div class="kb-summary">
Most attacks on AWS begin with a stolen access key or an open port, not with a clever trick. So get logins and networks right first, and then turn on the services that watch.

*Applies to: AWS*
</div>

```d2
direction: right

p: "Prevent\nMFA, roles, closed ports,\nencryption, SCP"
f: "Find\nGuardDuty, Inspector,\nSecurity Hub"
r: "React\nisolate, change keys"
l: "Learn\nnew rule, new check"

p -> f -> r -> l -> p
```

## Turn on in this order

1. MFA for everybody, and [no access keys](../identity/access-keys/index.md) where a role works
2. [CloudTrail](../monitoring/cloudtrail/index.md) for all accounts, with a locked bucket
3. [GuardDuty](guardduty/index.md) in all accounts and Regions
4. Block public access for S3, and [close open ports](../networking/security-groups/index.md#open-to-the-whole-internet)
5. [Backups in a separate account](../backup/backup-vaults/index.md)
6. [Security Hub](security-hub/index.md) and [Inspector](inspector/index.md)

## Who finds what?

| Question | Service |
|---|---|
| Is somebody attacking us right now? | GuardDuty |
| Which servers and images have known holes? | Inspector |
| Which settings are unsafe? | Security Hub CSPM |
| What is the most urgent of all? | Security Hub |
| Who can reach our data from outside? | [IAM Access Analyzer](../identity/permission-review/index.md#2-access-from-outside) |
| Where is personal data in S3? | Amazon Macie |

## If you were attacked

1. Write down the time and what you see. Delete nothing.
2. **Key stolen**: [deactivate it](../identity/access-keys/index.md#a-key-was-published).
3. **Server taken over**: [isolate it](guardduty/index.md#a-server-was-taken-over), make a snapshot, don't stop it.
4. Open an urgent case at AWS Support.
5. Look at all Regions and accounts for new users, roles, keys and servers.

<div class="kb-grid kb-grid-3">
<a class="kb-card" href="authentication/"><strong>Authentication</strong><span>Sign in with Identity Center and MFA.</span></a>
<a class="kb-card" href="access-control/"><strong>Access control</strong><span>Roles, policies and limits.</span></a>
<a class="kb-card" href="encryption/"><strong>Encryption</strong><span>Data at rest and in transit.</span></a>
<a class="kb-card" href="hardening/"><strong>Hardening</strong><span>Safe basic settings.</span></a>
<a class="kb-card" href="kms/"><strong>KMS</strong><span>Keys, rights and deletion.</span></a>
<a class="kb-card" href="secrets-manager/"><strong>Secrets Manager</strong><span>Store and change passwords.</span></a>
<a class="kb-card" href="certificate-manager/"><strong>Certificate Manager</strong><span>Certificates that renew themselves.</span></a>
<a class="kb-card" href="guardduty/"><strong>GuardDuty</strong><span>Find attacks and react.</span></a>
<a class="kb-card" href="inspector/"><strong>Inspector</strong><span>Known holes in servers and images.</span></a>
<a class="kb-card" href="security-hub/"><strong>Security Hub</strong><span>All findings in one place.</span></a>
</div>
