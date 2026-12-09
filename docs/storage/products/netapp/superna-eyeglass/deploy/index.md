---
description: "Deploying Superna Eyeglass 2.15.1: OVF deployment, time sync, the OneFS eyeglass service account and adding clusters, from Superna's installation guide."
tags:
  - deployment
  - dell
search:
  boost: 1.5
---
# Superna Eyeglass — Deploy

<div class="kb-summary">
Deploying Superna Eyeglass Disaster Recovery Edition 2.15.1: download the installer from Superna Support, deploy the OVF in vSphere (or the VHDX in Hyper-V), turn off VM time sync, create the eyeglass service account on each PowerScale cluster, then add the clusters.

*Applies to: Superna Disaster Recovery Edition (Eyeglass) 2.15.1 for Dell PowerScale*
</div>

## Before you begin

<!-- b1-sup -->
Facts come from Superna's documentation for **Disaster Recovery Edition 2.15.1** at [docs.superna.io](https://docs.superna.io/dellcyber/disasterrecovery/). Nothing was run on a real system. Follow Superna's [installation guide](https://docs.superna.io/dellcyber/disasterrecovery/installation_guide/)
for exact steps and commands.

- Size the VM: see [Design Standards](../architecture/design-standards.md)
- Open the [required ports](../architecture/ports.md)
- Check that your OneFS versions are supported

```mermaid
flowchart LR
    A["Download from<br/>support.superna.net"] --> B["Deploy OVF<br/>or VHDX"] --> C["Turn off VM<br/>time sync"] --> D["Create eyeglass<br/>account on clusters"] --> E["Add clusters"] --> F["Check DR<br/>Dashboard"]
```

## Steps

1. Download the installer from [Superna Support](https://support.superna.net) and unzip it.
2. In vSphere, deploy the `.ovf` with its `.vmdk`. For Hyper-V use the VHDX.
3. Turn off time synchronization between the VM and its host. Superna says this is mandatory.
4. On each PowerScale cluster, create the `eyeglass` service account, give it the privileges in Superna's guide, and
   add the sudoers entries with `isi_visudo`. Set the password interactively, not on the command line.
5. Sign in to the web interface at `https://<eyeglass-address>` with Chrome and change the built-in users' passwords.
6. Add each cluster (OneFS API port 8080).

## Verify

- `igls admin health` returns `{"success": true}`
- Every cluster shows in the inventory, and the DR Dashboard shows readiness for each policy

---

## See also

- [Superna Eyeglass — Procedures](../operations/procedures/)
- [Superna Eyeglass — Common Issues](../troubleshooting/common-issues/)
- [Superna Eyeglass — How It Works](../architecture/how-it-works/)
