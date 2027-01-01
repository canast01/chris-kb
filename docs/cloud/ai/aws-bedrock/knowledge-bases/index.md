---
tags:
  - ai
  - aws
description: "Let a model answer from your own documents with Amazon Bedrock Knowledge Bases: the two kinds, how to sync, ask and test, and how to fix bad answers."
---
# Bedrock Knowledge Bases

<div class="kb-summary">
Let a model answer from your own documents.

*Applies to: Amazon Bedrock Knowledge Bases*
</div>

```d2
vars: {d2-config: {pad: 12}}
direction: down
*.style.font-size: 26
(* -> *)[*].style.font-size: 24
s: "Your files in S3"
c: "Cut into pieces,\nstored as numbers"
q: "Question"
f: "Find the pieces\nthat fit best"
m: "Model writes\nthe answer"
s -> c: "sync"
q -> f
c -> f
f -> m
```

## Two kinds

| | Managed | Customer-managed |
|---|---|---|
| Storage for the search | AWS runs it | You choose and pay it, for example OpenSearch Serverless or S3 Vectors |
| Models for it | AWS chooses, you can change it | You choose |
| Good for | **Start here**: AWS recommends it | You need control over the storage |

**Watch the cost:** some storage costs money each hour, also without questions. S3 Vectors is cheap if questions are rare.

## Documents

- Text, Markdown, HTML, Word, Excel, CSV and PDF, up to **50 MB** for each file.
- They are cut into pieces of about 300 tokens. For long manuals try *hierarchical*.
- **Clean up first.** Old and double documents give wrong answers.
- **Who may read what?** Without filters, everyone who can ask gets answers from **all** documents.

## Sync after each change

New files aren't found until you sync. Only changes are processed.

```bash
aws bedrock-agent list-data-sources --knowledge-base-id <kb-id>
aws bedrock-agent start-ingestion-job --knowledge-base-id <kb-id> --data-source-id <ds-id>
aws bedrock-agent list-ingestion-jobs --knowledge-base-id <kb-id> --data-source-id <ds-id> \
  --query 'ingestionJobSummaries[0].[status,statistics]'
```

Look at `numberOfDocumentsFailed`. "Complete" doesn't mean that every file worked.

## Ask

First look **only at the pieces it finds**. This is the best test:

```bash
aws bedrock-agent-runtime retrieve --knowledge-base-id <kb-id> \
  --retrieval-query text="How do I replace a disk?" \
  --query 'retrievalResults[].[score,content.text]' --output text
```

## Bad answers

| You see | Do |
|---|---|
| The right piece isn't found | Synced? Try other words. Change how documents are cut |
| Right piece, wrong answer | Better model, or a clearer instruction |
| Old information | Delete the old file **and sync** |
| Nothing at all | Look at failed documents. Scanned PDFs need a *parser* |
| Invented things | Tell the model to say "I don't know". Use a grounding check in [guardrails](../security/index.md) |

Write down 20 real questions with the right answers. Test them after each change.

Sources: [two kinds](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base.html), [files](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-ds.html), [sync](https://docs.aws.amazon.com/bedrock/latest/userguide/kb-data-source-sync-ingest.html), [storage](https://docs.aws.amazon.com/bedrock/latest/userguide/knowledge-base-setup.html)

## See also

- [Model access](../model-access/index.md)
- [Security](../security/index.md)
