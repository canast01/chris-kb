---
description: "Dell InsightIQ 6.4 deployment: requirements, verifying the OVA, installing Simple or Scale, first login on port 8000 and adding PowerScale clusters, from Dell's installation guide."
tags:
  - deployment
  - dell
search:
  boost: 1.5

---
# Dell InsightIQ — Deploy

<div class="kb-summary">
Installing Dell InsightIQ 6.4 from Dell's installation guide: checking requirements, verifying the download, deploying InsightIQ Simple from the OVA or installing InsightIQ Scale on Linux, first login on port 8000, and adding PowerScale clusters.

*Applies to: Dell PowerScale InsightIQ 6.4 (installation guide, November 2026)*
</div>

## Before you begin

<!-- b1-iiq -->
Facts come from Dell's **PowerScale InsightIQ 6.4.0 Installation Guide** (November 2026). Nothing was run on a real system. Follow the guide for your version: these are the main steps and cautions.

- Check the [requirements and sizing](../architecture/design-standards.md) and [ports](../architecture/ports.md).
- If you'll use an NFS datastore, create the export first, as the guide describes.
- Set the **insightiq** user's password on each PowerScale cluster.

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
n_a: "Check requirements"
n_b: "Verify download"
n_c: "Install Simple (OVA)\nor Scale (Linux)"
n_d: "Log in on 8000,\naccept EULA"
n_e: "Add clusters"
n_a -> n_b
n_b -> n_c
n_c -> n_d
n_d -> n_e
```

## Verify the Download

For the OVA, run `ovftool InsightIQ_x.x.x.ova`. Dell's guide says the message `Source is signed but could not verify
certificate (possible self-signed)` is normal, and `Signature does not validate against certificate` means the
package can't be trusted.

## InsightIQ Simple

Deploy the OVA with **Deploy OVF Template** in the vSphere Client (or with the OVF Tool), choosing thin provisioning and
filling in the template fields, including the administrator password. The guide says installation takes 9 minutes or
less.

## InsightIQ Scale

On the Linux host, as root, the guide's preparation steps include:

- Don't disable IPv6 in GRUB.
- Snapshot the VM first, if it's a VM.
- Make sure `~/.bashrc` doesn't make bash interactive, and that `umask` is 0022.
- Add `/run/containerd/`, `/var/lib/docker/` and `/var/lib/containerd/` to antivirus exclusions.

Then run Dell's installation script as the guide describes.

## First Login

Browse to `https://<address>:8000/insightiqui/login`, sign in as **administrator** with the password from installation,
accept the EULA and change the password if needed.

## Add Clusters

Go to **Settings > Manage Monitored Cluster > Add Cluster**, and enter the cluster address or SmartConnect name, the
insightiq user's password and the OneFS port (8080 by default).

## Verify

- Every added cluster connects and starts collecting
- The web interface loads on port 8000 from admin workstations

---

## See also

- [Insightiq — How It Works](../architecture/how-it-works/)
