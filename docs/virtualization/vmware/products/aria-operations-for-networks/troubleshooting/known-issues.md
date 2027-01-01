---
description: "Aria Operations for Networks 6.14 known limits: backups, bundles, collectors, IP changes and intents, from Broadcom's documentation."
tags:
  - troubleshooting
  - aria-operations-for-networks
  - vmware
  - known-issues

---
# Aria Operations for Networks — Known Issues

<div class="kb-summary">
Documented Aria Operations for Networks 6.14 limits from Broadcom's guide: configuration-only backups, two support bundles at a time, an existing collector can't be pointed at a new platform, IP changes need a manual sequence, and some intents don't work for virtual entities.

*Applies to: VMware Aria Operations for Networks 6.14 (named VCF Operations for networks in VCF 9)*
</div>

## Issues

<!-- b1-aon -->
Facts come from Broadcom's **VMware Aria Operations for Networks 6.14** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-operations-network/vmware-aria-operations-for-networks-6-14.pdf)). Nothing was run on a real system. Check Broadcom's release notes for issues in your exact version.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_e: "Limit"
n_t: "Find in table"
n_f: "Workaround"
n_e -> n_t
n_t -> n_f
```

| Limit | What to do |
|---|---|
| Backups cover configuration only, not flows or applications | Expect history to restart after a restore |
| Only two support bundles are kept | Download each bundle before creating more |
| An existing collector can't point to a new platform | Deploy a new collector; `pair-collector set-platform` only updates a changed platform IP or FQDN |
| Platform IP changes | Run `change-network-settings`, then `update-IP-change` on the other nodes, `finalize-IP-change` on platform1, and `pair-collector set-platform` on collectors |
| Some intents (duplicate IP or MAC, HSRP/VRRP checks) don't work for virtual entities | Use them for physical devices |
| A collector shut down during discovery shows `--` as the status | Start the collector and run discovery again |

---

## See also

- [VMware Aria Operations for Networks — Common Issues](../common-issues/)
- [VMware NSX — Known Issues](../../nsx/troubleshooting/known-issues.md)
- [VMware Aria Operations — Known Issues](../../aria-operations/troubleshooting/known-issues.md)
