---
tags:
  - internals
  - vmware
search:
  boost: 1.5
description: "Update ESXi hosts with one image, use Quick Boot and Secure Boot, and manage host profiles, Quickstart and the Content Library."
---
# vSphere Lifecycle Management

<div class="kb-summary">
Update hosts with one image for each cluster, plus Quick Boot, Secure Boot, host profiles and templates.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
a: "Save the old image"
b: "Set the new image"
c: "Check: do the hosts fit?\nIs the cluster healthy?"
e: "Update host by host"
f: "Check again"
a -> b -> c -> e -> f
```

## One Image for Each Cluster

You say what every host should have. Lifecycle Manager makes it so.

| Part of the image | Needed? |
|---|---|
| ESXi version | **Yes** |
| Add-on of the server maker: drivers, tools | Recommended |
| Firmware | If the server maker has a plug-in for it |
| Single extra packages | Rarely |

**Still using baselines?** They are deprecated in 8.0, and **gone in 9.0**. Change to images before you upgrade. A cluster can't use both, and you can't go back.

### Update a Cluster

1. **Save the old image.** There's no undo button.
2. Cluster → **Updates → Image**. Set the new version, and check it against the [Compatibility Guide](https://compatibilityguide.broadcom.com/).
3. Run **Check Compliance** and the **Pre-check**. Fix everything.
4. *Stage* loads the files before the maintenance window.
5. **Remediate.** Hosts restart, one after the other.
6. Check compliance again.

??? info "PowerCLI: save the image and check"

    ```powershell
    Get-Cluster "Production-Cluster" | Export-LcmClusterDesiredState -Destination './image-backup'
    Get-Cluster "Production-Cluster" | Test-LcmClusterCompliance
    Get-Cluster "Production-Cluster" | Test-LcmClusterHealth
    # ESXi versions that vCenter knows
    Get-LcmImage -Type 'BaseImage'
    ```

    `Set-Cluster -Remediate` updates **every** host that is different. Use it only in a maintenance window, and keep the confirmation question.

### Where the Updates Come From

| Source | For |
|---|---|
| Online depot | Needs your own download token since 2025 ([KB 390121](https://knowledge.broadcom.com/external/article/390121)) |
| Depots of Dell, HPE, Lenovo | Drivers and tools |
| Your own server (UMDS) | vCenter without internet |
| ZIP file | By hand |

More: [Lifecycle Manager Mechanics](../vlcm-mechanics/index.md).

## Before You Update vCenter

vCenter → **Updates → Update**, choose the version, then:

- **Source Pre-Checks:** problems that stop the update. Fix all
- **Product Interoperability:** do your other VMware products fit? It needs the customer program (CEIP), which sends data to VMware. If you don't want that, use the [online list](https://interopmatrix.broadcom.com/Interoperability)

Make a backup, and test it. This tool doesn't update hosts.

## Quick Boot

ESXi starts again, but the server doesn't check its hardware. That saves minutes for each host.

```bash
# Can this host do it? Only reading
/usr/lib/vmware/loadesx/bin/loadESXCheckCompat.py
```

**If it can't,** the host does a normal restart. Reasons: server or driver not supported, or the server has DPUs. Up to 8.0 also: TPM on, passthrough devices, persistent memory. Since 8.0 U1: Intel TXT on.

**Don't turn off the TPM for this.** The host may not start any more.

Source: [KB 312153](https://knowledge.broadcom.com/external/article/312153).

## Secure Boot for ESXi

Each part checks the signature of the next one: firmware, bootloader, kernel, packages. **One wrong signature, and the host doesn't start.** So:

1. Check the host:

    ```bash
    # -s: is it on?  -c: could it be on?
    /usr/lib/vmware/secureboot/bin/secureBoot.py -s
    /usr/lib/vmware/secureboot/bin/secureBoot.py -c
    ```

2. *"CANNOT be enabled"*? Find the package it names, and who uses it. Don't just remove it.
3. Take **one** host: maintenance mode, then turn on Secure Boot in the firmware of the server.
4. Start it, and run `-s` again. Then the next host.

**Way back:** turn it off again in the firmware. If the host has a TPM, save its [recovery key](../../products/esxi/deploy/index.md) before.

## Host Profiles

Copy the settings of one good host to others: network, storage, time, security.

1. Set up one host, and choose **Extract Host Profile**.
2. Attach the profile to **one** test host. **Check compliance**, and read every difference.
3. Get approval, then remediate this one host. It may need maintenance mode.
4. Check its access, network, storage and machines. Only then the next one.

**Settings that are different on each host,** such as addresses, are in the *answer file* (host customizations).

*Compliant* only means that the settings are the same. It doesn't mean that the host is healthy.

In vSphere 8, **Configuration Profiles** do the same for a whole cluster with an image.

## Quickstart for a New Cluster

Cluster → **Configure → Quickstart**: choose HA, DRS and vSAN, add the hosts, and set up the network. Hosts need ESXi 6.7 U2 or later. If you skip it, it doesn't come back for this cluster. Licenses are separate.

## Templates in the Content Library

| Library | Meaning |
|---|---|
| Local | Only for this vCenter |
| Published | Others can read it |
| Subscribed | Gets its content from a published one. You can't change it. *When needed* saves space |

| | OVF template | VM template |
|---|---|---|
| Copied to others | By synchronizing | You must publish it |
| Check out, change, check in | No | **Yes** |

**Change a template:** *Check Out*, start and change the machine, turn it off, *Check In*. Others can go on using the old version.

## For the Exam

| Question | Answer |
|---|---|
| Image and baselines in one cluster? | No |
| What does an image need at least? | The ESXi version |
| Where are the addresses in a host profile? | In the answer file |
| Who shares, who receives? | Published shares, subscribed receives |

## See also

- [Lifecycle Manager Mechanics](../vlcm-mechanics/index.md)
- [vSphere Security](../vsphere-security/index.md)
- [ESXi — Install & Upgrade](../../products/esxi/operations/install-upgrade.md)
