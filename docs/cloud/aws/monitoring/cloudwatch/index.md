---
tags:
  - aws
description: "Amazon CloudWatch: important metrics, install the agent for memory and disk, find why metrics are missing, dashboards and costs."
---
# AWS CloudWatch

<div class="kb-summary">
CloudWatch collects the numbers of almost all AWS services by itself. Two important ones are missing for servers: memory and disk space. For these, you need the CloudWatch agent.

*Applies to: Amazon CloudWatch · CloudWatch agent · AWS CLI v2*
</div>

```d2
direction: right

e: "EC2 host\nCPU, network, status"
a: "Agent in the server\nmemory, disk, logs"
s: "Other services\nRDS, load balancer, Lambda"
c: "CloudWatch"
d: "Dashboard"
l: "Alarm"

e -> c: "by itself"
a -> c: "install it"
s -> c: "by itself"
c -> d
c -> l
```

## Important metrics

| Service | Metric | Watch for |
|---|---|---|
| EC2 | `StatusCheckFailed` | Above 0 |
| EC2 | `CPUUtilization`, `CPUCreditBalance` (T types) | High for a long time, or credits near 0 |
| EC2 (agent) | `mem_used_percent`, `disk_used_percent` | Above 85 % |
| EBS | `VolumeQueueLength` | High for a long time |
| ALB | `HTTPCode_Target_5XX_Count`, `TargetResponseTime`, `UnHealthyHostCount` | More than usual |
| RDS | `FreeStorageSpace`, `DatabaseConnections`, `FreeableMemory` | Falling |
| Lambda | `Errors`, `Throttles`, `Duration` | Above 0, or close to the timeout |
| NAT gateway | `ErrorPortAllocation` | Above 0 |

```bash
aws cloudwatch get-metric-statistics --namespace AWS/EC2 --metric-name CPUUtilization \
  --dimensions Name=InstanceId,Value=<instance-id> --statistics Average Maximum --period 300 \
  --start-time <start> --end-time <end> --query 'sort_by(Datapoints,&Timestamp)[].[Timestamp,Average,Maximum]' --output table
```

Look at the **maximum** as well. An average hides short peaks. For response times, use percentiles such as `p99`.

## Install the agent

1. Give the role of the server the policy `CloudWatchAgentServerPolicy`.
2. Install it with [Systems Manager](../../compute/systems-manager/index.md):

    ```bash
    aws ssm send-command --document-name AWS-ConfigureAWSPackage --targets Key=tag:environment,Values=prod \
      --parameters '{"action":["Install"],"name":["AmazonCloudWatchAgent"]}'
    ```

3. Save the settings in Parameter Store, with a name that begins with `AmazonCloudWatch-`. The policy only allows reading these.
4. Start it with the document `AmazonCloudWatch-ManageAgent`.

A small configuration for Linux:

```json
{
  "metrics": {
    "append_dimensions": { "InstanceId": "${aws:InstanceId}" },
    "metrics_collected": {
      "mem": { "measurement": ["mem_used_percent"] },
      "disk": { "measurement": ["used_percent"], "resources": ["/", "/data"], "drop_device": true }
    }
  }
}
```

## Metrics of the agent are missing

```bash
sudo /opt/aws/amazon-cloudwatch-agent/bin/amazon-cloudwatch-agent-ctl -a status
sudo tail -50 /opt/aws/amazon-cloudwatch-agent/logs/amazon-cloudwatch-agent.log
```

| In the log or status | Cause |
|---|---|
| `AccessDenied` for `PutMetricData` | The policy is missing at the role |
| `AccessDenied` for `GetParameter` | The name of the parameter doesn't begin with `AmazonCloudWatch-` |
| Timeout | No way to `monitoring.<region>.amazonaws.com`. Use a [VPC endpoint](../../networking/vpc-endpoints/index.md) or NAT |
| `stopped` | Start it, and look for an error in the configuration |
| All fine, but nothing in the console | Look under the namespace **CWAgent**, not under EC2 |

## Good to know

- EC2 sends values every 5 minutes. *Detailed monitoring* sends them every minute, and costs money.
- Values of one minute are kept for 15 days, of 5 minutes for 63 days, and of one hour for 15 months. Old charts look smoother because of that.
- Metrics belong to a Region. With *cross-account observability*, one account can see the metrics and logs of others.
- A server that was deleted disappears from the search after two weeks.

## Costs

Own metrics cost money for each combination of name and dimensions. A dimension such as a user number or a request number can create thousands of them. Metrics of AWS services are mostly free.

## Sources

- [Metrics](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/working_with_metrics.html)
- [Agent: what it needs](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/prerequisites.html)
- [Agent: troubleshooting](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/troubleshooting-CloudWatch-Agent.html)

## See also

- [CloudWatch alarms](../cloudwatch-alarms/index.md)
- [CloudWatch commands](../../cli-reference/cloudwatch/index.md)
