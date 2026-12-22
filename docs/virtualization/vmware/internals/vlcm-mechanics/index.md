---
tags:
  - internals
  - vmware
description: "vSphere Lifecycle Manager (vLCM) introduces image-based management as the replacement for VUM baselines. A cluster image defines the complete ESXi..."
---
# vLCM Mechanics

<div class="kb-summary">
vSphere Lifecycle Manager (vLCM) introduces image-based management as the replacement for VUM baselines. A cluster image defines the complete ESXi software bill of materials; drift detection, compliance scanning, and rolling remediation are coordinated with DRS for zero-disruption patching.

*Applies to: vSphere 7.x / 8.x*
</div>

```d2
direction: down

i: "Cluster image\nESXi version, add-ons, components" {shape: rectangle}
q: "Does the host\nmatch the image?" {shape: diamond}
k: "Nothing to do" {shape: rectangle}
p: "Run the pre-check" {shape: rectangle}
s: "Stage the image\noptional" {shape: rectangle}
m: "Enter maintenance mode\nVMs move off" {shape: rectangle}
a: "Apply the image and reboot" {shape: rectangle}
x: "Exit maintenance mode" {shape: rectangle}
n: "More hosts?" {shape: diamond}
z: "Check compliance again" {shape: rectangle}

i -> q
q -> k: "Yes"
q -> p: "No"
p -> s
s -> m
m -> a
a -> x
x -> n
n -> m: "Yes"
n -> z: "No"
```

## Image-Based vs Baseline-Based Management

| Aspect | vLCM Image (recommended) | VUM Baseline (legacy) |
|--------|--------------------------|----------------------|
| Scope | Complete ESXi software bill of materials | List of patches/extensions |
| Consistency | All hosts in cluster run identical software | Hosts may diverge on add-on versions |
| Vendor add-ons | Integrated as versioned components in image | Separate extension baselines; harder to coordinate |
| Drift detection | Per-host diff against desired image | Compliance scan against baseline attach |
| Air-gap support | UMDS or manual depot import | UMDS or manual download |
| Support | All current versions, and the only choice from vSphere 9.0 | Deprecated in vSphere 8.0, removed in 9.0 |
| Migration path | One-way: switch cluster to image management; cannot revert to baselines | You can switch a cluster to images at any time |

A cluster can be managed by vLCM image OR VUM baselines — not both simultaneously. Switching to image management is done at the cluster level in **Cluster → Updates → Image**.

## Cluster Image Components

An image can have four parts. Only the first is required:

| Part | What it is | Who provides it |
|------|------------|-----------------|
| ESXi base image | A complete, bootable ESXi version | VMware |
| Vendor add-on | Drivers, patches and tools for the server brand | Server maker, such as Dell or HPE |
| Firmware and drivers add-on | Firmware for a server type, with matching drivers | Server maker. It needs their hardware support manager plug-in |
| Independent components | Single extra drivers or adapters | Other software vendors |

Before you save the image, use **Validate** to check that the parts work together.

Source: [Baselines and Images](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/7-0/managing-host-and-cluster-lifecycle/about-vsphere-lifecycle-manager-new/vlcm-baselines-and-images.html).

## Depot Configuration

vCenter gets its updates in one of these ways:

| Source | When to use it |
|--------|----------------|
| VMware online depot (default) | vCenter can reach the internet |
| Extra online depots | Add-ons from server makers and other vendors |
| UMDS shared repository | vCenter has no internet access. Another machine downloads the updates |
| Offline bundle (ZIP file) | You import single updates by hand |

- **You need your own download address.** Since 2025, VMware's online depot addresses are different for each customer and contain a download token. See [Broadcom KB 390121](https://knowledge.broadcom.com/external/article/390121) for vCenter and [KB 390098](https://knowledge.broadcom.com/external/article/390098) for UMDS.
- You can use the internet **or** a UMDS repository, not both at the same time.
- After you change the source, start a sync yourself. It doesn't run at once.

Set this up under **Lifecycle Manager → Settings → Patch Setup**.

Sources: [The vSphere Lifecycle Manager Depot](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/managing-host-and-cluster-lifecycle/working-with-vsphere-lifecycle-manager-depots.html) and [download sources](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/managing-host-and-cluster-lifecycle/working-with-vsphere-lifecycle-manager-depots/configuring-the-vsphere-lifecycle-manager-download-sources-1.html).

## Compliance Scan and Drift Detection

A compliance scan compares the installed software on each host against the cluster image definition.

**Scan output per host:**

| Status | Meaning |
|--------|---------|
| Compliant | Host matches cluster image exactly |
| Non-compliant | One or more components differ from image (version mismatch, missing component, extra component) |
| Incompatible | The image can't be applied, for example because the host runs a newer ESXi version, has too little memory, or has unsupported hardware |
| Unknown | Scan has not run or host is not connected |

Scans run automatically on a schedule (default daily) and on-demand. Force a scan: **Cluster → Updates → Hosts → Check Compliance**.

## Remediation Step by Step

For each host, vLCM:

1. Puts the host in maintenance mode. **With DRS fully automated, running VMs move off by themselves.** Otherwise you move them yourself.
2. Applies the image and restarts the host if needed.
3. Takes the host out of maintenance mode and starts the next one.

**If one host fails, remediation stops for the whole cluster.** Fix that host, then start again.

**HA admission control can block the moves.** vLCM can turn it off during remediation and turn it back on afterwards. While it's off, there's less spare capacity if a host fails.

Sources: [Remediating a Cluster](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/managing-host-and-cluster-lifecycle/using-images-to-install-and-update-esxi-hosts-and-clusters/remediating-a-cluster-or-a-standalone-host-against-a-single-image.html) and [remediation settings](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/managing-host-and-cluster-lifecycle/configuring-vlcm-remediation-settings-1.html).

## One Host at a Time or in Parallel

| Mode | How it works |
|------|--------------|
| One at a time (default) | vLCM puts each host in and out of maintenance mode for you |
| Parallel | vLCM updates several hosts at once, but **only hosts that you already put in maintenance mode** |

With parallel remediation:

- You put hosts in maintenance mode and take them out again yourself. vLCM skips all other hosts.
- You can set the highest number of hosts to update at once.
- **Check that the remaining hosts can run all VMs.** On vSAN, also check that the data stays available while those hosts are out.

Source: [Remediating a Cluster](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/managing-host-and-cluster-lifecycle/using-images-to-install-and-update-esxi-hosts-and-clusters/remediating-a-cluster-or-a-standalone-host-against-a-single-image.html).

## Staging

Staging downloads the update to the hosts **without installing it**. Hosts then spend less time in maintenance mode.

- With images, you can stage separately from vSphere 8.0.
- Hosts don't need to be in maintenance mode for it. By default, vLCM stages to all hosts in the cluster at the same time.
- If you don't stage first, remediation does it for you.

Start it from the cluster's **Updates → Image** page with **Stage**.

Source: [Staging Images to ESXi Hosts](https://techdocs.broadcom.com/us/en/vmware-cis/vsphere/vsphere/8-0/managing-host-and-cluster-lifecycle/using-images-to-install-and-update-esxi-hosts-and-clusters/staging-vlcm-images-to-esxi-hosts-in-a-cluster.html).

## Run the Pre-Check First

On the cluster's **Updates → Image** page, choose **Run Pre-Check**. It looks for problems that would stop remediation, on the cluster and on each host. Fix everything it reports before you start.

Also check these yourself:

- vCenter is **already** on the same version as the new ESXi version, or a newer one.
- Your backup, NSX and storage products support the new ESXi version.
- On vSAN, all objects are healthy and nothing is still copying.
- You have a recent vCenter backup.

## Vendor Add-On Compatibility

Vendor add-ons (OEM bundles) must be explicitly tested and certified against the target ESXi base image version. This is the most common source of remediation failures on OEM hardware.

| Scenario | Symptom | Resolution |
|----------|---------|-----------|
| Add-on not certified for target ESXi version | vLCM blocks remediation with compatibility error | Upgrade vendor add-on to certified version, or wait for certification |
| Add-on not in depot | vLCM cannot download component | Add vendor depot URL or manually import add-on bundle |
| Multiple add-ons conflict | VIB dependency conflict between add-ons | Contact vendor; may require one add-on to be updated |
| ESXi base image newer than add-on max support | Compatibility matrix violation | Downgrade target ESXi version or use newer add-on |

Dell VxRail clusters use the VxRail Manager to compose the cluster image — do not modify the VxRail-managed cluster image directly via vLCM.

## Key vLCM Terms

| Term | vLCM equivalent | VUM/legacy equivalent |
|------|----------------|----------------------|
| Cluster image | Desired software state for the cluster | N/A (no cluster-level concept in VUM) |
| Base image | ESXi installer ISO version | ESXi patch baseline |
| Add-on | OEM bundle (multiple VIBs + metadata) | Host extension baseline |
| Component | A package of one or more VIBs | Individual patch/bulletin |
| Depot | Content repository | VUM download source |
| Staging | Pre-download to host | Patch download stage in VUM |
| Compliance scan | Check against cluster image | Scan against attached baselines |
| Remediation | Apply image to host | Remediate against baselines |
| Pre-check | Run Pre-Check on the image page | Remediation pre-check |
| UMDS | Update Manager Download Service | Update Manager Download Service (same concept) |
