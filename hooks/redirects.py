"""Keep old page addresses working after pages move.

GitHub Pages can't send real redirects, so this writes a small HTML page at each old address.
It sends the reader to the new page. The build stops if a new page or heading doesn't exist.
"""
import html
import os
import re

from mkdocs.exceptions import PluginError

OLD = "storage/products/dell/cloudiq/"
NEW = "storage/products/dell/dell-aiops/"

# CloudIQ was merged into Dell AIOps. Old address -> new address, both below the folders above.
CLOUDIQ = {
    "": "",
    "architecture/": "architecture/",
    "architecture/design-standards/": "architecture/design-standards/",
    "architecture/how-it-works/": "architecture/how-it-works/",
    "architecture/integrations/": "architecture/integrations/",
    "architecture/ports/": "architecture/ports/",
    "deploy/": "deploy/",
    "learning-path/": "learning-path/",
    "operations/": "operations/",
    "operations/alerts/": "alerts/",
    "operations/backup-restore/": "lifecycle/#back-up-what-is-yours",
    "operations/capacity/": "insights/#capacity",
    "operations/cli-reference/": "cli-reference/",
    "operations/faq/": "operations/faq/",
    "operations/health-checks/": "operations/health-checks/",
    "operations/install-upgrade/": "lifecycle/",
    "operations/procedures/": "operations/procedures/",
    "operations/recommendations/": "recommendations/",
    "operations/reports/": "reporting/",
    "operations/scripts/": "scripts/",
    "release-notes/": "release-notes/",
    "security/": "security/",
    "security/access-control/": "security/#roles",
    "security/authentication/": "security/#single-sign-on",
    "security/encryption/": "security/#data-and-hosting",
    "security/hardening/": "security/#security-checklist",
    "troubleshooting/": "troubleshooting/",
    "troubleshooting/common-issues/": "troubleshooting/",
    "troubleshooting/diagnostics/": "troubleshooting/diagnostics/",
    "troubleshooting/escalation/": "vendor-support/",
    "troubleshooting/known-issues/": "troubleshooting/known-issues/",
}
# Pages that existed twice, and were merged into one.
MERGED = {
    "storage/products/dell/dell-aiops/design-standards/": "storage/products/dell/dell-aiops/architecture/design-standards/",
    "storage/products/pure/pure1/design-standards/": "storage/products/pure/pure1/architecture/design-standards/",
    "storage/products/netapp/insightiq/design-standards/": "storage/products/netapp/insightiq/architecture/design-standards/",
    "storage/products/dell/dell-aiops/integration/": "storage/products/dell/dell-aiops/architecture/integrations/",
    "storage/products/pure/pure1/integration/": "storage/products/pure/pure1/architecture/integrations/",
    "storage/products/netapp/insightiq/integration/": "storage/products/netapp/insightiq/architecture/integrations/",
    "storage/products/pure/evergreen/integration/": "storage/products/pure/evergreen/architecture/integrations/",
    "storage/products/pure/evergreen-one/integration/": "storage/products/pure/evergreen-one/architecture/integrations/",
    "storage/products/pure/evergreen/evergreen-one/": "storage/products/pure/evergreen-one/",
    "virtualization/vmware/products/vxrail/design-standards/": "virtualization/vmware/products/vxrail/architecture/design-standards/",
    "virtualization/vmware/products/vxrail/integration/": "virtualization/vmware/products/vxrail/architecture/integrations/",
    "storage/products/netapp/keystone/design-standards/": "storage/products/netapp/keystone/architecture/design-standards/",
    "storage/products/netapp/keystone/integration/": "storage/products/netapp/keystone/architecture/integrations/",
    "virtualization/vmware/products/vxrail/cli-reference/": "virtualization/vmware/products/vxrail/operations/cli-reference/",
    "virtualization/vmware/products/vxrail/scripts/": "virtualization/vmware/products/vxrail/operations/scripts/",
    "storage/products/netapp/keystone/cli-reference/": "storage/products/netapp/keystone/operations/cli-reference/",
    "storage/products/netapp/keystone/scripts/": "storage/products/netapp/keystone/operations/scripts/",
    "storage/products/pure/evergreen/cli-reference/": "storage/products/pure/evergreen/operations/cli-reference/",
    "storage/products/pure/evergreen/scripts/": "storage/products/pure/evergreen/operations/scripts/",
    "virtualization/vmware/products/vxrail/health-checks/": "virtualization/vmware/products/vxrail/operations/health-checks/",
}
REDIRECTS = {OLD + old: NEW + new for old, new in CLOUDIQ.items()}
REDIRECTS.update(MERGED)

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>This page has moved</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{canonical}">
<script>location.replace({js} + (location.hash || "{anchor}"))</script>
<meta http-equiv="refresh" content="1; url={target}">
</head>
<body><p>This page has moved. <a href="{target}">Go to the new page</a>.</p></body>
</html>
"""


def on_post_build(config, **kwargs):
    site = config["site_dir"]
    base = (config["site_url"] or "").rstrip("/") + "/"
    problems = []
    for old, new in REDIRECTS.items():
        path, _, anchor = new.partition("#")
        target_file = os.path.join(site, path, "index.html")
        old_file = os.path.join(site, old, "index.html")
        if not os.path.exists(target_file):
            problems.append(f"{old} -> {new}: the new page doesn't exist")
            continue
        if anchor:
            with open(target_file, encoding="utf-8") as f:
                if not re.search(rf'id="?{re.escape(anchor)}["\s>]', f.read()):
                    problems.append(f"{old} -> {new}: the new page has no such heading")
                    continue
        if os.path.exists(old_file) and "This page has moved" not in open(old_file, encoding="utf-8").read():
            problems.append(f"{old}: a real page still exists at the old address")
            continue
        os.makedirs(os.path.dirname(old_file), exist_ok=True)
        link = "../" * old.count("/") + path
        with open(old_file, "w", encoding="utf-8") as f:
            f.write(PAGE.format(
                canonical=html.escape(base + path),
                js='"' + link + '"',
                anchor="#" + anchor if anchor else "",
                target=html.escape(link + ("#" + anchor if anchor else "")),
            ))
    if problems:
        raise PluginError("Redirects that don't work:\n  " + "\n  ".join(problems))
