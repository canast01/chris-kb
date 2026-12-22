---
tags:
  - networking
description: "Set up an iSCSI initiator on Linux, Windows Server and VMware ESXi: name, discovery, login, CHAP, automatic start, and port binding."
---
# iSCSI Initiators

<div class="kb-summary">
Set up the server side of iSCSI: give it a unique name, find the storage, log in over both networks, and make it reconnect after a restart.

*Applies to: RHEL 8 to 10 and Ubuntu 22.04 or later · Windows Server 2019 to 2025 · VMware ESXi 8*
</div>

```d2
direction: right

n: "1. Unique IQN"
s: "2. Allow it on\nthe storage"
d: "3. Discover on\nboth networks"
l: "4. Log in\nautomatically"
m: "5. Check the paths,\nthen use the disk"

n -> s -> d -> l -> m
```

!!! warning "One IQN for each server"
    Two servers with the same name see the same disks and can destroy the data. This happens with **cloned** servers. Check the name before the first login.

---

## Linux

```bash
sudo dnf install iscsi-initiator-utils device-mapper-multipath   # RHEL
sudo apt install open-iscsi multipath-tools                      # Ubuntu

# 1. Name. For a cloned server, create a new one
cat /etc/iscsi/initiatorname.iscsi
echo "InitiatorName=$(sudo iscsi-iname)"      # shows a new name to put into the file

# 3. Discover, on each network
sudo iscsiadm -m discovery -t sendtargets -p 10.10.1.10
sudo iscsiadm -m discovery -t sendtargets -p 10.10.2.10

# 4. Log in now, and after each restart
sudo iscsiadm -m node -T <target-iqn> --login
sudo iscsiadm -m node -T <target-iqn> -o update -n node.startup -v automatic
sudo systemctl enable --now iscsid multipathd
```

Set up [multipathing](../multipathing/index.md#linux) **before** you create a file system. In `/etc/fstab`, use the option `_netdev`, so the system waits for the network.

**CHAP:** set it in `/etc/iscsi/iscsid.conf` **before** the discovery. Later changes in this file don't reach targets that are already known.

```ini
node.session.auth.authmethod = CHAP
node.session.auth.username = <user>
node.session.auth.password = <secret>
```

Only root may read this file: `sudo chmod 600 /etc/iscsi/iscsid.conf`.

---

## Windows Server

```powershell
# Service and name
Set-Service MSiSCSI -StartupType Automatic
Start-Service MSiSCSI
(Get-InitiatorPort | Where-Object ConnectionType -eq "iSCSI").NodeAddress

# Discover on both networks
New-IscsiTargetPortal -TargetPortalAddress 10.10.1.10 -InitiatorPortalAddress 10.10.1.21
New-IscsiTargetPortal -TargetPortalAddress 10.10.2.10 -InitiatorPortalAddress 10.10.2.21
Get-IscsiTarget

# One login for each path
Connect-IscsiTarget -NodeAddress <target-iqn> -IsPersistent $true -IsMultipathEnabled $true `
  -TargetPortalAddress 10.10.1.10 -InitiatorPortalAddress 10.10.1.21
Connect-IscsiTarget -NodeAddress <target-iqn> -IsPersistent $true -IsMultipathEnabled $true `
  -TargetPortalAddress 10.10.2.10 -InitiatorPortalAddress 10.10.2.21
```

Install [MPIO](../multipathing/index.md#windows-server) first. For CHAP, add `-AuthenticationType ONEWAYCHAP -ChapUsername <user> -ChapSecret <secret>`. The secret needs 12 to 16 characters.

---

## VMware ESXi

```bash
# Software adapter and its name
esxcli iscsi software set --enabled=true
esxcli iscsi adapter list

# Add the storage and look for disks
esxcli iscsi adapter discovery sendtarget add -A vmhba64 -a 10.10.1.10
esxcli storage core adapter rescan -A vmhba64
```

**Port binding, yes or no?**

| Your network | Port binding |
|---|---|
| All iSCSI ports in **one** subnet | **Yes.** Each VMkernel port has exactly one active network card, and none in standby |
| **Two** subnets, one for each path | **No** |

```bash
# Only with one subnet
esxcli iscsi networkportal add -A vmhba64 -n vmk1
esxcli iscsi networkportal add -A vmhba64 -n vmk2
```

---

## Sources

- [open-iscsi README](https://github.com/open-iscsi/open-iscsi/blob/master/README)
- Microsoft: [Connect-IscsiTarget](https://learn.microsoft.com/powershell/module/iscsi/connect-iscsitarget)
- Broadcom: [when to use port binding](https://knowledge.broadcom.com/external/article/317719/considerations-for-using-software-iscsi.html)

## See also

- [Targets](../targets/index.md)
- [Multipathing](../multipathing/index.md)
