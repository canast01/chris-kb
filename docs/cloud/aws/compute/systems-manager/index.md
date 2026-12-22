---
tags:
  - aws
description: "AWS Systems Manager: Session Manager instead of SSH, commands on many servers, Parameter Store, and what to check if a server doesn't appear."
---
# AWS Systems Manager

<div class="kb-summary">
With Systems Manager you log in to servers without SSH, open ports or bastion hosts, and run commands on many at once. A server only has to run the agent, have a role, and reach the service.

*Applies to: AWS Systems Manager · SSM Agent 3.x · AWS CLI v2*
</div>

```d2
direction: right

u: "Administrator\nIAM and MFA"
s: "Systems Manager"
a: "SSM Agent\non the server"
l: "Log in S3 or\nCloudWatch"

u -> s: "start session"
a -> s: "the server connects out\nHTTPS 443"
s -> l: "who did what"
```

No incoming port is needed, because the connection comes from the server.

## Which servers are connected?

```bash
aws ssm describe-instance-information \
  --query 'InstanceInformationList[].[InstanceId,PingStatus,PlatformName,AgentVersion,LastPingDateTime]' --output table
```

`ConnectionLost` means that the server was there before, but doesn't answer now.

## A server is missing

1. **Agent**: Is it running? Amazon Linux, Ubuntu images from AWS and Windows images have it already.

    ```bash
    sudo systemctl status amazon-ssm-agent        # Ubuntu: snap.amazon-ssm-agent.amazon-ssm-agent
    sudo ssm-cli get-diagnostics --output table   # tests everything at once
    ```

2. **Rights**: The instance role needs the policy `AmazonSSMManagedInstanceCore`. Or turn on **Default Host Management Configuration**, which gives the rights to all instances of a Region. It needs IMDSv2.
3. **Network**: The server has to reach `ssm.<region>.amazonaws.com` and `ssmmessages.<region>.amazonaws.com` on port 443. Without internet access, create [VPC endpoints](../../networking/vpc-endpoints/index.md) for both. Their security group has to allow port 443 from the servers.
4. **Wait** a few minutes, or restart the agent.

`ec2messages` is optional today, and doesn't exist in Regions that opened in 2024 or later. You may still find it in older guides.

## Log in

Your computer needs the [Session Manager plugin](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-install-plugin.html).

```bash
aws ssm start-session --target <instance-id>

# Reach a database through a server, on your own port 5432
aws ssm start-session --target <instance-id> \
  --document-name AWS-StartPortForwardingSessionToRemoteHost \
  --parameters '{"host":["<database-host>"],"portNumber":["5432"],"localPortNumber":["5432"]}'
```

Turn on logging in the settings of Session Manager. With port forwarding or SSH, only the start and end are recorded, not the content.

## Commands on many servers

```bash
aws ssm send-command --document-name AWS-RunShellScript \
  --targets Key=tag:environment,Values=test \
  --parameters 'commands=["df -h /"]' \
  --max-concurrency 10% --max-errors 1 --query Command.CommandId --output text

aws ssm list-command-invocations --command-id <command-id> --details \
  --query 'CommandInvocations[].[InstanceId,Status,CommandPlugins[0].Output]' --output text
```

!!! danger "This runs as root"
    Always set `--max-concurrency` and `--max-errors`, and test with a small tag first. The right `ssm:SendCommand` makes somebody an administrator on all servers, so limit it by tag.

## Parameter Store

```bash
aws ssm put-parameter --name /shop/prod/db-host --type String --value db.example.com
aws ssm get-parameter --name /shop/prod/api-key --with-decryption --query Parameter.Value --output text
```

For passwords that have to change automatically, [Secrets Manager](../../security/secrets-manager/index.md) is better.

## Other parts

| Part | For |
|---|---|
| [Patch Manager](../patch-manager/index.md) | Updates |
| Inventory | Installed software |
| State Manager | Keep a setting the way it should be |
| Automation | Procedures with several steps, such as building an AMI |
| Maintenance Windows | Fixed times for tasks |

## Sources

- [Troubleshoot the SSM Agent](https://docs.aws.amazon.com/systems-manager/latest/userguide/troubleshooting-ssm-agent.html)
- [Endpoints of the agent](https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-setting-up-messageAPIs.html)
- [Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html)

## See also

- [Systems Manager commands](../../cli-reference/ssm/index.md)
- [EC2](../ec2/index.md)
