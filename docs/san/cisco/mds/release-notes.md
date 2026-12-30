---
tags:
  - san
  - release-notes
description: "Which NX-OS release to run on Cisco MDS switches, the October 2026 security fixes, new releases, and when support ends."
---
# Cisco MDS — Release Notes

<div class="kb-summary">
Which NX-OS version to run, what changed, and when support ends.

*Applies to: Cisco MDS 9000 · NX-OS 9.4*
</div>

!!! danger "Update to 9.4(5a)"
    On 7 October 2026 Cisco published [security holes in NX-OS](https://sec.cloudapps.cisco.com/security/center/content/CiscoSecurityAdvisory/cisco-sa-hardening-nxosw1-cWzSbtR), rated up to **9.8 out of 10**. They affect every MDS switch, **whatever its settings**, and there's no workaround. Cisco didn't know of any attacks when it published them.

    - **9.4:** fixed in **9.4(5a)**
    - **9.3 and older:** get no fix. Move to 9.4(5a)

```d2
direction: down
v: "show version"
q: "Which release?" {shape: diamond}
old: "9.3 or older:\nno security fix"
mid: "9.4, older than 9.4(5a)"
ok: "9.4(5a)"
new: "9.5(1)"
up: "Plan the upgrade to 9.4(5a)"
stay: "Stay, and watch\nCisco's advisories"
ask: "Ask Cisco if the October\nfixes are included"
v -> q
q -> old
q -> mid
q -> ok
q -> new
old -> up
mid -> up
ok -> stay
new -> ask
```

!!! note "What was checked"
    The facts come from published excerpts of Cisco's guides for NX-OS 9.x, read in December 2026. **Nothing was run on a real switch.** Try everything on a test switch first. In the examples, VSAN `10` is fabric A.


## Releases

| Version | Released | What to know | Source |
|---|---|---|---|
| **9.5(1)** | December 2026 | The newest. Adds quantum-safe SSH and TLS, and the Supervisor-4A. **The last release for the Supervisor-1 module** | [Release notes](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/release-notes/cisco-mds-9000-nx-os-release-notes-951.html) |
| **9.4(5a)** | 1 September 2026 | **Has the October 2026 security fixes** | [Release notes](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/release-notes/cisco-mds-9000-nx-os-release-notes-945a.html) |
| 9.4(5) | 30 April 2026 | Changed how BIOS updates work. Doesn't have the security fixes | [Release notes](https://www.cisco.com/c/en/us/td/docs/dcn/mds9000/sw/9x/release-notes/cisco-mds-9000-nx-os-release-notes-945.html) |

!!! note "Cisco's recommended page is older than the advisory"
    Cisco's [recommended releases](https://www.cisco.com/c/en/us/td/docs/switches/datacenter/mds9000/sw/b_MDS_NX-OS_Recommended_Releases.html) page named 9.4(5) on 6 August 2026. The advisory came out two months later, and asks for 9.4(5a). Look at both pages before you choose.

    The advisory doesn't list 9.5. We didn't see whether 9.5(1) has the fixes, so ask Cisco.

## Before You Upgrade

| If you have | Know this |
|---|---|
| A 32G fabric switch | From 9.4(5), a new BIOS only starts after a restart that **stops traffic** |
| A 64G fabric switch | It needs one EPLD update that **stops traffic**, unless it shipped with 9.4(5) or later |
| SAN Analytics turned on | Turn it off first. It can damage forwarding tables (CSCwo03706) |
| An MDS 9250i | It can run out of memory and restart, up to 9.4(5a) (CSCwv47654) |
| FC-SP with MD5 | MD5 is gone from 9.4(2). Use SHA-1 |
| SAN device virtualization (SDV) | It's gone from 9.3(2) |
| Older licenses | 9.5(1) lists traditional licenses and Smart Licensing 1.0 as unsupported. Read that part of the release notes |

The steps are in [Install and Upgrade](operations/install-upgrade.md).

## End of Support

| Product | Security fixes until | Support ends | Source |
|---|---|---|---|
| NX-OS 9.3(1), 9.3(2), 9.3(2a) | 16 February 2028 | 28 February 2030 | [Notice](https://www.cisco.com/c/en/us/products/collateral/storage-networking/mds-9000-nx-os-san-os-software/mds-nx-os-9-3-1-9-3-2-9-3-2a-eol.html) |
| NX-OS 9.2(2) | Not in the part we read | 30 September 2029 | [Notice](https://www.cisco.com/c/en/us/products/collateral/storage-networking/mds-9000-nx-os-san-os-software/mds-nx-os-9-2-2-eol.html) |
| NX-OS 8.4(2f), 9.2(1), 9.2(1a) | 23 October 2026 (past) | 30 September 2029 | [Notice](https://www.cisco.com/c/en/us/products/collateral/storage-networking/mds-9000-nx-os-san-os-software/mds-nx-os-8-4-2f-9-2-1-9-2-1a-eol.html) |
| MDS 9396S switch | Not in the part we read | **30 June 2027** | [Notice](https://www.cisco.com/c/en/us/products/collateral/storage-networking/mds-9000-series-multilayer-switches/mds-9396s-16g-multilayer-fabric-switch-eol.html) |
| MDS 9148S switch | Not in the part we read | **31 August 2028** | [Notice](https://www.cisco.com/c/en/us/products/collateral/storage-networking/mds-9100-series-multilayer-fabric-switches/mds-9148s-16g-multilayer-switch-eol.html) |
| MDS 9250i switch | Not in the part we read | **31 December 2028** | [Notice](https://www.cisco.com/c/en/us/products/collateral/storage-networking/mds-9100-series-multilayer-fabric-switches/mds-9250i-fabric-switch-eol.html) |

"Until" is the last date that Cisco **may** release a fix. The October advisory already tells 9.3 users to move. All notices are on [Cisco's list](https://www.cisco.com/c/en/us/products/storage-networking/mds-9000-nx-os-san-os-software/eos-eol-notice-listing.html).
