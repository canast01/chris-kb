---
tags:
  - powercli
  - powershell
  - automation
  - networking
  - firewall
  - ports
  - vsphere
description: "How to check the network connections that PowerCLI needs."
---
# PowerCLI — Ports and Network Requirements

<div class="kb-summary">
How to check the network connections that PowerCLI needs.

*Applies to: VCF PowerCLI 9.1*
</div>

```d2
direction: down

powercli_computer: "PowerCLI computer" {shape: rectangle}
firewall_or_proxy: "Firewall or proxy" {shape: rectangle}
vcenter_on_tcp: "vCenter on TCP 443" {shape: rectangle}
certificate_check: "Certificate check" {shape: rectangle}
sign_in_and_access: "Sign-in and access" {shape: rectangle}

powercli_computer -> firewall_or_proxy
firewall_or_proxy -> vcenter_on_tcp
vcenter_on_tcp -> certificate_check
certificate_check -> sign_in_and_access
```

## Before you begin

PowerCLI connects **out** to each product's API, so it doesn't need an incoming port for
normal use. Some browser sign-in methods can use a local port for a short time, so check
the guide for yours.

## PowerCLI Connections

| From | To | Usual port |
|---|---|---|
| PowerCLI computer | vCenter | TCP 443 |
| PowerCLI computer | An ESX host, only for a direct connection | TCP 443 |
| PowerCLI computer | Another product, such as NSX or VCF Operations | Check that product's guide |

Ports can be changed. Some commands, such as guest file transfers, can connect to more
systems. Check the **product's port list for your version**, and any proxy in between.
Don't open ports between every system.

Online installation also needs access to your PowerShell repository. Offline installation
doesn't.

## Verify

On Windows, this tests one TCP connection, but **not the certificate, your sign-in or
access**:

```powershell
Test-NetConnection -ComputerName vc.example.com -Port 443
```

Then make a [read-only connection](../deploy/index.md#first-connection) with certificate
checks on. See [connecting to vCenter](https://techdocs.broadcom.com/us/en/vmware-cis/vcf/vcf-9-0-and-later/9-1/administration-sdks-cli-and-tools/introduction-to-vmware-vsphere-powercli/managing-vsphere-with-powercl/connecting-to-a-vcenter-server-system/connect-to-a-vsphere-server.html).
Don't copy its example that uses `-Protocol http` or a typed password.

---

## See also

- [PowerCLI — Architecture](../how-it-works/)
- [vCenter — Ports](../../vcenter/architecture/ports.md)
- [NSX — Ports](../../nsx/architecture/ports.md)
- [Ansible — Ports](../../../../../automation/ansible/architecture/ports.md)
