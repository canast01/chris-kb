---
tags:
  - nutanix
  - security
  - hardening
description: "Harden a Nutanix cluster: passwords, SSH keys and lockdown, security profiles in AOS 7.6, certificates, network access, logging, and how to avoid locking yourself out."
---
# Nutanix — Hardening

<div class="kb-summary">
What to change after a cluster is built, in a safe order, and how to avoid locking yourself out.

*Applies to: AOS 7.x · AHV 10.x and 11.x*
</div>

---

## Before you begin

!!! danger "Don't lock yourself out"
    - Check that you can reach the hosts' consoles through IPMI, iDRAC or iLO. That's your way back if SSH stops working.
    - Keep one SSH session open while you change SSH settings, and test with a second one.
    - Don't install agents or packages on the CVM or AHV, and don't edit their system files. Upgrades remove them, and Nutanix doesn't support them.
    - **Never take or restore a VM snapshot of a CVM.** It isn't a way to undo a change, and it can damage the cluster.

- Health checks must pass, and data resiliency must be **OK**.
- Make one change at a time, on a test cluster first.

```d2
direction: right

a: "1. Passwords\nand management ports"
b: "2. Directory\nand roles"
c: "3. Certificates"
d: "4. SSH keys\nand lockdown"
e: "5. Security profile\nrestarts the hosts"
f: "6. Network limits"
g: "7. Logs and checks"

a -> b -> c -> d -> e -> f -> g
```

---

## What Nutanix already does

CVMs, AHV hosts and Prism Central come hardened. A built-in tool, SCMA, compares them with the security baseline, which includes the US government's STIG rules, and puts settings back when they drift. So a manual change to a system file doesn't last. Use the supported settings below.

---

## 1. Passwords and management ports

- Change the default passwords of `admin`, `nutanix` and `root` on CVMs, hosts and Prism Central.
- Change the password on every node's own management port (IPMI, iDRAC, iLO), and put these ports on a separate network.
- Keep emergency passwords in a vault, and note who takes them out.

NCC warns about default passwords. See [Authentication](../authentication/) for the steps and rules.

## 2. Directory and roles

Use named accounts from your directory, with multi-factor sign-in through a SAML provider in Prism Central. See [Access Control](../access-control/).

## 3. Certificates

Prism comes with a self-signed certificate. Replace it with one from your own or a public authority: in Prism Element, **Settings → SSL Certificate → Replace Certificate**. Do the same in Prism Central.

| Supported key | Signature |
|---|---|
| RSA 2048 or 4096 | SHA-256, SHA-384 or SHA-512 |
| ECDSA prime256v1 | ecdsa-with-sha256 |

- SHA-1 isn't supported, not even in the root certificate.
- One certificate covers the whole cluster. Put the cluster's name, its virtual IP and all CVM addresses in it.
- Don't combine ECDSA certificates with client authentication on a cluster that is registered to Prism Central.
- Set a reminder before it expires.

---

## 4. SSH keys and cluster lockdown

With lockdown, SSH accepts only keys and no passwords, for the `nutanix` and `admin` accounts on CVMs and AHV hosts.

1. Create a key pair for each administrator, protected by a passphrase: `ssh-keygen -t ecdsa -b 521`.
2. In Prism Element, go to **Settings → Cluster Lockdown → New user SSH Key**, and add each **public** key.
3. **Test the key** in a new window: `ssh -i <private-key-file> nutanix@<cvm-ip>`.
4. Only then clear **Enable Remote Login with Password**.
5. Test again: a password must fail and the key must work.

If you remove all keys and turn off passwords, nobody can use SSH, including Nutanix Support. You can turn passwords back on in Prism.

### More SSH limits

```bash
# See the current SSH settings
ncli cluster get-cvm-security-config

# People who sign in with a password as nutanix get the lower admin rights
ncli cluster edit-cvm-security-params ssh-security-level=limited

# Allow SSH only from your jump host. Add the address FIRST, then turn on the limit
ncli cluster edit-cvm-security-params add-to-ssh-whitelist=<jump-host-ip>
ncli cluster edit-cvm-security-params ip-restriction=restricted
```

| `ssh-security-level` | Effect for the `nutanix` account |
|---|---|
| `default` | Full rights with a password or a key |
| `limited` | Lower rights with a password, full rights with a key |
| `restricted` | Lower rights always |

!!! danger "Two settings to be careful with"
    - `ip-restriction=restricted` with a wrong address blocks SSH. You then need the console to fix it.
    - `enable-lock-status=true` freezes the security settings. **Only Nutanix Support can undo it.**

---

## 5. Security profile

In AOS 7.6, one choice sets all the hardening options of the CVMs and hosts.

| Setting | Standard | Elevated | Strict |
|---|---|---|---|
| Baseline check (SCMA) | Weekly | Daily | Daily |
| Shortest password | 8 | 16 | 16 |
| Wrong passwords before a lock | 5 | 3 | 3 |
| Lock ends after | 15 minutes | 15 minutes | **Never on its own** |
| Extra CPU protections | Off | On | On |
| File integrity check (AIDE) and sign-in banner | Off | Off | On |
| Crash dumps | On | On | Off |
| Effect on performance | Small | Higher | Highest |

**Set it:**

1. In Prism Central, go to **Infrastructure → Network & Security → Security Dashboard**.
2. In the **Hardening** box, choose **Configure** under Security Profiles, then **Manage** for the cluster.
3. Choose the profile and confirm.

!!! warning "This restarts the hosts one after the other"
    Plan it like an upgrade. VMs that can't move, such as those with GPU passthrough, need downtime. Clusters with fewer than three nodes don't restart by themselves: you restart the hosts yourself.

**Which one?** Standard for most clusters. Elevated or Strict when your security rules ask for it, after a performance test. With Strict, a locked account stays locked, and missing crash dumps make support cases harder.

**On AOS 7.5 and older**, set options one by one, for example:

```bash
ncli cluster edit-cvm-security-params enable-high-strength-password=true
ncli cluster edit-cvm-security-params enable-aide=true
ncli cluster edit-hypervisor-security-params enable-high-strength-password=true
```

In 7.6, Nutanix has deprecated these commands for everything except the SSH settings, and what they show for other settings may be wrong. Use the profile there.

---

## 6. Limit network access

- Only administrators and management tools may reach port 9440 and SSH. Users' computers don't need them.
- No internet access **to** the cluster, ever.
- Keep guest VMs out of the VLAN of the hosts and CVMs.
- Turn on the remote support tunnel only while Nutanix is working on a case.
- Between VMs, use Flow Network Security. Start its policies in monitor mode before you enforce them.

See [Ports](../../architecture/ports/) for the exact list. Don't write your own firewall rules on the CVM or host. SCMA or an upgrade removes them.

---

## 7. Logs and checks

- Send logs to a syslog server that cluster administrators can't change. See [Integrations](../../architecture/integrations/).
- Turn on [data-at-rest encryption](../encryption/) if disks may leave the building. Read the warnings first.
- Look at the Security Dashboard every week for new vulnerabilities and STIG results.
- Stay on a supported release. See [Release Notes](../../release-notes/).
- Protect backups with separate accounts and immutable copies, so that a stolen Prism account can't delete them.

---

## Verify

```bash
# Nothing should fail about passwords, certificates or services
ncc health_checks run_all

# The keys and SSH settings are what you expect
ncli cluster list-public-keys
ncli cluster get-cvm-security-config

# Who may manage the cluster
ncli user list
```

From another computer, check that the certificate is trusted and that SSH with a password is refused:

```bash
openssl s_client -connect <prism-name>:9440 -servername <prism-name> </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -enddate
ssh -o PubkeyAuthentication=no nutanix@<cvm-ip>
```

---

## Sources

- [CVM security hardening](https://portal.nutanix.com/page/documents/details?targetId=Nutanix-Security-Guide-v7_6:sec-controller-virtual-machine-t.html)
- [Security profiles](https://portal.nutanix.com/page/documents/details?targetId=Nutanix-Security-Guide-v7_6:mul-security-profiles-configure-pc-t.html) and [their settings](https://portal.nutanix.com/page/documents/details?targetId=Nutanix-Security-Guide-v7_6:sec-security-profile-hardening-settings-mapping-pc-r.html)
- [Cluster lockdown](https://portal.nutanix.com/page/documents/details?targetId=Nutanix-Security-Guide-v7_6:wc-security-cluster-lockdown-wc-t.html)
- [Supported certificate keys](https://portal.nutanix.com/page/documents/details?targetId=Nutanix-Security-Guide-v7_6:wc-recommended-key-combinations-prism-r.html)

## See also

- [Nutanix — Authentication](../authentication/)
- [Nutanix — Access Control](../access-control/)
- [Nutanix — Encryption](../encryption/)
