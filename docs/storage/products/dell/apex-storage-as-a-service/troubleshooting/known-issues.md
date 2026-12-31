---
tags:
  - troubleshooting
  - apex
  - dell
  - known-issues
description: "Connection and data problems with APEX storage, safe checks, and where to find official known issues."
---
# Dell APEX Storage as a Service — Known Issues and Error Codes

<div class="kb-summary">
Connection and data problems with APEX storage, safe checks, and where to find official known issues.

*Applies to: Dell APEX Block Storage / File Storage / Object Storage*
</div>
![Dell APEX Storage as a Service — Known Issues and Error Codes](../../../../../assets/storage-dell-apex-storage-as-a-service-troubleshooting-known.svg)

## Before you begin

- **Access:** use your own account, with only the access you need
- **Agreement:** check your Dell agreement for who does each task, and for response times
- **Changes:** get approval before you change firewalls, hosts or storage

---

This page lists common situations, not official Dell defects. For known issues, check
the release notes for your exact array, software and SCG versions, or ask Dell.

## Connections and data

| Situation | Possible cause | Safe check |
|---|---|---|
| SCG can't connect | One of its two main ports is blocked | Check outbound 443 **and** 8443 to every server in the [network rules](../../architecture/ports/) |
| SCG can't connect through a proxy | The proxy decrypts its traffic | Add the Dell servers to the proxy's exclusion list |
| A new API key doesn't work | It isn't ready yet | Wait 5 to 10 minutes, then check the key and its role |
| A system isn't in the API results | Not every system was returned, or your key may not be able to see it | Compare the results with the portal. The health check reports UNKNOWN if the total doesn't match |
| A host can't see its storage | Host access, zoning, network or path problem | Check who does each task, then follow [Diagnostics](../diagnostics/) |

---

## See also

- [Dell APEX — Common Issues](../common-issues/)
- [Dell PowerStore — Known Issues](../../powerstore/troubleshooting/known-issues.md)
- [Dell AIOps — Known Issues](../../dell-aiops/troubleshooting/known-issues.md)
