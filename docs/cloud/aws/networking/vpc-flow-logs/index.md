---
tags:
  - aws
  - networking
description: "VPC Flow Logs: turn them on, read a record, useful queries for CloudWatch and Athena, what they don't show, and costs."
---
# AWS VPC Flow Logs

<div class="kb-summary">
Flow logs record who talked to whom, on which port, and whether it was allowed. They don't show the content. Use them for blocked connections, security questions and traffic costs.

*Applies to: Amazon VPC · AWS CLI v2*
</div>

```d2
direction: right

n: "Network interfaces\nin the VPC"
f: "Flow log"
c: "CloudWatch Logs\nfast questions"
s: "S3\ncheap, long time"
i: "Logs Insights"
a: "Athena"

n -> f
f -> c -> i
f -> s -> a
```

## Turn them on

To S3, with useful additional fields:

```bash
aws ec2 create-flow-logs --resource-type VPC --resource-ids <vpc-id> --traffic-type ALL \
  --log-destination-type s3 --log-destination arn:aws:s3:::<bucket>/flow-logs/ \
  --max-aggregation-interval 60 \
  --log-format '${version} ${account-id} ${interface-id} ${srcaddr} ${dstaddr} ${srcport} ${dstport} ${protocol} ${packets} ${bytes} ${start} ${end} ${action} ${log-status} ${pkt-srcaddr} ${pkt-dstaddr} ${flow-direction} ${tcp-flags}'

aws ec2 describe-flow-logs --query 'FlowLogs[].[FlowLogId,ResourceId,FlowLogStatus,DeliverLogsStatus,DeliverLogsErrorMessage]' --output table
```

You **can't change** the format later. You have to delete the flow log and create a new one.

## Read a record

```text
2 123456789012 eni-0a1b2c3d 10.20.16.10 10.20.4.20 51234 5432 6 10 4249 1766400000 1766400060 REJECT OK
```

`10.20.16.10` tried to reach port `5432` of `10.20.4.20` with TCP (`6`), and was blocked.

| You see | Meaning |
|---|---|
| REJECT | A security group or network ACL blocked it |
| ACCEPT for the request, REJECT for the answer | Network ACL |
| ACCEPT, but the application gets no answer | The server itself: its firewall, or no program |
| No record at all | The packet never arrived: route, DNS or the wrong address |
| `NODATA` | No traffic in this time |
| `SKIPDATA` | Records were lost |

## Questions in CloudWatch Logs Insights

```text
filter action = "REJECT" and dstAddr = "10.20.4.20"
| stats count(*) as tries by srcAddr, dstPort
| sort tries desc
| limit 20
```

```text
stats sum(bytes) / 1073741824 as gb by srcAddr, dstAddr
| sort gb desc
| limit 20
```

The second one shows the largest talkers. With a custom format, you may have to split the line with `parse` first.

## Questions in Athena

In the VPC console, open the flow log and choose **Generate Athena integration**. It creates the table and some queries for you.

```sql
SELECT srcaddr, dstaddr, dstport, count(*) AS tries
FROM   vpc_flow_logs
WHERE  action = 'REJECT' AND day = '2026/12/22'
GROUP  BY srcaddr, dstaddr, dstport
ORDER  BY tries DESC
LIMIT  20;
```

Always limit the date, because Athena charges for the data that it reads. The name of the table and the date column depend on how the table was created.

## Good to know

- Records come with a delay of some minutes. They're no help for live watching. For that, use `tcpdump` in the server or Traffic Mirroring.
- Behind a NAT gateway or a load balancer, `srcaddr` is the address of the one in between. The fields `pkt-srcaddr` and `pkt-dstaddr` show the original.
- Not recorded: requests to the DNS server of AWS, the metadata address 169.254.169.254, DHCP, and the time service 169.254.169.123. For DNS, use Route 53 Resolver query logs.
- Many REJECT records from the internet are normal. Scanners try all addresses.

## Costs

The amount of data is what you pay for. S3 is much cheaper than CloudWatch Logs. Set a [lifecycle rule](../../storage/s3-lifecycle/index.md) and use the Parquet format for large networks.

## Sources

- [Flow logs](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html)
- [Fields](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html)
- [Limitations](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs-limitations.html)

## See also

- [Security groups](../security-groups/index.md)
- [CloudWatch Logs](../../monitoring/cloudwatch-logs/index.md)
