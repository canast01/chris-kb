---
description: "Aria Suite Lifecycle commands: sshd control, password checks, log files and patch clean-up, plus the REST API swagger pages, from Broadcom's 8.18 documentation."
tags:
  - aria-lcm
  - operations
  - vmware

---
# Aria Suite Lifecycle — CLI Reference

<div class="kb-summary">
Shell commands Broadcom's Aria Suite Lifecycle 8.18 guide documents on the appliance, and its REST API reference. Most tasks are done in the web interface.

*Applies to: VMware Aria Suite Lifecycle 8.18 (up to Patch 10)*
</div>

## Before you begin

<!-- b1-asl -->
Facts come from Broadcom's **VMware Aria Suite Lifecycle 8.18** documentation ([PDF](https://techdocs.broadcom.com/content/dam/broadcom/techdocs/us/en/pdf/vmware/aria/aria-suite-lifecycle/vmware-aria-suite-lifecycle-8-18.pdf)). Nothing was run on a real system. Earlier versions of this page used `vracli`, which is an Aria Automation tool, and API paths that aren't in
Broadcom's guide; they've been removed.

```mermaid
flowchart LR
    W["Web interface<br/>(most tasks)"] --> L["Aria Suite Lifecycle"]
    S["SSH as root<br/>(few commands)"] --> L
    A["REST API<br/>(swagger-ui)"] --> L
```

## Commands in Broadcom's Guide

```text
/usr/bin/systemctl enable sshd
/usr/bin/systemctl disable sshd
/usr/bin/systemctl start sshd
/usr/bin/systemctl stop sshd
more /etc/shadow
passwd
rm -r /data/tmp_patch_storage
```

The last one is only for Patch 10 installs coming from Patch 3.

## Log Files

| File | Contents |
|---|---|
| `/var/log/vrlcm/vrlcm-server.log` | Engine log |
| `/var/log/vrlcm/vrlcm-xserver.log` | Service-layer log |

## REST API

- Lifecycle API reference: `https://<host>/api/swagger-ui/`
- Content Management API reference: `https://<host>/lcm/cms/api/swagger-ui/`
- Examples in the guide include `/lcm/lcops/api/v2/environments` and `/lcm/request/api/v2/requests/<id>`.

---

## See also

- [Aria Suite Lifecycle — Procedures](../procedures/)
- [Aria Suite Lifecycle — Scripts](../scripts/)
- [Aria Suite Lifecycle — Health Checks](../health-checks/)
