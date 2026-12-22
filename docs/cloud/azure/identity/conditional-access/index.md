---
tags:
  - azure
  - identity
description: "Conditional Access: the five rules to begin with, a safe introduction with report-only mode, how rules work together, and finding out why sign-in failed."
---
# Conditional Access

<div class="kb-summary">
Conditional Access rules say when somebody may sign in: with a second factor, from a known device, or not at all. One wrong rule can lock out the whole company, so always test first.

*Applies to: Microsoft Entra ID P1 or P2*
</div>

```d2
direction: right

s: "Sign-in"
c: "All matching rules\nare collected"
b: "One blocks?"
g: "All requirements\nmet?"
no: "No access"
ok: "Access"

s -> c -> b
b -> no: "yes"
b -> g: "no"
g -> ok: "yes"
g -> no: "no"
```

## How rules work together

- **All** matching rules apply. There's no order.
- A rule that blocks always wins.
- An **exclusion** in a rule wins over an inclusion in the same rule.
- The rules apply **after** the password is right. They don't replace protection against guessing passwords.

## The first five rules

Microsoft has templates for all of them: **Conditional Access** → **New policy from template**.

| Rule | Why |
|---|---|
| Second factor for all users | Stops most stolen passwords |
| Phishing-resistant method for administrators | Codes and push messages can be stolen with fake sites |
| Block old protocols | They can't ask for a second factor |
| Protect registering a second factor | Otherwise a thief registers their own |
| Second factor if the sign-in is risky (P2) | Reacts to stolen sessions and strange places |

Then: only managed devices for important applications, and blocking the "device code flow" where nobody needs it. Attackers use it for phishing. If your administrators use `az login --use-device-code`, make an exception for them.

## Introduce a rule safely

1. Check that both [emergency accounts](../entra-id/index.md#emergency-accounts) can sign in. **Exclude them** from the rule.
2. Create the rule as **Report-only**.
3. Wait at least a week, including the end of a month. Look at **Insights and reporting** or the sign-in logs.
4. Test single people with **What If**.
5. Look for applications and scripts that sign in as a user. They'll fail. Change them to a managed identity.
6. Turn the rule on for a small group first.
7. **Keep a second administrator session open** and test from a private browser window.
8. Turn it on for everybody, and watch the failed sign-ins.

Report-only rules that need a managed device can still ask people on Mac, iOS, Android and Linux for a certificate. Exclude these systems while you test.

## See all rules

```bash
az rest --method GET --url "https://graph.microsoft.com/v1.0/identity/conditionalAccess/policies" \
  --query "value[].{name:displayName, state:state, id:id}" --output table
```

If this gives `403`, the Azure CLI doesn't have the right to read these rules in your directory. Use the Entra admin center, or PowerShell with `Connect-MgGraph -Scopes Policy.Read.All` and `Get-MgIdentityConditionalAccessPolicy`.

Save the rules regularly as a file. A rule that somebody deleted can be restored for 30 days, but a file also shows you what changed.

## Why was sign-in blocked?

1. Entra admin center → **Monitoring & health** → **Sign-in logs** → the failed entry.
2. **Conditional Access** shows each rule: success, failure, or not applied.
3. Click on the rule. You see which condition matched.

| Code | Meaning |
|---|---|
| 53003 | A rule blocked it |
| 50076, 50079 | Second factor needed, or not registered yet |
| 53000 | Device isn't compliant |
| 53001 | Device isn't joined to the domain |

## Common mistakes

| Mistake | Result |
|---|---|
| No emergency accounts | Everybody is locked out, and only Microsoft Support can help. That can take days |
| "All users" and "All resources" with a block | The same |
| Excluding a whole country, office or team for ever | That's where the attack comes from |
| Trusting the office network instead of asking for a second factor | One infected PC in the office is enough |
| Exclusion groups that nobody checks | They get bigger every year. Review them every three months |

## Sources

- [Plan Conditional Access](https://learn.microsoft.com/entra/identity/conditional-access/plan-conditional-access)
- [Templates](https://learn.microsoft.com/entra/identity/conditional-access/concept-conditional-access-policy-common)
- [Report-only mode](https://learn.microsoft.com/entra/identity/conditional-access/concept-conditional-access-report-only)
- [Block the device code flow](https://learn.microsoft.com/entra/identity/conditional-access/policy-block-authentication-flows)

## See also

- [Entra ID](../entra-id/index.md)
- [Authentication](../../security/authentication/index.md)
