---
tags:
  - gpu
  - ai
  - local-ai
description: "Install and update the NVIDIA driver on Ubuntu, RHEL and Rocky Linux, choose a branch with long support, and use the GPU in containers."
---
# NVIDIA GPU Drivers

<div class="kb-summary">
Choose a driver, install it, and keep it working after updates.

*Applies to: NVIDIA data center and RTX GPUs on Linux*
</div>

```d2
direction: down
a: "Choose a branch"
b: "Install the driver"
c: "Restart"
q: "Does nvidia-smi work?" {shape: diamond}
d: "Set up containers"
e: "Troubleshooting"
a -> b -> c -> q
q -> d: "Yes"
q -> e: "No"
```

!!! note "What was checked"
    The facts come from the [NVIDIA](https://docs.nvidia.com/datacenter/tesla/) documentation, read in December 2026. Nothing here was run on a production server.

## Before you begin

- **Access:** root, or an account that may use `sudo`, and console access
- **Changes:** plan a restart. Stop every program that uses the GPU first
- **Names:** replace anything in `<angle_brackets>` with your own value

## What Do You Have?

```bash
lspci | grep -i nvidia
nvidia-smi
cat /proc/driver/nvidia/version
```

## Choose a Driver

For servers, choose a branch with long support:

| Branch | Type | Fixes until |
|---|---|---|
| 580 | Long support | June 2028 |
| 595 | Production | March 2027 |
| 620 | Long support | September 2029 |

The dates are from [NVIDIA's list](https://docs.nvidia.com/datacenter/tesla/drivers/latest/supported-drivers-and-cuda-toolkit-versions.html), from November 2026. Older ones, such as 535 and 550, aren't on it any more.

**Old cards:** 580 is the last branch for Maxwell, Pascal and Volta, such as the P40, P100 and V100. Don't go higher.

### Which CUDA does it run?

| Program built with | Needs at least driver |
|---|---|
| CUDA 13 | 580 |
| CUDA 12 | 525 |
| CUDA 11 | 450 |

Newer drivers run older programs too. For new features of a CUDA version, you may need the driver that came with it. See [CUDA compatibility](https://docs.nvidia.com/deploy/cuda-compatibility/).

## Install on Ubuntu

Use Ubuntu's own packages if you can. They're signed, so they work with Secure Boot.

```bash
ubuntu-drivers list --gpgpu
ubuntu-drivers install --gpgpu nvidia:<branch>-server
apt install nvidia-utils-<branch>-server
reboot
```

Use NVIDIA's own repository only if Ubuntu doesn't have the branch you need. Follow [NVIDIA's Ubuntu guide](https://docs.nvidia.com/datacenter/tesla/driver-installation-guide/latest/ubuntu.html), and **don't mix the two sources**.

## Install on RHEL and Rocky

This is for version 9. First turn on the CodeReady Builder (Rocky: `crb`) and EPEL repositories. See [NVIDIA's guide](https://docs.nvidia.com/datacenter/tesla/driver-installation-guide/latest/red-hat-enterprise-linux.html).

```bash
dnf install kernel-devel-matched kernel-headers
dnf config-manager --add-repo https://developer.download.nvidia.com/compute/cuda/repos/rhel9/x86_64/cuda-rhel9.repo
dnf module enable nvidia-driver:580-open
dnf install nvidia-open
reboot
```

- `580-open` stays on branch 580. With `open-dkms` you always get the newest
- `open` is the kernel part for Turing cards and newer. Older cards need the `proprietary` kind, on branch 580
- **RHEL 10** has no module streams. Red Hat offers signed kernel modules there, and these work with Secure Boot

## Secure Boot

If the driver is built on your server, its key must be trusted. The installer may ask you for a password. At the next start, a blue screen opens **on the console**. Choose **Enroll MOK**, and type that password.

If you miss it, the driver doesn't load. Don't turn Secure Boot off to fix this: enroll the key instead.

```bash
mokutil --sb-state
```

## Use the GPU in Containers

The container uses the server's driver. Add NVIDIA's repository with [its guide](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html), then:

```bash
apt install nvidia-container-toolkit    # RHEL and Rocky: dnf
nvidia-ctk runtime configure --runtime=docker
systemctl restart docker
docker run --rm --gpus all ubuntu nvidia-smi
```

Restarting Docker restarts your containers. The second command changes `/etc/docker/daemon.json`, so keep a copy first.

## Do You Need the CUDA Toolkit?

Only to **build** software. To run PyTorch or Ollama, you don't.

If you need it, install `cuda-toolkit` from NVIDIA's repository. Don't install the package called `cuda`: it can bring another driver with it.

## Update the Driver

1. Check that your programs support the new driver, and read NVIDIA's release notes.
2. Test it on one server.
3. Stop all programs that use the GPU:

    ```bash
    nvidia-smi --query-compute-apps=pid,process_name --format=csv
    ```

4. Update, and restart the server.

After an update without a restart, you often see `Driver/library version mismatch`. That's expected: restart.

### Kernel updates

With DKMS, the driver is built again for each new kernel. Check that it worked **before** you restart:

```bash
dkms status
```

The new kernel must be in the list as `installed`. Don't stop kernel updates for good to protect the driver. You'd miss security fixes.

## Verify

```bash
nvidia-smi
systemctl status nvidia-persistenced
```

- `nvidia-smi` shows every card, and the driver you expect
- It still works after a second restart
- `nvidia-persistenced` runs. It keeps the driver loaded, so that programs start faster
- Your own program works, and not only `nvidia-smi`

## See also

- [Troubleshooting](../troubleshooting/index.md)
- [Install Ollama](../../ollama/install-notes/index.md)
- [Monitoring](../monitoring/index.md)
