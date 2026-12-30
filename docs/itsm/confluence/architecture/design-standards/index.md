---
tags:
  - confluence
  - architecture
description: "Simple standards for Confluence: server sizes, spaces, page names, labels, permissions, templates and clean-up rules that stay manageable."
---
# Confluence — Architecture Standards

<div class="kb-summary">
Simple rules that keep Confluence fast and easy to use.

*Applies to: Confluence Data Center 9.2 LTS, 10.2 LTS, 11.0 and 11.1 · Confluence Cloud where a section says so*
</div>

```d2
direction: right
a: "Clear\nspaces"
b: "One owner\nper space"
c: "Rights by\ngroup"
d: "Regular\nclean-up"
a -> b
b -> c
c -> d
```

These are **our rules**, not limits from Atlassian. Lines with a link come from Atlassian.

## Servers

| Topic | Rule |
|---|---|
| Memory per node | [At least 10 GB](https://confluence.atlassian.com/doc/clustering-with-confluence-data-center-790795847.html). Atlassian splits it: 2 GB system, 4 GB Confluence, 2 GB helper processes, 2 GB Synchrony |
| Bigger | Measure first. Add memory only if the numbers show a need |
| Nodes | Atlassian finds 2 to 4 enough for most companies. Each must carry the load alone if another stops |
| Place | All nodes in one data center or region, with the same time zone and the same Confluence version |
| Local home | Fast **local** disk. No NFS |
| Database | On its own server. Never use the built-in H2 for real work |

The license counts **people**, not nodes.

## Size Limits to Know

[Atlassian's guardrails](https://confluence.atlassian.com/doc/confluence-guardrails-1141488948.html) are numbers above which Confluence may get slow:

| What | Number |
|---|---|
| Spaces | 10,000 |
| Pages and other items in the index, newest versions only | 10,000,000 |
| `entities.xml` in a space import | 5 GB |

## Spaces

| Kind | For | Key, for example |
|---|---|---|
| Team | How a team works, and its contacts | `NETOPS` |
| Service | One system: design, runbooks, known problems | `MAIL` |
| Project | Work with an end date. Archive it afterwards | `DCMOVE` |

- **Choose the key well.** It's in every link
- Each space has one named **owner** and a home page that says what belongs there
- If a space has no owner any more, find a new one or archive it

## Pages

- **Title:** what the reader looks for, such as `Mail - Restart the gateway`. A title can exist only once in a space
- At most four levels in the tree. Nobody finds the fifth
- Put facts in **one** place, and link to it. Copies grow old
- Use templates for things you write often: runbook, decision, meeting

## Labels

- Small letters and a hyphen: `runbook`, `needs-review`
- Keep a short list of allowed labels on one page. Too many labels help nobody

## Permissions

- Give rights to **groups**, not to single people
- Rights belong to the **space**. Use page restrictions only for a few pages
- Personal data and passwords don't belong in Confluence. Put passwords in a password vault

## Clean Up

- Once a year, each owner gets [the list of old pages](../../operations/scripts/index.md#old-pages) in the space
- Archive old spaces. Don't delete them
- Set [retention rules](../../operations/procedures/index.md#old-versions-and-trash) after you ask who must keep old versions

## See also

- [Access Control](../../security/access-control/index.md)
- [Procedures](../../operations/procedures/index.md)
- [How It Works](../how-it-works/index.md)
