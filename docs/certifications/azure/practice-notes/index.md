---
tags:
  - azure
  - certifications
description: "Azure certification practice notes: roles and scopes, Azure Policy effects in order, Bicep and Terraform, and which service fits which question."
---
# Azure Certification Practice Notes

<div class="kb-summary">
Short notes on roles, policy and code, and a table from question to answer.

*Applies to: Azure certifications, checked on 2026-12-31*
</div>

## Roles go down the tree

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
m: "Management group"
s: "Subscription"
g: "Resource group"
r: "Resource"
m -> s: "role passes down"
s -> g
g -> r
```

| Role | Can | Can't |
|---|---|---|
| Owner | Everything, also give roles | |
| Contributor | Create and change resources | Give roles |
| Reader | Look | Change anything |
| User Access Administrator | Give roles | Create resources |

- **Roles add up.** Reader on the subscription and Contributor on one group means Contributor in that group.
- **You can't take a role away further down.** Give it lower in the tree instead.
- **Deny assignments exist,** but you can't create one directly. Azure makes them, for example for a deployment stack.

## Policy effects, in the order Azure checks them

1. `disabled`
2. `append` and `modify`
3. `deny`
4. `audit`
5. `manual`
6. `auditIfNotExists`
7. `denyAction`

After the resource is created, Azure checks `auditIfNotExists` and `deployIfNotExists`. An **initiative** is a group of policies that you assign together.

## Bicep, ARM and Terraform

| | ARM template | Bicep | Terraform |
|---|---|---|---|
| Language | JSON | Bicep, becomes ARM JSON | HCL |
| State file | No | No | **Yes, protect it** |
| Other clouds | No | No | Yes |
| Preview changes | what-if | what-if | plan |

## From question to answer

| The question says | Answer |
|---|---|
| Nobody may create public storage, in all subscriptions | Azure Policy with `deny` on the management group |
| A VM reads a secret, without a stored password | Managed identity and Key Vault |
| All traffic must go through one firewall | Route table (UDR) and Azure Firewall |
| Admin rights for two hours, with approval | Privileged Identity Management (PIM) |
| Ask for MFA only from outside the office | Conditional Access |
| Protect a website against SQL injection | Web Application Firewall (WAF) |
| Protect against very large floods of traffic | Azure DDoS Protection |
| Logs of many subscriptions in one place | Diagnostic settings to one Log Analytics workspace |
| Customers sign in to our app | Microsoft Entra External ID |

**Old names in old questions:** Azure AD is Microsoft Entra ID. DDoS Protection *Standard* is now *Network Protection*, and there is a smaller tier, *IP Protection*. New customers can't buy Azure AD B2C since May 1, 2025.

Sources: [policy effects](https://learn.microsoft.com/en-us/azure/governance/policy/concepts/effect-basics), [deny assignments](https://learn.microsoft.com/en-us/azure/role-based-access-control/deny-assignments), [DDoS tiers](https://learn.microsoft.com/en-us/azure/ddos-protection/ddos-protection-sku-comparison), [B2C](https://learn.microsoft.com/en-us/azure/active-directory-b2c/faq).
