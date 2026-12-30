---
tags:
  - architecture
  - dell
description: "How Dell PowerProtect Data Domain works, what it connects to, its ports and our design rules."
---
# Data Domain — Architecture

<div class="kb-summary">
Dell PowerProtect DD (Data Domain) is a purpose-built backup appliance with inline global deduplication via the SISL engine. DD Boost sends only new data from the backup server. How much space you save depends on your data.

*Applies to: Dell PowerProtect Data Domain, DD OS 7.13.1 to 8.9*
</div>

<div class="kb-grid kb-grid-3">
  <a class="kb-card" href="how-it-works/">
    <div class="kb-card-icon">⚙️</div>
    <div class="kb-card-title">How It Works</div>
    <div class="kb-card-desc">SISL dedup engine, DDFS/MTree namespace, DDBoost source-side filtering, DD Replicator, cloud tier.</div>
  </a>
  <a class="kb-card" href="integrations/">
    <div class="kb-card-icon">🔗</div>
    <div class="kb-card-title">Integrations</div>
    <div class="kb-card-desc">Veeam, Commvault, NetBackup, PowerStore and Dell AIOps.</div>
  </a>
  <a class="kb-card" href="design-standards/">
    <div class="kb-card-icon">📐</div>
    <div class="kb-card-title">Design Standards</div>
    <div class="kb-card-desc">MTree layout, replication topology, retention lock and a build checklist.</div>
  </a>
  <a class="kb-card" href="ports/">
    <div class="kb-card-icon">🔌</div>
    <div class="kb-card-title">Ports</div>
    <div class="kb-card-desc">Which network ports are confirmed, and which to check with Dell.</div>
  </a>
</div>
