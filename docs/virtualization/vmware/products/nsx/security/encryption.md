---
tags:
  - nsx
  - nsx-4
  - security
  - vmware
---
# NSX — Encryption

*Applies to: VMware NSX 9.x (VCF 9); NSX 4.2.x is the VCF 5.x line*

```bash
# From a client machine — test TLS negotiation
openssl s_client -connect nsx-manager.example.local:443 -tls1   # Should fail (TLS 1.0 rejected)
openssl s_client -connect nsx-manager.example.local:443 -tls1_1 # Should fail (TLS 1.1 rejected)
openssl s_client -connect nsx-manager.example.local:443 -tls1_2 # Should succeed
openssl s_client -connect nsx-manager.example.local:443 -tls1_3 # Should succeed if TLS 1.3 enabled

# Check the presented certificate
openssl s_client -connect nsx-manager.example.local:443 -tls1_2 2>/dev/null | \
  openssl x509 -noout -dates -subject -issuer
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `connect:errno=111` | Verify NSX Manager is running and listening on port 443 with `curl --cacert "$CA" https://nsx-manager.example.local/api/v1/node`. |

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# List all imported certificates
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/trust-management/certificates?details=true" | \
  jq -r '.results[] | "\(.id)  \(.display_name)  ends \([.details[].not_after] | min / 1000 | todate)  in use: \((.used_by // []) | length > 0)"'

# Thumbprint of the API certificate (used for vCenter trust)
nsxcli
get certificate api thumbprint
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Step 1: make the request (CSR) on NSX. The private key stays inside NSX
curl -sS --fail --cacert "$CA" -u admin -H "Content-Type: application/json" -d '{
    "display_name": "nsx-api-cert",
    "subject": {"attributes": [
      {"key": "CN", "value": "nsx-manager.example.com"},
      {"key": "O",  "value": "Example Corp"},
      {"key": "OU", "value": "Infrastructure"},
      {"key": "C",  "value": "US"},
      {"key": "ST", "value": "CA"},
      {"key": "L",  "value": "Palo Alto"}
    ]},
    "key_size": "4096",
    "algorithm": "RSA",
    "is_ca": false,
    "extensions": {"subject_alt_names": {"dns_names": ["nsx-manager.example.com"]}}
  }' "https://<nsx-manager>/api/v1/trust-management/csrs" > csr.json

jq -r .id csr.json                       # the CSR ID, needed in step 3
jq -r .pem_encoded csr.json > nsx.csr    # send this file to your CA
```

**Step 2:** your CA signs `nsx.csr`. Ask for the full chain in PEM format, with the server certificate first.

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# Step 3: import the signed chain for that CSR. You need no private key here
jq -n --rawfile pem signed-chain.pem '{pem_encoded: $pem}' |
  curl -sS --fail --cacert "$CA" -u admin -H "Content-Type: application/json" -d @- \
  "https://<nsx-manager>/api/v1/trust-management/csrs/<csr-id>?action=import" |
  jq -r '.results[] | "\(.id)  \(.display_name)"'    # the certificate ID, needed in step 4

# Step 4: check the certificate first
curl -sS --fail --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/trust-management/certificates/<cert-id>?action=validate"

# Step 5: use it for the API and web page of ONE manager node. Repeat for each node
curl -sS --fail --cacert "$CA" -u admin -X POST \
  "https://<nsx-manager>/api/v1/trust-management/certificates/<cert-id>?action=apply_certificate&service_type=API&node_id=<node-id>"
```

- **Names:** the certificate must contain the name or address of the node. A certificate for one node doesn't fit another one.
- **Virtual IP:** its certificate has `service_type=MGMT_CLUSTER` and no `node_id`. Set the virtual IP first.
- **Afterwards:** other systems that saved the old certificate, such as vCenter plug-ins and backup tools, can need the new one.

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
# Check expiry of all NSX-managed certificates
curl -s --cacert "$CA" -u admin \
  "https://<nsx-manager>/api/v1/trust-management/certificates?details=true" | \
  jq -r '.results[] | "\(.id)  \(.display_name)  ends \([.details[].not_after] | min / 1000 | todate)  in use: \((.used_by // []) | length > 0)"'
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |

```bash
# On NSX Manager node
nsxcli
set logging-server 10.0.0.100:6514 proto tls level info serverca <siem-ca-file>

# Verify
get logging-servers
```

```text title="Expected output"
Output varies by environment; see the NSX 9.1 CLI Guide: https://developer.broadcom.com/xapis/nsx-cli-guide/9.1.0/all_all_commands.html
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | Duplicate logging server entry | Check existing entries with `get logging-servers` and remove the old entry (same host, port, proto and level) before re-adding. |
    | `Error: TLS certificate validation failed for server 10.0.0.100` | Copy the SIEM server's CA certificate to the node and pass it with the `serverca <filename>` option of `set logging-server`. |

```bash
CA=/path/to/nsx-ca.pem  # the CA certificate that signed the appliance certificate. Never skip the check with -k
# curl asks for the password (-u with a user name only), so it stays out of the command and history
curl -s --cacert "$CA" -u admin \
  -X POST \
  -H "Content-Type: application/json" \
  -d "{\"pem_encoded\": \"$(cat siem-ca.crt | awk '{printf "%s\\n", $0}')\"}" \
  "https://<nsx-manager>/api/v1/trust-management/certificates?action=import"
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `curl: (60) SSL certificate problem: self signed certificate` | **Stop. Don't skip the certificate check.** Check the address uses `https://`. Then check the address, DNS and certificate with the server's owner and the security team. If it's the right server, get its CA certificate from a trusted source and use curl's `--cacert` option. If the name or certificate is wrong, have its owner fix it. |
    | `curl: (7) Failed to connect to <nsx-manager> port 443: Connection refused` | Verify the NSX Manager hostname/IP is correct and the API service is running with `curl -s --cacert "$CA" https://<nsx-manager>/api/v1/cluster/status`. |

## Before you begin

- **Access:** *Enterprise Admin*, or *Security Admin* for firewall rules
- **Way back:** save the current settings first, and keep a second way to sign in. Security settings can lock you out
- **Test:** try it on one test system first, and get approval for the real one

---

## See also

- [NSX — Hardening](../hardening/)
- [NSX — Health Checks](../../operations/health-checks/)
