---
tags:
  - azure
  - troubleshooting
description: "Common Azure problems: VM not reachable, VM does not start, no internet, sign-in fails, storage says 403, name not found, website shows 502, AKS pod does not start."
---
# Azure — Common Issues

<div class="kb-summary">
The failures that happen most often, with the checks in the right order.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: down

s: "What doesn't work?"
v: "Server not reachable"
b: "Server doesn't start"
r: "403 or\nno rights"
w: "Website 502 or 503"
k: "Pod doesn't start"

s -> v
s -> b
s -> r
s -> w
s -> k
```

## Before you begin

- Is it all users or one? Since when? What was changed then?
- Look at [Service Health](../../monitoring/service-health/index.md) first.
- Don't change several things at once. Otherwise you never know what helped.

## VM isn't reachable

```bash
az vm get-instance-view --resource-group <rg> --name <vm> --query "instanceView.statuses[].displayStatus" --output tsv
az network watcher test-ip-flow --resource-group <rg> --vm <vm> --direction Inbound --protocol TCP --local <vm-address>:443 --remote <your-address>:50000
az network nic show-effective-route-table --resource-group <rg> --name <nic> --output table
```

| Result | Cause | Fix |
|---|---|---|
| Not `VM running` | It's off | Start it, ask why |
| `Deny` with a rule name | Security group | Change that rule. Both groups (subnet and card) must allow it |
| Route to `VirtualAppliance` | Traffic goes through a firewall | Look there. The way back must go through it too |
| Everything allowed | The service in the VM or its own firewall | Next command |

```bash
az vm run-command invoke --resource-group <rg> --name <vm> --command-id RunShellScript --scripts "ss -tlnp; df -h; systemctl --failed"
```

For Windows: `--command-id RunPowerShellScript --scripts "Get-NetTCPConnection -State Listen; Get-Volume"`.

## VM doesn't start

```bash
az vm boot-diagnostics get-boot-log --resource-group <rg> --name <vm>
```

| Message | Cause | Fix |
|---|---|---|
| `AllocationFailed`, `ZonalAllocationFailed` | No space for this size | Other size or zone, or try later |
| `OperationNotAllowed` with *quota* | Quota used up | Request more under **Quotas** |
| Linux waits for a disk or goes into emergency mode | Wrong line in `/etc/fstab` | Serial console, correct the line, add `nofail` |
| Windows wants BitLocker or repairs itself | Update or disk error | Attach the disk to a repair VM: `az vm repair create` |

## VM has no internet

A new subnet is private, without a way out. Set up a [NAT gateway](../../networking/virtual-network/index.md). If a route `0.0.0.0/0` leads to a firewall, it has to be allowed there.

## Name isn't found, or the wrong address

```bash
nslookup <account>.blob.core.windows.net
```

With a private endpoint, a **private** address must come. If a public one comes, the private DNS zone isn't linked with this network, or your own DNS server doesn't forward to `168.63.129.16`. See [Private Link](../../security/private-link/index.md).

## Sign-in fails

Open **Entra ID** → **Sign-in logs**, and look for the user or app at that time. The error code says what's missing: [Authentication](../../security/authentication/index.md). The *activity log* doesn't contain sign-ins.

## 403 when opening data

| Service | First check |
|---|---|
| Storage: `AuthorizationPermissionMismatch` | Data role is missing, such as *Storage Blob Data Reader* |
| Storage: `AuthorizationFailure` | The firewall of the account blocks your address |
| Storage: `KeyBasedAuthenticationNotPermitted` | Access with keys is off. Use `--auth-mode login` |
| Key Vault: `Forbidden` | Role, or the firewall of the vault. The text says which |

New roles need up to 10 minutes.

## Website shows 502 or 503

- **Application Gateway, 502:** the servers behind it are *unhealthy*.

```bash
az network application-gateway show-backend-health --resource-group <rg> --name <gateway> \
  --query "backendAddressPools[].backendHttpSettingsCollection[].servers[].{server:address, state:health, why:healthProbeLog}" --output table
```

- Usually the probe asks for a page that gives 401, 404 or a redirect, or the certificate's name doesn't fit.
- **App Service, 503:** the app is crashing or the plan is full. **Diagnose and solve problems** → **Availability and Performance**.

## Pod in AKS doesn't start

```bash
kubectl describe pod <pod> --namespace <namespace>
kubectl logs <pod> --namespace <namespace> --previous
```

| State | Cause | Fix |
|---|---|---|
| `ImagePullBackOff` | Wrong name, or no right to the registry | `az aks check-acr --resource-group <rg> --name <cluster> --acr <registry>.azurecr.io` |
| `CrashLoopBackOff` | The application ends | Read the log with `--previous` |
| `Pending` | No node has enough space | Look at requests, or add nodes |
| `OOMKilled` | Too little memory | Raise the limit, or find the leak |

## Verify resolution

- The original test works, from the **user's** place.
- It still works after 15 minutes and after a restart.
- Remove test rules again.
- Write down cause and fix, and build an alert that would have shown it earlier.

## Sources

- [Troubleshoot VMs](https://learn.microsoft.com/troubleshoot/azure/virtual-machines/)
- [Allocation errors](https://learn.microsoft.com/troubleshoot/azure/virtual-machines/windows/allocation-failure)
- [502 at Application Gateway](https://learn.microsoft.com/azure/application-gateway/application-gateway-troubleshooting-502)
- [Storage errors](https://learn.microsoft.com/troubleshoot/azure/azure-storage/blobs/authentication/storage-troubleshoot-403-errors)

## See also

- [Azure — Diagnostics](../diagnostics/index.md)
- [Microsoft Azure — Known Issues and Error Codes](../known-issues.md)
