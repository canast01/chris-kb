---
tags:
  - architecture
  - san
---
# Brocade SANnav — Design Standards

*Applies to: Brocade FOS 9.x*
![Brocade SANnav — Design Standards](../../../../assets/san-brocade-sannav-architecture-design-standards.svg)

```bash
# Set the SNMPv3 user and receiver. It asks for each value, so no password is typed here.
# Use SHA512 and AES256 if your SANnav version supports them, not MD5
snmpconfig --set snmpv3

# Verify: the user, and SANnav's address as a receiver
snmpconfig --show snmpv3
```

!!! warning "Common errors"
    | Error | Fix |
    |---|---|
    | `Error: Trap destination already exists at index 1` | **Don't delete, remove or force anything to clear this error.** It may be in use. Find out what it is, who owns it and what uses it. Keep it if it's the right one, or use a different name or setting if that's safe. Before you change or remove it, get the owner's approval and make sure you can undo the change. |

---

## See also

- [Sannav — How It Works](how-it-works.md)
- [Sannav — Integrations](integrations.md)
- [Sannav — Deploy](../deploy/index.md)
