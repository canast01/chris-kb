---
tags:
  - aws
  - certifications
description: "AWS CLF-C02 day 5: RDS, Aurora, DynamoDB, Redshift, ElastiCache and database migration, with 50 questions."
---
# CLF-C02 Day 5 — Databases

<div class="kb-summary">
Which database fits, and the difference between Multi-AZ and read replicas.

*Applies to: AWS Certified Cloud Practitioner (CLF-C02). Facts checked on 2026-12-31*
</div>

## Learn First

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
(* <-> *)[*].style.font-size: 24
q: "What do you need?" {shape: diamond}
r: "RDS or Aurora\ntables and SQL"
n: "DynamoDB\nkeys, any size"
w: "Redshift\nreports"
q -> r
q -> n
q -> w
```

| Service | For |
|---|---|
| RDS | MySQL, PostgreSQL, MariaDB, Oracle, SQL Server. AWS does updates and backups |
| Aurora | MySQL or PostgreSQL made by AWS. Faster, up to 15 read replicas |
| DynamoDB | NoSQL without servers, answers in milliseconds |
| ElastiCache | Keeps answers in memory, in front of a database |
| DAX | The same, only for DynamoDB |
| Redshift | Data warehouse: reports on lots of data |
| DocumentDB | MongoDB |
| Neptune | Connections, such as friends of friends |
| Timestream | Values over time, such as sensors |
| Athena | SQL directly on files in S3 |
| DMS | Moves databases to AWS |

**The favorite trick question**

| | Multi-AZ | Read replica |
|---|---|---|
| For | **Staying online** | **Speed** |
| Copies | At once | A little later |
| Takes over by itself | Yes | No |
| Can you read from it? | No, except with two standbys (DB cluster) | Yes |

**Backups:** RDS keeps automatic ones for 1 to 35 days. Your own snapshots stay until you delete them.

## Abbreviations

??? note "Open the list"

    | Acronym | Definition |
    |---|---|
    | `RDS` | Relational Database Service |
    | `SQL` | Structured Query Language (database query language) |
    | `OLTP` | Online Transaction Processing (many small fast transactions) |
    | `OLAP` | Online Analytical Processing (complex queries on large data) |
    | `BI` | Business Intelligence (data analysis and reporting) |
    | `ETL` | Extract, Transform, Load (data pipeline process) |
    | `DMS` | Database Migration Service |
    | `SCT` | Schema Conversion Tool |
    | `DAX` | DynamoDB Accelerator (in-memory cache for DynamoDB) |
    | `RCU` | Read Capacity Unit |
    | `WCU` | Write Capacity Unit |
    | `CDC` | Change Data Capture |
    | `GSI` | Global Secondary Index |
    | `LSI` | Local Secondary Index |
    | `PITR` | Point-In-Time Recovery |

## 50 Questions

Answer first, then tap the question to check.

??? question "Q1. What does RDS manage for you vs running DB on EC2?"

    - **RDS manages:** OS patching, DB engine patching, backups, scaling, hardware.
    - **You manage:** data, schema, queries, access, security groups.
    - **EC2 DB:** YOU manage everything above plus OS and DB patching.

??? question "Q2. Which database engines does RDS support?"

    MySQL, PostgreSQL, MariaDB, Oracle, SQL Server, Amazon Aurora.

??? question "Q3. Difference between RDS Multi-AZ and Read Replicas?"

    - **Multi-AZ:** SYNCHRONOUS replication → HIGH AVAILABILITY → automatic failover.
    - **Read Replica:** ASYNCHRONOUS replication → PERFORMANCE → read scaling only.
    - **Multi-AZ with ONE standby:** standby CANNOT be read from (failover only).
    - **Multi-AZ DB cluster (TWO standbys):** standbys CAN be read from.
    - **Read Replica:** CAN be read from. Can be in different region.
    - **EXAM TRAP:** Read Replicas ≠ failover. Only Multi-AZ = failover.

??? question "Q4. Can you use Read Replica for automatic failover?"

    NO. Read Replicas are for read scaling only. Multi-AZ handles failover.

    - **Failover time for Multi-AZ:** about 1-2 minutes (DNS updates automatically).

??? question "Q5. What is Amazon Aurora?"

    AWS cloud-native relational DB. MySQL + PostgreSQL compatible. 5x faster than MySQL, 3x faster than PostgreSQL. 6 copies across 3 AZs. Storage auto-grows in 10GB increments to 256TB (older versions 128TB).

??? question "Q6. How much faster is Aurora vs MySQL?"

    Up to 5x faster than standard MySQL.

??? question "Q7. What is Aurora Serverless?"

    Aurora that auto-starts, scales capacity, and pauses based on demand.

    - **Paused:** $0 cost. Good for: dev/test, variable/unpredictable load.
    - **ACU:** Aurora Capacity Unit (unit of compute for Serverless).

??? question "Q8. What is DynamoDB?"

    Fully managed NoSQL key-value + document database. Serverless. Single-digit millisecond performance at ANY scale. From 1 item to 10 petabytes — same ms latency.

??? question "Q9. What type of database is DynamoDB?"

    NoSQL — key-value and document store.

    - **NoSQL:** Not only SQL. Flexible schema. No rigid table structure.

??? question "Q10. Which DB service requires no server management and scales automatically?"

    DynamoDB — fully serverless NoSQL. Also Aurora Serverless.

??? question "Q11. What is DynamoDB DAX?"

    DynamoDB Accelerator — in-memory cache for DynamoDB. Microsecond response times (vs ms for DynamoDB).

    - **Cache HIT:** serve from DAX, no DynamoDB charge.
    - **Cache MISS:** fetch from DynamoDB, cache it, serve.

??? question "Q12. DAX vs ElastiCache — when to use each?"

    - **DAX:** ONLY for DynamoDB caching. Same API as DynamoDB.
    - **ElastiCache:** for RDS, MySQL, or any other general caching needs.

??? question "Q13. What is Amazon ElastiCache?"

    Managed in-memory caching (Redis or Memcached). Sub-millisecond latency. Reduces database load for repeated queries.

??? question "Q14. What is Amazon Redshift?"

    Data warehouse for analytics. OLAP workloads. Columnar storage. Petabyte-scale. Use for BI and complex analytical queries. NOT for transactional workloads (use RDS/DynamoDB for OLTP).

??? question "Q15. Difference between OLTP and OLAP?"

    - **OLTP:** many small fast transactions (INSERT/UPDATE). Use RDS/DynamoDB.
    - **Example:** ATM, e-commerce orders, trading transactions.
    - **OLAP:** complex queries on large historical datasets. Use Redshift.
    - **Example:** revenue by region, risk analysis, regulatory reporting.

??? question "Q16. Which database for MongoDB workloads?"

    Amazon DocumentDB — MongoDB-compatible managed document database.

??? question "Q17. What is Amazon Neptune?"

    Graph database. Data stored as nodes and edges.

    - **Use for:** social networks, fraud detection, knowledge graphs.

    Graph queries are 100x faster than relational JOINs at scale.

??? question "Q18. Which DB for immutable cryptographically verifiable transactions?"

    - **Old answer:** Amazon QLDB. AWS ended it in 2025.
    - **Today:** Aurora PostgreSQL with audit tables, or S3 Object Lock for files.

    You should not see it on the exam any more.

??? question "Q19. IoT sensors sending data every second. Which DB?"

    Amazon Timestream — managed time-series database. New customers use Timestream for InfluxDB.

??? question "Q20. What is AWS DMS?"

    Database Migration Service — migrate DBs to AWS with minimal downtime. Full Load (copy existing) + CDC (capture ongoing changes) = near-zero downtime.

    - **CDC:** Change Data Capture.

??? question "Q21. What is a homogeneous database migration?"

    - **Same engine:** Oracle on-prem → Oracle on RDS.

    DMS only. No schema conversion needed.

??? question "Q22. What is a heterogeneous database migration?"

    - **Different engines:** Oracle → Aurora PostgreSQL.

    Use AWS Schema Conversion Tool (SCT) first, then DMS.

??? question "Q23. Which service assists with schema conversion?"

    AWS Schema Conversion Tool (SCT) — converts schema and SQL code between database engines. Free desktop application.

??? question "Q24. Company wants max read performance for RDS MySQL?"

    Add Read Replicas — distribute read queries across multiple replicas.

    - **App:** reads to replica endpoints, writes to primary endpoint only.

??? question "Q25. What happens during RDS Multi-AZ failover?"

    AWS automatically switches DNS endpoint to the standby (about 1-2 min). Zero data loss (synchronous replication). App must handle reconnect.

??? question "Q26. Which DB natively replicates across multiple AWS regions?"

    DynamoDB Global Tables — multi-region, multi-active replication. Write anywhere, replicated to all regions in &lt;1 second.

??? question "Q27. Aurora storage auto-scaling increment?"

    10GB — grows automatically in 10GB increments up to 256TB (older versions 128TB). No downtime.

??? question "Q28. Gaming leaderboard with millions of concurrent users?"

    DynamoDB with DAX — serverless, any scale, microsecond latency.

??? question "Q29. ElastiCache engine with persistence and pub/sub?"

    Redis — more feature-rich. Sorted sets (perfect for leaderboards), persistence, pub/sub, replication, transactions.

??? question "Q30. ElastiCache for simple high-throughput caching?"

    Memcached — simpler, multi-threaded, no persistence. Pure caching.

??? question "Q31. Run SQL queries on S3 data without loading into a database?"

    YES — Amazon Athena. Serverless. $5/TB scanned. Query S3 directly.

??? question "Q32. Company needs SQL queries on S3 data lake?"

    Amazon Athena — define table in Glue Catalog, query S3 with SQL.

    - **Use Parquet format:** columnar = scan less data = cheaper + faster.

??? question "Q33. Difference between RDS and database on EC2?"

    - **RDS managed:** AWS handles OS, DB patching, backups, HA, scaling.
    - **EC2 DB:** YOU handle everything. More control, much more work.
    - **Use EC2 when:** unsupported engine, need OS access, special config.

??? question "Q34. Which scenario requires database on EC2 rather than RDS?"

    Unsupported engine (IBM DB2, Sybase), OS-level access needed, Oracle RAC clustering, specific legacy version not in RDS.

??? question "Q35. What is Aurora Global Database?"

    Single Aurora database spanning multiple regions. Sub-second replication. RPO &lt; 1 second, RTO &lt; 1 minute. Up to 5 secondary regions.

??? question "Q36. How many Aurora Read Replicas can you have?"

    Up to 15 read replicas. Very small lag (shared distributed storage, usually &lt; 100 ms).

    - **RDS for MySQL, MariaDB and PostgreSQL:** also up to 15, with more lag.

??? question "Q37. Which DB for content management storing JSON documents?"

    Amazon DocumentDB — MongoDB-compatible. JSON documents stored naturally. No complex JOINs needed for nested document data.

??? question "Q38. Financial company needs unalterable transaction history?"

    S3 Object Lock in compliance mode (files), or Aurora PostgreSQL with audit tables.

    - **Old answer:** Amazon QLDB. AWS ended it in 2025.

??? question "Q39. What makes Redshift different from RDS for analytics?"

    - **Redshift:** COLUMNAR storage — only reads columns needed for query.
    - **RDS:** ROW storage — must read entire row even if only 2 columns needed.
    - **For analytics:** columnar = 10-100x faster and cheaper.

??? question "Q40. Cache most frequently run RDS queries?"

    Amazon ElastiCache — cache query results, reduce DB load.

    - **TTL:** Time to Live (how long to keep data in cache before refreshing).

??? question "Q41. Primary key structure in DynamoDB?"

    - **Partition key (required) + optional sort key:** composite primary key.
    - **GSI:** Global Secondary Index (query on non-key attributes).
    - **LSI:** Local Secondary Index (alternative sort key).

??? question "Q42. E-commerce site needing fast scalable product catalog?"

    DynamoDB — flexible schema (different attributes per product), single-digit ms latency, auto-scales for Black Friday traffic.

??? question "Q43. DynamoDB consistency types?"

    Eventually consistent reads (default, cheaper). Strongly consistent reads (request option, 2x cost, no lag).

    - **Use strong consistency:** financial balances, inventory counts.

??? question "Q44. RDS feature for compliance by maintaining automated backups?"

    Automated backups — daily snapshot + transaction logs every 5 min.

    - **PITR:** Point-In-Time Recovery — restore to any 5-minute window.
    - **Retention:** 1-35 days (you configure).

??? question "Q45. RDS automated backup retention period?"

    1 to 35 days. Default varies by engine.

    - **Manual snapshots:** kept UNTIL YOU DELETE THEM (no expiry).

??? question "Q46. SQL queries on S3 data without servers?"

    Amazon Athena — serverless, no cluster to manage, pay per TB scanned.

??? question "Q47. Social network needing to find connections between users?"

    Graph database — Amazon Neptune. Nodes=people, Edges=connections. 100x faster than relational JOINs for connected data at scale.

??? question "Q48. What is Amazon Redshift Serverless?"

    Redshift that auto-provisions and scales capacity. Pay per RPU-second. Good for sporadic analytics workloads.

    - **RPU:** Redshift Processing Unit.

??? question "Q49. Purpose of RDS parameter group?"

    Container for DB engine configuration values. Like my.cnf for MySQL or postgresql.conf. Managed by AWS in RDS.

    - **Static parameters:** require reboot. Dynamic: applied immediately.

??? question "Q50. Which is correct about DynamoDB? A) Must manage servers B) Supports SQL natively C) Single-digit ms latency D) Key-value only"

    C — Single-digit millisecond performance at ANY scale.

    - **A is wrong:** serverless. B: uses its own API (PartiQL for SQL-like).
    - **D:** key-value AND document, with GSI for rich queries.

## Next

- [Day 6: Networking](day-06.md)
- [The whole plan](index.md)
