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


```text title="Expected output"
Successfully authenticated to vra.lab.local
Deployment ID: deploy-a4f2c8e9-1b3d-4e7f-9c2a-5d6e7f8g9h0i | Name: webapp-prod | Status: ACTIVE | Owner: configadmin
Deployment ID: deploy-b5g3d9f0-2c4e-5f8g-0d3b-6e7f8g9h0i1j | Name: database-cluster | Status: ACTIVE | Owner: sysadmin
Deployment ID: deploy-c6h4e0g1-3d5f-6g9h-1e4c-7f8g9h0i1j2k | Name: cache-layer | Status: PROVISIONING | Owner: configadmin
...
Deployment: myapp | Status: ACTIVE | Created: 2024-01-15T09:32:15Z | Last Modified: 2024-01-18T14:22:08Z | Resources: 12
Catalog Item: CentOS-8-Template | Type: Machine | Status: PUBLISHED | Project: IT-Operations
Catalog Item: Windows-Server-2022 | Type: Machine | Status: PUBLISHED | Project: IT-Operations
Catalog Item: Ubuntu-22.04-LTS | Type: Machine | Status: PUBLISHED | Project: IT-Operations
...
Cloud Account: vCenter-Primary | Type: vSphere | Region: us-west-1 | Status: CONNECTED
Cloud Account: AWS-Production | Type: AWS | Region: us-east-1 | Status: CONNECTED
Cloud Account: Azure-Dev | Type: Azure | Region: eastus | Status: DISCONNECTED
...
Project: IT-Operations | Members: 8 | Owner: configadmin | Status: ACTIVE
Project: Development | Members: 5 | Owner: devlead | Status: ACTIVE
Project: Finance-Systems | Members: 3 | Owner: financeadmin | Status: ACTIVE
...
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Unable to connect to vra.lab.local:443 - connection refused` | Verify the vRA server hostname/IP is correct and the service is running with `systemctl status vra-server`. |
    | `Error: Authentication failed - Invalid credentials` | Confirm the username and password are correct; check if the account is locked or expired in vRA's identity provider. |
    | `Error: No deployments found - insufficient permissions` | Ensure the configadmin user has the appropriate project membership or global admin role assigned in vRA. |
## REST API


!!! danger "API commands that could delete a deployment removed"
    The old block put a password in a command and skipped the certificate check. It listed deployments, then included a command to **delete one**. If anyone used it, find out what was deleted, and contact the app and backup teams. **Don't recreate or restore anything** until they know what was lost. If a real password was used, tell the security team. If a secret may have been exposed, **contact the security team straight away and let them lead**. Keep the logs, and don't copy or share it. Deleting your copy doesn't make it safe again. Use the guide for your version. Before any delete, check the exact deployment, its owner, its data and a tested backup, then get approval. This is general safety guidance. It wasn't checked against a vendor guide.

## See also

- [Aria Automation Procedures](../../../virtualization/vmware/products/aria-automation/operations/procedures/)
- [Aria Automation Troubleshooting](../../../virtualization/vmware/products/aria-automation/troubleshooting/common-issues/)
