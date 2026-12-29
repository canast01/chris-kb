---
tags:
  - git
  - architecture
description: "Connect GitLab and GitHub to pipelines, Jira, webhooks, LDAP, SAML and container registries, with the checks that keep it safe."
---
# Git — Integrations

<div class="kb-summary">
How to connect GitLab or GitHub to other tools, safely.

*Applies to: Git 2.50+ (latest 2.98, Dec 2026) · GitLab Self-Managed 19.5–19.7 · GitHub Enterprise Server 3.20–3.23*
</div>

```d2
direction: right
g: "GitLab or GitHub"
i: "LDAP or SAML\nwho you are"
c: "Pipelines"
j: "Jira"
h: "Your own tool"
i -> g: "sign-in"
g -> c: "push"
g -> j: "ticket number"
g -> h: "signed webhook"
```

!!! note "What was checked"
    The facts come from the Git, GitLab and GitHub documentation, read in December 2026. Git commands and scripts marked **tested** ran with Git 2.50.1 on one Mac, in throwaway repositories. **Nothing was run on a real GitLab or GitHub server.** Try it on a test server first.

## Before you begin

- **Access:** admin of the project. For LDAP and SAML, admin of the server
- **Changes:** sign-in settings can lock everyone out. Keep one local admin account that works without LDAP or SAML
- **Names:** replace anything in `<angle_brackets>`, and `gitlab.example.com`, with your own values

## Pipelines

- GitHub: see [GitHub Actions](../../../../automation/github-actions/index.md)
- GitLab: a file `.gitlab-ci.yml` in the repository. Jobs run on a *runner*, which asks GitLab for work over HTTPS

## Jira

| You have | Use |
|---|---|
| Jira Cloud and GitLab | The app **GitLab for Jira Cloud** |
| Jira Data Center and GitLab | **Settings > Integrations > Jira** in the project |
| GitHub | The app **GitHub for Atlassian** |

Put the ticket number in the branch, commit or merge request: `OPS-42 Retry the DNS check`. Jira then shows the link.

With *smart commits*, a message can also add a comment or log time:

```text
OPS-42 #comment Tested on two servers #time 2h
```

The email address of the commit must match exactly one Jira user.

## Webhooks

A webhook sends a message to your tool when something happens. **Anyone who knows the address can send a false one.** So check the signature before you use the content.

| Platform | Set up | Your tool checks |
|---|---|---|
| **GitHub** | A webhook secret | Header `X-Hub-Signature-256` |
| **GitLab 19.1+** | **Generate signing token** | Headers `webhook-signature`, `webhook-id`, `webhook-timestamp` |
| Older GitLab | A secret token | Header `X-Gitlab-Token`. It's the plain secret, so it's weaker |

Use the examples from [GitHub](https://docs.github.com/en/webhooks/using-webhooks/validating-webhook-deliveries) or [GitLab](https://docs.gitlab.com/user/project/integrations/webhooks/). Three rules:

1. Check the **raw** message, before anything reads it as JSON
2. Compare with a constant-time function, such as `hmac.compare_digest` in Python. Not with `=` or `==`
3. With GitLab, refuse a message with an old timestamp, so nobody can send it again

## LDAP for GitLab

```ruby
# /etc/gitlab/gitlab.rb
gitlab_rails['ldap_enabled'] = true
gitlab_rails['ldap_servers'] = {
  'main' => {
    'label' => 'Company',
    'host' => 'ldap.example.com',
    'port' => 636,
    'uid' => 'sAMAccountName',
    'encryption' => 'simple_tls',
    'verify_certificates' => true,
    'base' => 'OU=Users,DC=example,DC=com',
    'user_filter' => '(memberOf=CN=GitLab-Users,OU=Groups,DC=example,DC=com)'
  }
}
```

Keep the account and password out of this file. GitLab has an encrypted file for them:

```bash
sudo gitlab-rake gitlab:ldap:secret:edit EDITOR=vim
sudo gitlab-ctl reconfigure
sudo gitlab-rake gitlab:ldap:check
```

In the encrypted file:

```yaml
main:
  bind_dn: 'CN=svc-gitlab,OU=Service,DC=example,DC=com'
  password: '<password>'
```

The check must show some users. Then test with a normal account, in a private browser window, **before** you close your admin session.

## SAML for GitLab

Follow the [GitLab guide](https://docs.gitlab.com/integration/saml/). Two points matter:

- The fingerprint of the certificate must match. When your sign-in service gets a new certificate, **nobody can sign in with SAML** until you change it. Put the date in your calendar
- A wrong or missing `groups_attribute` blocks **all** users when you use required groups

## Container Registry

In a GitLab pipeline, GitLab gives the job its own short-lived password:

```bash
echo "$CI_REGISTRY_PASSWORD" | docker login "$CI_REGISTRY" -u "$CI_REGISTRY_USER" --password-stdin
docker build -t "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHA" .
docker push "$CI_REGISTRY_IMAGE:$CI_COMMIT_SHA"
```

`--password-stdin` keeps the password out of the process list.

## See also

- [Authentication](../../security/authentication/index.md)
- [Ports](../ports.md)
- [Jira](../../../jira/index.md)
