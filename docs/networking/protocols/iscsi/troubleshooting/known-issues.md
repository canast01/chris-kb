---
tags:
  - troubleshooting
  - iscsi
  - networking
  - known-issues
description: "Common iSCSI problems with cause and solution: login, CHAP, cloned servers, missing disks after a restart, multipathing and hanging copies."
---
# iSCSI — Known Issues

<div class="kb-summary">
Common iSCSI problems, each with its cause and solution. For an unknown cause, start with [iSCSI Troubleshooting](index.md).

*Applies to: Linux with open-iscsi · Windows Server · VMware ESXi*
</div>

```d2
direction: right

n: "Network\nVLAN, MTU, port 3260"
l: "Login\nIQN, CHAP"
d: "Disk\nassigned, rescan"
m: "Multipath\nboth paths"

n -> l -> d -> m: "check in this order"
```

## Before you begin

- Check that the disk still has a working path before you change anything.
- Never log out from a target while its disks are in use.

---

## Login

| Problem | Cause | Solution |
|---|---|---|
| CHAP fails after a password change | Linux keeps the old one for known targets | Update the stored entry with `iscsiadm -m node -T <iqn> -o update -n node.session.auth.password -v <secret>`, or discover again |
| CHAP fails on Windows only | The secret isn't 12 to 16 characters long | Choose another one on both sides |
| Two servers disturb each other | They're clones with the same IQN | Stop one **at once**, and give it a new name |
| Start of the server takes minutes | It tries addresses that it can't reach | Remove these entries, or limit the discovery |

---

## Disks

| Problem | Cause | Solution |
|---|---|---|
| Disk is gone after a restart | Login isn't automatic | `node.startup = automatic`, or `-IsPersistent $true` on Windows |
| Linux stops in emergency mode at start | The mount waits for a disk that isn't there yet | Add `_netdev` in `/etc/fstab`, and `nofail` if the server can run without it |
| New disk isn't shown | No rescan | `iscsiadm -m session --rescan` |
| Disk got another name | `/dev/sdX` isn't fixed | Use `/dev/mapper/` or the UUID |

---

## Paths and speed

| Problem | Cause | Solution |
|---|---|---|
| Large copies hang, small ones work | Jumbo frames aren't set everywhere | [Test each path](index.md#test-jumbo-frames) |
| Two minutes without I/O when a path fails | Default timeout of 120 seconds | [Shorten it](../sessions/index.md#timeouts-with-multipathing) |
| Only one path on ESXi | Two ports in one subnet without port binding | [Set up port binding](../initiators/index.md#vmware-esxi) |
| ESXi rescan takes very long | Port binding with two subnets | Remove the binding |

## See also

- [iSCSI Troubleshooting](index.md)
- [Initiators](../initiators/index.md)
