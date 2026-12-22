---
tags:
  - azure
  - compute
description: "Azure VM extensions: see what is installed, monitoring agent, run your own script safely, retired extensions to remove, and find out why one fails."
---
# VM Extensions

<div class="kb-summary">
An extension is a small program that Azure installs in a VM: for monitoring, sign-in, security or your own script. It runs with full rights.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

az: "Azure"
ag: "VM agent"
e1: "Monitoring"
e2: "Sign-in with\nEntra ID"
e3: "Your script"

az -> ag: "please install"
ag -> e1
ag -> e2
ag -> e3
```

## What's installed?

```bash
az vm extension list --resource-group <rg> --vm-name <vm> \
  --query "[].{name:name, publisher:publisher, type:typePropertiesType, state:provisioningState}" --output table

az vm get-instance-view --resource-group <rg> --name <vm> --query "instanceView.vmAgent.statuses[0].displayStatus"
```

Nothing works without the VM agent. It must say `Ready`.

## Useful extensions

| Extension | Publisher | For |
|---|---|---|
| `AzureMonitorLinuxAgent`, `AzureMonitorWindowsAgent` | `Microsoft.Azure.Monitor` | Logs and metrics |
| `AADSSHLoginForLinux`, `AADLoginForWindows` | `Microsoft.Azure.ActiveDirectory` | Sign in with Entra ID |
| `CustomScript`, `CustomScriptExtension` | `Microsoft.Azure.Extensions`, `Microsoft.Compute` | Your own script, once |
| `ApplicationHealthLinux`, `ApplicationHealthWindows` | `Microsoft.ManagedServices` | Health of a scale set |

!!! warning "Remove: Azure Diagnostics (WAD and LAD)"
    These were retired on **March 31, 2026** and get no support. The older Log Analytics agent (`MicrosoftMonitoringAgent`, `OmsAgentForLinux`) is retired too. Use the Azure Monitor agent.

Find them on all servers, in **Resource Graph Explorer**:

```kusto
resources
| where type == "microsoft.compute/virtualmachines/extensions"
| extend publisher = tostring(properties.publisher), kind = tostring(properties.type)
| where publisher == "Microsoft.Azure.Diagnostics" or kind in ("MicrosoftMonitoringAgent", "OmsAgentForLinux")
| project vm = split(id, "/")[8], resourceGroup, publisher, kind
```

First check that the new agent sends the same data. Then remove the old one.

## Install the monitoring agent

```bash
az vm extension set --resource-group <rg> --vm-name <vm> --name AzureMonitorLinuxAgent \
  --publisher Microsoft.Azure.Monitor --enable-auto-upgrade true
```

The VM needs a managed identity. And without a **data collection rule** the agent sends nothing. For many servers, use Azure Policy instead of single commands.

## Run your own script

```bash
az vm extension set --resource-group <rg> --vm-name <vm> --name CustomScript \
  --publisher Microsoft.Azure.Extensions --version 2.1 \
  --settings '{"fileUris":["https://<account>.blob.core.windows.net/scripts/setup.sh"]}' \
  --protected-settings '{"commandToExecute":"bash setup.sh", "managedIdentity":{}}'
```

- The script runs as **root or SYSTEM**. Take it only from a place where nobody else can change it.
- Everybody with read rights can see `--settings`. Put anything secret into `--protected-settings`, better still into Key Vault.
- With `managedIdentity`, the VM reads the file with its own identity. It needs the role "Storage Blob Data Reader".
- It runs once. A second time only happens if the settings change, or with `--force-update`.
- It may take at most 90 minutes, and must not restart the server.
- There can be only **one** CustomScript for each VM. For several scripts, use [managed Run Command](https://learn.microsoft.com/azure/virtual-machines/run-command-overview).

## An extension fails

1. Read the message:

```bash
az vm get-instance-view --resource-group <rg> --name <vm> \
  --query "instanceView.extensions[].{name:name, status:statuses[0].displayStatus, message:statuses[0].message}"
```

2. Read the log inside the VM:

| System | Folder |
|---|---|
| Linux | `/var/log/azure/`, `/var/log/waagent.log` |
| Windows | `C:\WindowsAzure\Logs\Plugins\`, `C:\WindowsAzure\Logs\WaAppAgent.log` |

3. Can the VM reach `168.63.129.16` on ports 80 and 32526? The agent needs it. A firewall in the VM must not block it.
4. Can it reach the internet or the storage account?
5. Is the disk full?

If one extension hangs, the others wait. Remove the one that failed with `az vm extension delete` and install it again. What that means depends on the extension: without the sign-in extension, nobody can sign in with Entra ID.

## Sources

- [Extensions](https://learn.microsoft.com/azure/virtual-machines/extensions/overview)
- [End of the diagnostics extension](https://learn.microsoft.com/azure/azure-monitor/agents/diagnostics-extension-overview)
- [Script on Linux](https://learn.microsoft.com/azure/virtual-machines/extensions/custom-script-linux)
- [168.63.129.16](https://learn.microsoft.com/azure/virtual-network/what-is-ip-address-168-63-129-16)

## See also

- [Azure monitoring](../../monitoring/index.md)
- [Virtual Machines](../virtual-machines/index.md)
