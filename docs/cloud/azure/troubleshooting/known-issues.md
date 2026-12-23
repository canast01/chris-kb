---
tags:
  - azure
  - troubleshooting
  - known-issues
description: "Azure error codes explained: deployments, quotas, locks, policies, names, networks, sign-in and Kubernetes, with cause and solution."
---
# Microsoft Azure — Known Issues and Error Codes

<div class="kb-summary">
Error codes you see in Azure, what they mean and what to do.

*Applies to: Azure CLI 2.x*
</div>

```d2
direction: right

e: "Error code"
w: "Who says it?"
d: "Resource Manager"
i: "Entra ID:\nAADSTS…"
s: "The service"

e -> w
w -> d
w -> i
w -> s
```

## Before you begin

The portal often shows only *Deployment failed*. The real reason is one level lower:

```bash
az deployment operation group list --resource-group <rg> --name <deployment> \
  --query "[?properties.provisioningState=='Failed'].properties.statusMessage.error" --output json
```

---

## Deployment

| Problem | Cause | Solution |
|---|---|---|
| `AuthorizationFailed` | Role is missing, or not active yet | The text says which action at which resource. Wait up to 10 minutes after a new role |
| `RequestDisallowedByPolicy` | A policy forbids it | The text names the policy. Change the deployment, or ask for an [exemption](../governance/azure-policy/index.md) |
| `ScopeLocked` | A lock | Ask who set it and why, before anybody removes it |
| `MissingSubscriptionRegistration` | The service isn't switched on in the subscription | `az provider register --namespace <Microsoft.Name>`, then wait some minutes |
| `InvalidTemplateDeployment` | Collection of errors | Look at the details below it |
| `StorageAccountAlreadyTaken` | Name is used somewhere in the world | Another name |
| `Conflict`, `AnotherOperationInProgress` | Something else is changing it right now | Wait, then try again |
| `TooManyRequests` (429) | Too many calls | Wait as long as `Retry-After` says. Fewer calls in parallel |

---

## Space and quotas

| Problem | Cause | Solution |
|---|---|---|
| `AllocationFailed`, `ZonalAllocationFailed` | Azure has no space for this size right now | Other size, zone or time. A higher quota doesn't help |
| `SkuNotAvailable` | This size isn't available for you in this region | `az vm list-skus --location <region> --size Standard_D4 --output table` |
| `OperationNotAllowed` with *quota*, `QuotaExceeded` | Your limit is used up | Request more under **Quotas** |

---

## Network

| Problem | Cause | Solution |
|---|---|---|
| `InUseSubnetCannotBeDeleted` | Something is still in the subnet, often a forgotten network card or private endpoint | `az network vnet subnet show --resource-group <rg> --vnet-name <vnet> --name <subnet> --query 'ipConfigurations[].id'` |
| `SubnetIsFull` | No free addresses | Other subnet, or make it larger |
| New rule doesn't act on a running connection | Existing connections may keep going | End the connection, for example restart the service |
| Peering says *Disconnected* | It was removed on one side | Remove it on the other side too, and set up both again |

---

## Sign-in

| Problem | Cause | Solution |
|---|---|---|
| `AADSTS50076`, `AADSTS50079` | Second factor is required | Sign in again: `az login --tenant <tenant-id>` |
| `AADSTS53003` | Conditional Access blocks it | Sign-in log → tab *Conditional Access* shows the policy |
| `AADSTS7000222` | The password of the app has ended | New password, or better a [managed identity](../identity/managed-identities/index.md) |
| `AADSTS700016` | App doesn't exist in this tenant | Wrong tenant or wrong ID |

More codes: [Authentication](../security/authentication/index.md).

---

## Kubernetes (AKS)

| Problem | Cause | Solution |
|---|---|---|
| `ImagePullBackOff` from your registry | Cluster has no right | `az aks update --resource-group <rg> --name <cluster> --attach-acr <registry>` |
| Node `NotReady` | Node is full, or can't reach the control plane | `kubectl describe node <node>`, then check outgoing ports: [Ports](../architecture/ports.md) |
| Upgrade hangs | A *PodDisruptionBudget* allows no move | `kubectl get pdb --all-namespaces` |

## Sources

- [Deployment errors](https://learn.microsoft.com/azure/azure-resource-manager/troubleshooting/common-deployment-errors)
- [Sign-in errors](https://learn.microsoft.com/entra/identity-platform/reference-error-codes)
- [Troubleshoot AKS](https://learn.microsoft.com/troubleshoot/azure/azure-kubernetes/welcome-azure-kubernetes)

## See also

- [Azure — Common Issues](common-issues/index.md)
- [AWS — Known Issues](../../aws/troubleshooting/known-issues.md)
- [Active Directory — Known Issues](../../../compute/windows-server/active-directory/troubleshooting/known-issues.md)
