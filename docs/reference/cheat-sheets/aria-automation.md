---
tags:
  - aria-automation
  - automation
description: "Top-10 Aria Automation (vRA) commands for deployment lifecycle, ABX actions, and catalog management via REST API and vra-cli."
---
# Aria Automation Cheat Sheet

*Applies to: All products*

<div class="kb-summary">
Top-10 Aria Automation (vRA) commands for deployment lifecycle, ABX actions, and catalog management via REST API and vra-cli.
</div>
![Aria Automation Cheat Sheet](../../assets/reference-cheat-sheets-aria-automation.svg)

## vra-cli

```bash
read -rsp 'vRA password: ' VRA_PW; echo   # typed, not saved in shell history
vra-cli login --server vra.lab.local --username configadmin --password "$VRA_PW"
unset VRA_PW
vra-cli get deployment                         # list all deployments
vra-cli get deployment --name myapp            # deployment detail
vra-cli get catalog-item                       # available catalog items
vra-cli get cloud-account                      # cloud accounts (vCenter, AWS, etc.)
vra-cli get project                            # projects and members
```

## REST API


!!! danger "API commands that could delete a deployment removed"
    The old block put a password in a command and skipped the certificate check. It listed deployments, then included a command to **delete one**. If anyone used it, find out what was deleted, and contact the app and backup teams. **Don't recreate or restore anything** until they know what was lost. If a real password was used, tell the security team. If a secret may have been exposed, **contact the security team straight away and let them lead**. Keep the logs, and don't copy or share it. Deleting your copy doesn't make it safe again. Use the guide for your version. Before any delete, check the exact deployment, its owner, its data and a tested backup, then get approval. This is general safety guidance. It wasn't checked against a vendor guide.

## See also

- [Aria Automation Procedures](../../../virtualization/vmware/products/aria-automation/operations/procedures/)
- [Aria Automation Troubleshooting](../../../virtualization/vmware/products/aria-automation/troubleshooting/common-issues/)
