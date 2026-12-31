---
tags:
  - governance
  - security
description: "Data governance in plain words: who owns data, who approves access, how to review rights, and how long Microsoft keeps its logs."
---
# Data Governance

<div class="kb-summary">
Who decides about data, who looks after it, and how to check who still has access.

*Applies to: Files, databases, Microsoft 365 and Microsoft Entra ID*
</div>

## Before you begin

You need a list of your most important data. **Start with ten entries**, not with everything.

## Who does what?

| Role | Who | Decides or does |
|---|---|---|
| **Owner** | Head of the department | Who gets access, how sensitive it is, when it's deleted |
| **Steward** | Expert in the department | Keeps the data correct, checks requests |
| **Custodian** | IT | Storage, backup, encryption. **Doesn't decide who gets access** |
| **User** | Everybody else | Uses the data, reports problems |

The most common mistake: IT is the owner of everything, because nobody else said yes.

## From new data to deletion

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
a: "New data"
b: "Name an owner"
c: "Is it sensitive?"
n: "Normal rights\nand backup"
s: "Encrypt, log access,\nowner approves each user"
r: "Review the rights\nregularly"
e: "Delete it on time"
a -> b -> c
c -> n: "no"
c -> s: "yes"
n -> r
s -> r
r -> e
```

How to choose the level: [Data Classification](../data-classification/index.md). How long to keep it: [Data Retention](../data-retention-policy/index.md).

## Review who has access

1. **IT makes the list:** each person and each group with access.
2. **The owner gets it**, with a date for the answer.
3. **The owner decides for each line:** keep, remove, or ask.
4. **IT removes** the rights, and writes down when.
5. **No answer?** Ask their manager. Agree **before** the first review what happens then.
6. **Keep the result** as proof.

```powershell
# members of a group, also through other groups (only reads)
Get-ADGroupMember -Identity '<group>' -Recursive |
  Get-ADUser -Properties LastLogonDate, Enabled |
  Select-Object Name, SamAccountName, Enabled, LastLogonDate |
  Export-Csv .\review.csv -NoTypeInformation -Encoding utf8
```

How often is your decision. PCI DSS asks for **at least every six months** for card data. More: [Access Review](../../access-review/index.md).

## Logs: how long does Microsoft keep them?

| Log | Kept |
|---|---|
| Microsoft 365 audit log, Standard | **180 days** |
| Microsoft 365 audit log, Premium | 1 year for Entra ID, Exchange and SharePoint. Up to 10 years with an extra licence |
| Entra ID sign-ins, Free | **7 days** |
| Entra ID sign-ins, P1 or P2 | **30 days** |

Do you need them for longer? **Send them to your own system from today on.** Old entries don't come back. See [Log Retention](../../operations/log-retention/index.md).

## SQL Server: log who reads a table

```sql
USE master;
CREATE SERVER AUDIT Finance_Audit
  TO FILE (FILEPATH = N'D:\SQLAudit\', MAXSIZE = 1024 MB, MAX_ROLLOVER_FILES = 10)
  WITH (ON_FAILURE = CONTINUE);
ALTER SERVER AUDIT Finance_Audit WITH (STATE = ON);
GO
USE FinanceDB;
CREATE DATABASE AUDIT SPECIFICATION Finance_Reads
  FOR SERVER AUDIT Finance_Audit
  ADD (SELECT, INSERT, UPDATE, DELETE ON dbo.CustomerPayments BY public)
  WITH (STATE = ON);
```

The folder must exist, and the SQL Server account must be allowed to write there. With `CONTINUE` the database keeps working if the log is full. **Then entries are missing.**

## Check

- [ ] Each important data set has an owner who **knows** it
- [ ] The last review of rights has a date and a result
- [ ] Logs are kept as long as your rules demand

Sources: [Microsoft Purview Audit](https://learn.microsoft.com/en-us/purview/audit-solutions-overview), [Entra ID log retention](https://learn.microsoft.com/en-us/entra/identity/monitoring-health/reference-reports-data-retention), [SQL Server Audit](https://learn.microsoft.com/en-us/sql/relational-databases/security/auditing/create-a-server-audit-and-database-audit-specification)

## See also

- [Data protection](../index.md)
- [Compliance standards](../../compliance-standards/index.md)
