---
tags:
  - python
  - automation
  - networking
  - firewall
  - ports
description: "Firewall port reference for Python automation scripts and services."
---
# Python — Ports and Network Requirements

<div class="kb-summary">
Firewall port reference for Python automation scripts and services. Python scripts have no fixed listening ports — this page covers the outbound API ports used by common Python automation libraries and the inbound ports for Python-based web services (Flask, FastAPI, Gunicorn).

*Applies to: supported Python releases (3.11+ as of 2026-11-26) with common automation libraries*
</div>

## Python Script Outbound — Common Target Ports

Python automation scripts connect to APIs and infrastructure. Open from the host running the script to each target:

| Port | Protocol | Destination | Purpose |
|---|---|---|---|
| 443 | TCP | REST API endpoints | `requests`, `httpx`, `aiohttp` — all HTTPS API calls (vCenter, AWS boto3, Azure SDK, GCP) |
| 22 | TCP | Linux managed hosts | `paramiko`, `fabric` — SSH-based automation |
| 5985/5986 | TCP | Windows managed hosts | `pywinrm` — WinRM for Windows automation |
| 5432 | TCP | PostgreSQL | `psycopg2`, `asyncpg` |
| 3306 | TCP | MySQL | `mysql-connector-python`, `PyMySQL` |
| 1433 | TCP | SQL Server | `pyodbc`, `pymssql` |
| 6379 | TCP | Redis | `redis-py` — caching and queues |
| 5671/5672 | TCP | RabbitMQ | `pika` — message bus |
| 9092 | TCP | Kafka | `confluent-kafka`, `kafka-python` |

## Python Web Services (Inbound)

| Port | Protocol | Source | Purpose |
|---|---|---|---|
| 5000 | TCP | Developer workstation | Flask development server default (`flask run` binds `127.0.0.1:5000`) |
| 8000 | TCP | Clients / reverse proxy | Gunicorn default bind (`127.0.0.1:8000`) / uvicorn default port |
| 443 | TCP | Clients (via reverse proxy — nginx/caddy/traefik) | Production HTTPS — Python app sits behind a reverse proxy |

## Python Package and Library Access

| Port | Protocol | Destination | Purpose |
|---|---|---|---|
| 443 | TCP | pypi.org, files.pythonhosted.org | pip install — package downloads |
| 443 | TCP | Private Nexus/Artifactory repo | pip from internal package repository |

## Firewall Zone Summary

| From | To | Ports | Notes |
|---|---|---|---|
| Python script host | REST APIs (vCenter, cloud) | 443 | All SDK-based automation |
| Python script host | Linux hosts | 22 | SSH via paramiko/fabric |
| Python script host | Windows hosts | 5986 | WinRM via pywinrm |
| Reverse proxy | Python web service | 8000 (or the port the app server binds) | Internal proxy → app |
| Users | Reverse proxy | 443 | Production web services |

## Verify

```python
# Is the port open? This sends no password and needs no login
import socket
for host, port in (("api.example.com", 443), ("linux01.example.com", 22)):
    try:
        with socket.create_connection((host, port), timeout=5):
            print(host, port, "open")
    except OSError as error:
        print(host, port, "not reachable:", error)

# Does HTTPS work, with the certificate check on?
import requests
r = requests.get("https://api.example.com/", timeout=5, verify="/path/to/corp-ca.pem")
print(r.status_code)   # any number means that the connection works
```

## See also

- [Python — Architecture](../how-it-works/)
- [Ansible — Ports](../../ansible/architecture/ports.md)
- [Terraform — Ports](../../terraform/architecture/ports.md)
