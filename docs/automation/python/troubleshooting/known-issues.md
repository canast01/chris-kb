---
tags:
  - troubleshooting
  - python
  - automation
  - known-issues
description: "Catalog of known Python scripting bugs, error codes, and workarounds covering virtual environments, dependency management, SSL, and REST API integrations."
---
# Python (Automation Scripts) — Known Issues and Error Codes

<div class="kb-summary">
Catalog of known Python scripting bugs, error codes, and workarounds covering virtual environments, dependency management, SSL, and REST API integrations.

*Applies to: supported Python releases (3.11 – 3.15 as of 2026-11-26) for infrastructure automation scripts*
</div>
![Python (Automation Scripts) — Known Issues and Error Codes](../../../assets/automation-python-troubleshooting-known-issues.svg)





```d2
direction: down

symptom: Identify Symptom {shape: diamond}
ssl_and_certificates: "SSL and Certificates" {shape: rectangle}
virtual_environments: "Virtual Environments" {shape: rectangle}
rest_api_integration: "REST API Integration" {shape: rectangle}
resolution: Resolve or Escalate {shape: oval}

symptom -> ssl_and_certificates: investigate
symptom -> virtual_environments: investigate
symptom -> rest_api_integration: investigate
ssl_and_certificates -> resolution
virtual_environments -> resolution
rest_api_integration -> resolution
```

## Before you begin

- Always use virtual environments (`venv`) for isolation — avoid system Python for scripts.
- `pip list --outdated` to identify stale dependencies causing compatibility issues.
- SSL verification errors are common in internal environments with self-signed certs.

## SSL and Certificates

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| `SSLCertVerificationError: certificate verify failed` | All | Target using self-signed or private CA cert not in system trust | Add CA cert to system bundle; or pass `verify=/path/to/ca.crt` in requests | N/A |
| `requests.exceptions.SSLError` on internal API call | All | Python `requests` using OS trust store; internal CA not trusted | Export CA cert; add to OS trust: `update-ca-trust` (RHEL) / `update-ca-certificates` (Ubuntu) | N/A |

## Virtual Environments

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| `ModuleNotFoundError` after package install | All | Package installed to system Python, not active venv | Activate venv: `source venv/bin/activate`; reinstall package | N/A |
| `pip: command not found` inside venv | All | venv created without pip (`--without-pip`) or pip removed | Recreate venv: `python -m venv --clear venv` | N/A |

## REST API Integration

| Error / Symptom | Affected Versions | Cause | Workaround / Fix | Fixed In |
|---|---|---|---|---|
| `ConnectionRefusedError: [Errno 111] Connection refused` | All | Target service not listening or port blocked | Verify service is running; check port with `nc -zv <host> <port>` | N/A |
| `requests.exceptions.Timeout` on large API responses | All | The `timeout=` value set on the call is shorter than the server needs (requests has no default timeout — without `timeout=` it waits indefinitely; see [requests timeouts](https://requests.readthedocs.io/en/latest/user/advanced/#timeouts)) | Raise the read timeout, e.g. `requests.get(url, timeout=(5, 120))` (connect, read) | N/A |
| `json.decoder.JSONDecodeError` parsing API response | All | API returning HTML error page instead of JSON (e.g., 503) | Check `response.status_code` before parsing; log `response.text` for debugging | N/A |

## See also

- [Python — Common Issues](../common-issues/)
- [Ansible — Known Issues](../../ansible/troubleshooting/known-issues.md)
- [Terraform — Known Issues](../../terraform/troubleshooting/known-issues.md)
