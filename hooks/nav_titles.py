"""
MkDocs hook: fix nav titles and restructure top-level tabs.

Top-level nav becomes: Home | Platforms | Site Map | About
All other sections are nested under Platforms.

Title fixes are applied word-by-word so product names and acronyms
render correctly regardless of how MkDocs derives them from folder names.
"""

from mkdocs.structure.nav import Link, Section

# Word-level substitutions — matched case-insensitively against each individual word.
# MkDocs derives section titles from folder names via:
#   folder_name.replace('-', ' ').replace('_', ' ').capitalize()
# That produces e.g. "Vmware cloud foundation", "Dhcp", "Smb".
# This map fixes every word that needs special casing.
WORD_FIXES = {
    # ── Infrastructure acronyms ──────────────────────────────────────────────
    "acl":          "ACL",
    "acls":         "ACLs",
    "ai":           "AI",
    "aiops":        "AIOps",
    "ami":          "AMI",
    "amis":         "AMIs",
    "api":          "API",
    "bgp":          "BGP",
    "bios":         "BIOS",
    "cli":          "CLI",
    "cmdb":         "CMDB",
    "cod":          "COD",
    "cpu":          "CPU",
    "csv":          "CSV",
    "dcnm":         "DCNM",
    "dhcp":         "DHCP",
    "dns":          "DNS",
    "dr":           "DR",
    "drs":          "DRS",
    "ebs":          "EBS",
    "ec2":          "EC2",
    "ecs":          "ECS",
    "efs":          "EFS",
    "eks":          "EKS",
    "fod":          "FOD",
    "fsx":          "FSx",
    "gpu":          "GPU",
    "gui":          "GUI",
    "ha":           "HA",
    "hci":          "HCI",
    "http":         "HTTP",
    "https":        "HTTPS",
    "iam":          "IAM",
    "id":           "ID",
    "idrac":        "iDRAC",
    "ip":           "IP",
    "ire":          "IRE",
    "iscsi":        "iSCSI",
    "json":         "JSON",
    "kms":          "KMS",
    "lcm":          "LCM",
    "ldap":         "LDAP",
    "mds":          "MDS",
    "mfa":          "MFA",
    "nat":          "NAT",
    "nfs":          "NFS",
    "nic":          "NIC",
    "nsx":          "NSX",
    "ntfs":         "NTFS",
    "ntp":          "NTP",
    "os":           "OS",
    "pki":          "PKI",
    "rbac":         "RBAC",
    "rca":          "RCA",
    "rds":          "RDS",
    "rpo":          "RPO",
    "rto":          "RTO",
    "s3":           "S3",
    "saml":         "SAML",
    "san":          "SAN",
    "sdk":          "SDK",
    "smb":          "SMB",
    "smtp":         "SMTP",
    "snmp":         "SNMP",
    "snmpv3":       "SNMPv3",
    "sql":          "SQL",
    "srdf":         "SRDF",
    "srm":          "SRM",
    "ssh":          "SSH",
    "ssl":          "SSL",
    "ssm":          "SSM",
    "sso":          "SSO",
    "tls":          "TLS",
    "ui":           "UI",
    "url":          "URL",
    "vcf":          "VCF",
    "vdi":          "VDI",
    "vlan":         "VLAN",
    "vm":           "VM",
    "vpc":          "VPC",
    "vpn":          "VPN",
    "waf":          "WAF",
    "wwn":          "WWN",
    "wwns":         "WWNs",
    "yaml":         "YAML",
    # ── AWS services ─────────────────────────────────────────────────────────
    "aws":          "AWS",
    "cloudformation": "CloudFormation",
    "cloudtrail":   "CloudTrail",
    "cloudwatch":   "CloudWatch",
    "guardduty":    "GuardDuty",
    "rasr":         "RASR",
    "postgresql":   "PostgreSQL",
    "mysql":        "MySQL",
    "srdf":         "SRDF",
    "cyber":        "Cyber",
    # ── Azure services ───────────────────────────────────────────────────────
    "azure":        "Azure",
    "aks":          "AKS",
    "entra":        "Entra",
    "expressroute": "ExpressRoute",
    # ── VMware products ──────────────────────────────────────────────────────
    "esxi":         "ESXi",
    "vcenter":      "vCenter",
    "vmware":       "VMware",
    "vsan":         "vSAN",
    "vsphere":      "vSphere",
    "vxrail":       "VxRail",
    # ── Dell / EMC products ──────────────────────────────────────────────────
    "dell":         "Dell",
    "idrac":        "iDRAC",
    "powermax":     "PowerMax",
    "powerpath":    "PowerPath",
    "powerscale":   "PowerScale",
    "powerstore":   "PowerStore",
    "recoverpoint": "RecoverPoint",
    "vplex":        "VPlex",
    # ── NetApp products ──────────────────────────────────────────────────────
    "netapp":       "NetApp",
    "netbackup":    "NetBackup",
    "ontap":        "ONTAP",
    "snapcenter":   "SnapCenter",
    "snapmirror":   "SnapMirror",
    # ── Pure Storage products ────────────────────────────────────────────────
    "cloudiq":      "CloudIQ",
    "flasharray":   "FlashArray",
    "flashblade":   "FlashBlade",
    "insightiq":    "InsightIQ",
    "pure":         "Pure",
    "pure1":        "Pure1",
    # ── Cisco / Brocade ──────────────────────────────────────────────────────
    "brocade":      "Brocade",
    "cisco":        "Cisco",
    "sannav":       "SANnav",
    # ── Other vendors & tools ────────────────────────────────────────────────
    "ansible":      "Ansible",
    "aria":         "Aria",
    "commvault":    "Commvault",
    "confluence":   "Confluence",
    "cyberark":     "CyberArk",
    "git":          "Git",
    "github":       "GitHub",
    "horizon":      "Horizon",
    "jira":         "Jira",
    "keystone":     "Keystone",
    "linux":        "Linux",
    "nexus":        "Nexus",
    "ollama":       "Ollama",
    "openai":       "OpenAI",
    "powershell":   "PowerShell",
    "python":       "Python",
    "servicenow":   "ServiceNow",
    "superna":      "Superna",
    "tanzu":        "Tanzu",
    "terraform":    "Terraform",
    "veeam":        "Veeam",
    "venafi":       "Venafi",
    "windows":      "Windows",
}

# Prepositions / conjunctions that stay lowercase unless they open the title.
# Based on Chicago Manual of Style title-case rules.
_LOWERCASE_WORDS = {
    "a", "an", "and", "as", "at", "but", "by", "for", "if",
    "in", "nor", "of", "off", "on", "or", "so", "the", "to",
    "up", "via", "vs", "with", "yet",
}


def _fix_title(title: str) -> str:
    if not title:
        return title
    words = title.split()
    out = []
    for i, word in enumerate(words):
        lower = word.lower()
        if lower in WORD_FIXES:
            out.append(WORD_FIXES[lower])
        elif i > 0 and lower in _LOWERCASE_WORDS:
            # Prepositions stay lowercase unless they open the title
            out.append(lower)
        else:
            # If the word came from a folder name it will be all-lowercase
            # (after MkDocs capitalize()). Force first letter up.
            # If it already has mixed case (came from a page H1), leave it.
            if word == word.lower():
                out.append(word.capitalize())
            else:
                out.append(word)
    return " ".join(out)


def _fix(item) -> None:
    if hasattr(item, "title") and item.title:
        item.title = _fix_title(item.title)
    for child in getattr(item, "children", None) or []:
        _fix(child)


# ── Shorter product menus ────────────────────────────────────────────────────
# Some products had up to 17 entries in the menu. The pages and their addresses stay where
# they are. Only the menu shows them below a main entry. Add a product here when its
# double pages are merged, or two entries with the same name end up next to each other.
GROUPED_PRODUCTS = [
    "storage/products/dell/dell-aiops",
    "storage/products/netapp/insightiq",
    "storage/products/netapp/keystone",
    "storage/products/pure/evergreen",
    "storage/products/pure/evergreen-one",
    "storage/products/pure/pure1",
    "virtualization/vmware/products/vxrail",
]
MENU_GROUPS = {
    "Alerts and Reports": {"alerts", "capacity", "health", "insights", "performance", "recommendations",
                           "reporting", "reports", "usage-reporting", "workloads"},
    "architecture": {"design-standards", "field-reference", "hardware", "service-levels", "standards",
                     "technical-deep-dive"},
    "operations": {"cli-reference", "controller-upgrades", "lifecycle", "rasr", "scripts", "vxrail-manager"},
    "troubleshooting": {"support", "support-notes", "vendor-support"},
}


def _folder(item):
    """Folder of a menu section, taken from its index page."""
    for child in getattr(item, "children", None) or []:
        f = getattr(child, "file", None)
        if f and f.src_uri.endswith("index.md"):
            return f.src_uri[: -len("/index.md")]
    return ""


def group_products(items) -> None:
    for item in items:
        children = getattr(item, "children", None)
        if not children:
            continue
        if _folder(item) in GROUPED_PRODUCTS:
            by_name = {_folder(c).rsplit("/", 1)[-1]: c for c in children if _folder(c)}
            for group, names in MENU_GROUPS.items():
                moving = [by_name[n] for n in sorted(names) if n in by_name]
                if not moving or (group[0].isupper() and len(moving) < 2):
                    continue
                target = by_name.get(group)
                if target is None and group[0].isupper():
                    target = Section(title=group, children=[])
                    target.parent = item
                    first = next(i for i, c in enumerate(children) if getattr(c, "children", None))
                    children.insert(first, target)  # after the single pages, before the sections
                if target is None:
                    continue
                for m in moving:
                    children.remove(m)
                    target.children.append(m)
                    m.parent = target
        else:
            group_products(children)


def on_nav(nav, **kwargs):
    # ── Step 1: fix titles everywhere ────────────────────────────────────────
    for item in nav.items:
        _fix(item)
    group_products(nav.items)

    # ── Step 2: explicit labels for Home and Site Map ────────────────────────
    for item in nav.items:
        if hasattr(item, "file") and item.file:
            src = item.file.src_path
            if src == "index.md":
                item.title = "Home"
            elif src == "site-map.md":
                item.title = "Site Map"

    # ── Step 3: restructure → Home | Platforms | Site Map ───────────────────
    home = next(
        (i for i in nav.items
         if hasattr(i, "file") and i.file and i.file.src_path == "index.md"),
        None,
    )
    sitemap = next(
        (i for i in nav.items
         if hasattr(i, "file") and i.file and i.file.src_path == "site-map.md"),
        None,
    )

    broken = next(
        (i for i in nav.items
         if hasattr(i, "file") and i.file and i.file.src_path == "broken.md"),
        None,
    )
    if broken:
        broken.title = "Broken?"

    middle = [i for i in nav.items if i is not home and i is not sitemap and i is not broken]

    if middle:
        # Order sections logically — core platforms first, then supporting areas.
        # Derived from the folder names MkDocs uses as section keys.
        SECTION_ORDER = [
            # ── Core infrastructure platforms ──────────────────────────────
            "virtualization",
            "cloud",
            "storage",
            "san",
            "compute",
            "networking",
            # ── Data protection & recovery ─────────────────────────────────
            "backup",
            # ── Security & observability ───────────────────────────────────
            "security",
            "monitoring",          # lean standards section post-Track-2
            # ── Tooling & automation ───────────────────────────────────────
            "tools",
            "automation",
            # ── Reference ─────────────────────────────────────────────────
            "protocols",
            "certifications",
            "ai",
            "start-here",
            # ── Dissolving sections (kept here so they sort correctly
            #    during the transition period; removed once empty) ──────────
            "data-protection",
            "troubleshooting",
            "runbooks",
            "change-management",
            "architecture",
            "performance",
            "project-management",
            "database",
            "integration",
            "inventory",
            "lifecycle",
        ]

        def _section_key(item):
            # Use the item's url path or title to determine sort key.
            # Sections have a url derived from their folder; pages have file.src_path.
            url = getattr(item, "url", None) or ""
            # Strip leading slash and trailing slash, take first segment
            slug = url.strip("/").split("/")[0] if url else ""
            if not slug:
                # Fallback: derive from title
                slug = item.title.lower().replace(" ", "-") if item.title else ""
            try:
                return SECTION_ORDER.index(slug)
            except ValueError:
                return len(SECTION_ORDER)  # unknown sections go last

        middle_sorted = sorted(middle, key=_section_key)

        platforms = Section(title="Platforms", children=middle_sorted)
        for child in middle_sorted:
            child.parent = platforms

        new_items = []
        if home:
            new_items.append(home)
        if broken:
            new_items.append(broken)
        new_items.append(platforms)
        if sitemap:
            new_items.append(sitemap)
        # About is a standalone HTML page (docs/about.html), so add it as a link.
        new_items.append(Link(title="About", url="/about.html"))
        nav.items = new_items

    return nav
