---
tags:
  - architecture
  - github-actions
description: "Connect GitHub Actions to AWS, Kubernetes, Slack, HashiCorp Vault, Ansible and Terraform without long-lived keys."
---
# GitHub Actions — Integrations

<div class="kb-summary">
Connect a workflow to AWS, Kubernetes, Vault and more, without storing long-lived keys.

*Applies to: GitHub.com, action versions checked in December 2026*
</div>

```d2
direction: down

w: "Workflow"
g: "GitHub:\ngives a short token"
c: "AWS or Vault:\nis it our repository\nand branch?" {shape: diamond}
k: "Access for\na short time"
n: "Refused"
d: "Deploy"

w -> g: asks
g -> c: token
c -> k: yes
c -> n: no
k -> d
```

## Rules for every connection

- **Use short tokens (OIDC), not stored keys**, where the other side supports it
- Give each workflow only the `permissions` it needs
- **Fix the exact version of each action.** Someone can move a tag such as `v6` to other code. GitHub recommends a [lockfile, or the full commit SHA](https://docs.github.com/en/actions/reference/security/secure-use). The examples here use tags because they are easier to read
- For production, use an `environment` where a person must approve

## AWS

```yaml
permissions:
  id-token: write
  contents: read

steps:
  - uses: aws-actions/configure-aws-credentials@v6
    with:
      role-to-assume: arn:aws:iam::123456789012:role/github-actions-prod
      aws-region: eu-west-1

  - name: Deploy to ECS
    run: |
      aws ecs update-service --cluster prod --service app --force-new-deployment
      aws ecs wait services-stable --cluster prod --services app
```

!!! danger "Limit the role in AWS to your repository"
    In the trust policy of the role, check the `sub` value. If you don't limit it, [workflows of other organizations can use your role](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_create_for-idp_oidc.html).

```json
"Condition": {
  "StringEquals": {
    "token.actions.githubusercontent.com:aud": "sts.amazonaws.com",
    "token.actions.githubusercontent.com:sub": "repo:my-org/my-repo:ref:refs/heads/main"
  }
}
```

**Is the repository newer than 15 July 2026?** Then `sub` also holds ID numbers, like `repo:my-org@123456/my-repo@456789:...`. If you use an `environment`, it ends with `:environment:NAME` instead of the branch. See [GitHub's page for AWS](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws).

## Kubernetes

First sign in to the cluster, for example with the AWS step above and `aws eks update-kubeconfig`. Then:

```yaml
- uses: azure/setup-kubectl@v5
  with:
    version: v1.xx.x      # at most one minor version away from your cluster

- name: Deploy
  run: |
    kubectl set image deployment/app app=ghcr.io/${{ github.repository }}:${{ github.sha }}
    kubectl rollout status deployment/app --timeout=300s
```

Or with Helm:

```yaml
- uses: azure/setup-helm@v5

- name: Helm upgrade
  run: |
    helm upgrade --install myapp ./charts/myapp \
      --set image.tag=${{ github.sha }} \
      --wait --timeout 5m
```

If the rollout fails, `kubectl rollout undo deployment/app` or `helm rollback myapp` goes back to the version before.

## HashiCorp Vault

```yaml
- id: vault
  uses: hashicorp/vault-action@v4
  with:
    url: https://vault.example.com
    method: jwt
    jwtGithubAudience: https://vault.example.com
    role: github-actions
    exportEnv: false
    secrets: |
      secret/data/prod/db password | DB_PASSWORD ;
      secret/data/prod/api token | API_TOKEN

- name: Use the secrets
  run: ./deploy.sh
  env:
    DB_PASSWORD: ${{ steps.vault.outputs.DB_PASSWORD }}
    API_TOKEN: ${{ steps.vault.outputs.API_TOKEN }}
```

- The job needs `id-token: write`, the same as for AWS
- In Vault, `bound_audiences` of the role must be exactly the same as `jwtGithubAudience`
- Limit the role in Vault to your repository too, with `bound_subject` or `bound_claims`

## Slack

```yaml
- name: Tell the team
  if: failure()
  uses: slackapi/slack-github-action@v4
  with:
    method: chat.postMessage
    token: ${{ secrets.SLACK_BOT_TOKEN }}
    payload: |
      channel: "C0123ALERTS"
      text: "Deployment failed in ${{ github.repository }}: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}"
```

`channel` is the ID of the channel, not its name.

## Ansible

```yaml
- name: Run the playbook
  uses: dawidd6/action-ansible-playbook@v9
  with:
    playbook: site.yml
    directory: ./ansible
    key: ${{ secrets.ANSIBLE_SSH_KEY }}
    known_hosts: ${{ secrets.SSH_KNOWN_HOSTS }}
    vault_password: ${{ secrets.ANSIBLE_VAULT_PASSWORD }}
    options: |
      --inventory inventory/prod/
      --extra-vars version=${{ github.sha }}
```

[`vault_password` and `known_hosts`](https://github.com/dawidd6/action-ansible-playbook/blob/master/action.yml) are inputs of this action. You don't need your own password file in `/tmp`.

## Terraform

See [Terraform — Integrations](../../../terraform/architecture/integrations/index.md) for a full workflow. It shows the plan in the pull request and applies it only on `main`.

## Jira

The old `atlassian/gajira-*` actions [are no longer maintained](https://github.com/atlassian/gajira-create). Use the GitHub app for Jira, or call the Jira REST API.

## Next

- [Design Standards](../design-standards/index.md)
