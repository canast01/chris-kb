---
tags:
  - aws
description: "AWS CLI for Systems Manager: sessions, port forwarding, commands on many servers, parameters, maintenance windows, patches and automation."
---
# Systems Manager with the AWS CLI

<div class="kb-summary">
With `aws ssm`, you log in to servers, run commands on many of them, and store settings. Test a command on one server before you send it to all.

*Applies to: AWS CLI v2 with the Session Manager plug-in · AWS Systems Manager*
</div>

```d2
direction: right

y: "You"
s: "Systems Manager"
a: "Agent on the servers\noutgoing port 443"
l: "Result\nand log"

y -> s: "session, command"
a -> s: "asks for work"
a -> l
```

## Sessions

```bash
aws ssm describe-instance-information --query 'InstanceInformationList[].[InstanceId,PingStatus,PlatformName,AgentVersion]' --output table
aws ssm start-session --target <instance-id>

# Reach a database through a server, on your own port 15432
aws ssm start-session --target <instance-id> --document-name AWS-StartPortForwardingSessionToRemoteHost \
  --parameters host=<database-address>,portNumber=5432,localPortNumber=15432
```

Is a server missing? See [A server is missing](../../compute/systems-manager/index.md#a-server-is-missing).

## Commands

```bash
CMD=$(aws ssm send-command --document-name AWS-RunShellScript --targets Key=tag:role,Values=web \
  --parameters 'commands=["df -h /","uptime"]' --max-concurrency 10% --max-errors 1 --query Command.CommandId --output text)

aws ssm list-command-invocations --command-id "$CMD" --details --query 'CommandInvocations[].[InstanceId,Status,CommandPlugins[0].Output]' --output text
```

With `--max-errors 1`, it stops early if something goes wrong. For Windows, use `AWS-RunPowerShellScript`. Don't write passwords into a command, because it's stored in the history.

## Parameters

```bash
aws ssm put-parameter --name /shop/prod/log-level --type String --value info --overwrite
aws ssm get-parameters-by-path --path /shop/prod --recursive --query 'Parameters[].[Name,Type,Version]' --output table
aws ssm get-parameter-history --name /shop/prod/log-level --query 'Parameters[].[Version,Value,LastModifiedUser]' --output table
```

For passwords, use the type `SecureString`, or better [Secrets Manager](../../security/secrets-manager/index.md). `--with-decryption` shows the real value on the screen.

## Maintenance windows

```bash
aws ssm create-maintenance-window --name sunday-patching --schedule 'cron(0 3 ? * SUN *)' --schedule-timezone Europe/Athens \
  --duration 4 --cutoff 1 --no-allow-unassociated-targets
aws ssm describe-maintenance-windows --query 'WindowIdentities[].[WindowId,Name,Enabled,NextExecutionTime]' --output table
aws ssm describe-maintenance-window-executions --window-id <window-id> --query 'WindowExecutions[].[StartTime,Status,StatusDetails]' --output table
```

`--duration 4 --cutoff 1`: the window is open for 4 hours, and nothing new starts in the last hour. Without a time zone, UTC is used.

## Patches

```bash
aws ssm send-command --document-name AWS-RunPatchBaseline --targets Key=InstanceIds,Values=<instance-id> --parameters Operation=Scan
aws ssm describe-instance-patch-states --instance-ids <instance-id> --query 'InstancePatchStates[].[InstanceId,MissingCount,FailedCount,OperationEndTime]' --output table
```

`Operation=Install` installs the patches and **restarts the server** if necessary. See [Patch Manager](../../compute/patch-manager/index.md).

## Inventory

```bash
aws ssm list-inventory-entries --instance-id <instance-id> --type-name AWS:Application --query 'Entries[].[Name,Version]' --output table
```

## Automation

```bash
aws ssm start-automation-execution --document-name AWS-RestartEC2Instance --parameters InstanceId=<instance-id>
aws ssm get-automation-execution --automation-execution-id <id> --query 'AutomationExecution.[AutomationExecutionStatus,FailureMessage]'
```

## Errors

| Message | Meaning |
|---|---|
| `TargetNotConnected` | Agent isn't running, no role, or no way to the endpoints |
| `SessionManagerPlugin is not found` | Install the plug-in on your computer |
| `InvalidInstanceId` with `send-command` | The server isn't managed, or it's stopped |
| `Undeliverable`, `DeliveryTimedOut` | The agent didn't pick up the command |
| `ParameterNotFound` | Wrong name or Region |

## Sources

- [aws ssm](https://docs.aws.amazon.com/cli/latest/reference/ssm/)
- [Port forwarding](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager-working-with-sessions-start.html)

## See also

- [Systems Manager](../../compute/systems-manager/index.md)
- [Patch Manager](../../compute/patch-manager/index.md)
