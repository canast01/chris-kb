---
tags:
  - architecture
  - github-actions
---
# GitHub Actions — Integrations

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
    run: aws ecs update-service --cluster prod --service app --force-new-deployment
```

```yaml
# Deploy via kubectl
- uses: azure/setup-kubectl@v5
  with:
    version: v1.30.0

- name: Deploy
  run: |
    kubectl set image deployment/app app=ghcr.io/${{ github.repository }}:${{ github.sha }}
    kubectl rollout status deployment/app --timeout=300s

# Helm
- uses: azure/setup-helm@v5
  with:
    version: v3.15.0

- name: Helm upgrade
  run: |
    helm upgrade --install myapp ./charts/myapp \
      --set image.tag=${{ github.sha }} \
      --wait --timeout 5m
```
```yaml
- name: Notify on failure
  if: failure()
  uses: slackapi/slack-github-action@v4
  with:
    method: chat.postMessage
    token: ${{ secrets.SLACK_BOT_TOKEN }}
    payload: |
      channel: "C0123ALERTS"
      text: "Deployment failed in ${{ github.repository }} (${{ github.ref_name }}): ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}"
```
```yaml
- id: vault
  uses: hashicorp/vault-action@v4
  with:
    url: https://vault.example.com
    method: jwt
    jwtGithubAudience: https://vault.example.com
    role: github-actions
    secrets: |
      secret/data/prod/db password | DB_PASSWORD;
      secret/data/prod/api token | API_TOKEN

- name: Use secrets
  run: ./deploy.sh
  env:
    DB_PASSWORD: ${{ steps.vault.outputs.DB_PASSWORD }}
    API_TOKEN: ${{ steps.vault.outputs.API_TOKEN }}
```
```yaml
- name: Run Ansible playbook
  uses: dawidd6/action-ansible-playbook@v9
  with:
    playbook: site.yml
    directory: ./ansible
    key: ${{ secrets.ANSIBLE_SSH_KEY }}
    inventory: |
      [webservers]
      web01.example.com
      web02.example.com
    options: |
      --extra-vars "version=${{ github.sha }}"
      --vault-password-file /tmp/vault_pass
```
```yaml
- uses: hashicorp/setup-terraform@v4
  with:
    terraform_version: 1.9.0

- name: Terraform Plan
  run: |
    terraform init
    terraform plan -out=plan.tfplan
  env:
    TF_VAR_image_tag: ${{ github.sha }}
    ARM_CLIENT_ID: ${{ secrets.AZURE_CLIENT_ID }}

- name: Terraform Apply
  if: github.ref == 'refs/heads/main'
  run: terraform apply plan.tfplan
```
Jira: the `atlassian/gajira-*` actions are deprecated and no longer maintained (see https://github.com/atlassian/gajira-create).

---

```d2
direction: down

component_a: "Component A" {shape: rectangle}
component_b: "Component B" {shape: rectangle}
component_c: "Component C" {shape: rectangle}

component_a -> component_b: uses
component_b -> component_c: uses
```

## See also

- [Github Actions — Design Standards](../design-standards/)
