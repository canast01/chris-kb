---
description: "Dell InsightIQ security: administrator accounts, password rules, the insightiq OneFS account, verifying the OVA, ports and LDAPS, from Dell's InsightIQ 6.4.0 installation guide."
tags:
  - dell
  - security

---
# Dell InsightIQ — Security

<div class="kb-summary">
Security for Dell InsightIQ 6.4 from Dell's installation guide: the built-in administrator accounts, password rules, the insightiq cluster account, verifying the download, ports to allow, and directory sign-in over LDAPS.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## Before you begin

<!-- b1-iiq -->

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Strong passwords"
n_b: "Verify OVA"
n_c: "Limit ports"
n_d: "LDAPS sign-in"
n_a -> n_b
n_b -> n_c
n_c -> n_d
```
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system.

## Accounts

- Installation creates the local **administrator** user, with the admin role. It can't be deleted.
- InsightIQ Simple's OVA sets one password that is used for both the VM's SSH administrator account and the web
  interface's administrator, and they can differ afterwards.
- InsightIQ reads PowerScale data as the **insightiq** user in OneFS. Give it a strong password and track its expiry.

## Password Rules

InsightIQ local passwords must be 8 to 32 characters, with at least one upper-case letter, one lower-case letter, one
number and one special character. Spaces are allowed.

## Verify the Software

Check the OVA's signature with `ovftool InsightIQ_x.x.x.ova` before installing, as the guide describes.

## Network

- Allow only the [required ports](../architecture/ports.md). Inbound, that's 8000 for the web interface.
- Use LDAPS (636) or the Global Catalog over TLS (3269) for directory sign-in where you can.
- InsightIQ doesn't use outbound TCP 80.

## Verify

- No shared accounts are used for daily work
- The insightiq user's password on each cluster is recorded in your password vault
