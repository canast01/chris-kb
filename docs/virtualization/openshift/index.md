# OpenShift

<div class="kb-summary">
How to plan, install, run, secure and troubleshoot Red Hat OpenShift Container Platform.

*Applies to: OpenShift Container Platform 4.22*
</div>

<div class="kb-grid">
  <a class="kb-card" href="architecture/">
    <span class="kb-card-title">Architecture</span>
    <span class="kb-card-desc">Control plane topology, design standards, and integrations</span>
  </a>
  <a class="kb-card" href="deploy/">
    <span class="kb-card-title">Deploy</span>
    <span class="kb-card-desc">IPI and UPI installation, RHCOS, air-gap, and post-install validation</span>
  </a>
  <a class="kb-card" href="operations/">
    <span class="kb-card-title">Operations</span>
    <span class="kb-card-desc">oc CLI, health checks, procedures, scripts, upgrades, and backup</span>
  </a>
  <a class="kb-card" href="security/">
    <span class="kb-card-title">Security</span>
    <span class="kb-card-desc">RBAC, OAuth identity providers, etcd encryption, and hardening</span>
  </a>
  <a class="kb-card" href="troubleshooting/">
    <span class="kb-card-title">Troubleshooting</span>
    <span class="kb-card-desc">CrashLoopBackOff, node NotReady, must-gather, and escalation</span>
  </a>
</div>

## In one picture

```d2
direction: down

plan: "Plan" {shape: rectangle}
install: "Install" {shape: rectangle}
operate: "Operate" {shape: rectangle}
secure: "Secure" {shape: rectangle}
troubleshoot: "Troubleshoot" {shape: rectangle}

plan -> install
install -> operate
operate -> secure
secure -> troubleshoot
```

