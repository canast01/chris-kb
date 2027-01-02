#!/usr/bin/env python3
"""
KB site audit — 88 checks.

Usage:
    python3 scripts/site_audit.py               # run all checks, print summary
    python3 scripts/site_audit.py --full        # include full issue lists (no truncation)
    python3 scripts/site_audit.py --check-links # also validate external URLs (slow)
"""

import hashlib
import os, re, sys
import defusedxml.ElementTree as ET
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(REPO, 'docs')
ASSETS = os.path.join(DOCS, 'assets')
FULL = '--full' in sys.argv
CHECK_LINKS = '--check-links' in sys.argv

results = {}


def check(n, name):
    results[n] = {'name': name, 'issues': []}
    return results[n]['issues']


def warn(issues, msg):
    issues.append(msg)


def all_md():
    for root, dirs, files in os.walk(DOCS):
        dirs[:] = sorted([d for d in dirs if not d.startswith('.') and d != 'includes'])
        for f in sorted(files):
            if f.endswith('.md'):
                yield os.path.join(root, f)


# ── Check 1: Cards vs filesystem ─────────────────────────────────────────────
# Directories that are intentionally card-free (asset, PWA, navigation-only)
CARDLESS_DIRS = {
    'learning-path',        # navigation page — appears via auto-nav, no card needed
    'products',             # organizational wrapper — children get individual cards
    'offline',              # MkDocs offline plugin output dir
    'stats',                # MkDocs stats plugin output dir
    'images',               # personal/blog images — not KB content
    'icons',                # PWA icons (apple-touch-icon, icon-192, etc.)
    'overrides', 'stylesheets', 'assets', 'javascripts',
}

issues = check(1, 'Cards vs filesystem (orphans)')
for root, dirs, files in os.walk(DOCS):
    if 'index.md' not in files:
        continue
    parent_content = open(os.path.join(root, 'index.md')).read()
    for d in sorted(dirs):
        if d.startswith('.') or d in CARDLESS_DIRS:
            continue
        if not os.path.exists(os.path.join(root, d, 'index.md')):
            continue
        if f'href="{d}/"' not in parent_content:
            rel = os.path.relpath(root, DOCS)
            warn(issues, f'{rel}/index.md: no card for subdir "{d}/"')

# ── Check 2: Site-map links ───────────────────────────────────────────────────
issues = check(2, 'Site-map links')
smap = os.path.join(DOCS, 'site-map.md')
if os.path.exists(smap):
    smap_dir = os.path.dirname(smap)
    for i, line in enumerate(open(smap).readlines(), 1):
        m = re.search(r'\]\(([^)]+)\)', line)
        if not m:
            continue
        href = m.group(1)
        if href.startswith('http') or href.startswith('#'):
            continue
        target = os.path.normpath(os.path.join(smap_dir, href.rstrip('/')))
        if not os.path.exists(target) and not os.path.exists(target + '/index.md') and not os.path.exists(target + '.md'):
            warn(issues, f'site-map.md:{i}: broken link "{href}"')

# ── Check 3: Stale kb-summaries ───────────────────────────────────────────────
issues = check(3, 'Stale kb-summaries')
STALE_PATTERNS = [
    r'^[A-Z][A-Za-z\s]+ — [A-Z][a-z]+ (reference|overview|guide)\.$',
    r'^This section covers',
    r'^Coming soon',
]
for path in all_md():
    text = open(path).read()
    m = re.search(r'<div class="kb-summary">\s*([^\n<]{0,80})\s*</div>', text, re.DOTALL)
    if m:
        body = m.group(1).strip()
        for pat in STALE_PATTERNS:
            if re.match(pat, body, re.IGNORECASE):
                rel = os.path.relpath(path, REPO)
                warn(issues, f'{rel}: stale summary: "{body[:60]}"')

# ── Check 4: Home page descriptions ───────────────────────────────────────────
issues = check(4, 'Home page descriptions')
home = os.path.join(DOCS, 'index.md')
if os.path.exists(home):
    for s in re.findall(r'<span>([^<]{0,200})</span>', open(home).read()):
        if len(s.strip()) < 10:
            warn(issues, f'index.md: short/empty span: "{s.strip()}"')

# ── Check 5: Broken SVG references ────────────────────────────────────────────
issues = check(5, 'Broken SVG references')
for path in all_md():
    text = open(path).read()
    for m in re.finditer(r'(?:!\[.*?\]\(|<img[^>]+src=")([^)"]+\.svg)', text):
        svg_ref = m.group(1)
        if svg_ref.startswith('http'):
            continue
        svg_path = os.path.normpath(os.path.join(os.path.dirname(path), svg_ref))
        if not os.path.exists(svg_path):
            rel = os.path.relpath(path, REPO)
            warn(issues, f'{rel}: broken SVG ref "{svg_ref}"')

# ── Check 6: Orphaned directories (no index.md) ───────────────────────────────
# Asset/tooling dirs that legitimately have no index.md
NO_INDEX_OK = {'assets', 'javascripts', 'stylesheets', 'overrides', 'images', 'icons', 'offline', 'stats', 'includes'}
issues = check(6, 'Orphaned directories')
for root, dirs, files in os.walk(DOCS):
    rel = os.path.relpath(root, DOCS)
    if rel == '.':
        continue
    top = rel.split(os.sep)[0]
    if top in NO_INDEX_OK:
        continue
    if 'index.md' in files or 'index.html' in files:
        continue  # index.html = deliberate standalone static page (goals/, p/<id>/)
    # A pure path segment (no files) leading only to static pages, e.g. p/
    if not files and dirs and all(
            os.path.exists(os.path.join(root, d, 'index.html')) for d in dirs):
        continue
    warn(issues, f'{rel}: directory has no index.md')

# ── Check 7: Broken diagrams (box-drawing outside fences) ────────────────────
issues = check(7, 'Broken diagrams')
for path in all_md():
    lines = open(path).readlines()
    in_fence = False
    for i, line in enumerate(lines, 1):
        if line.strip().startswith('```'):
            in_fence = not in_fence
        if not in_fence and ('┌' in line or '│' in line or '└' in line):
            rel = os.path.relpath(path, REPO)
            warn(issues, f'{rel}:{i}: box-drawing char outside fence')

# ── Check 8: Dead card hrefs ──────────────────────────────────────────────────
issues = check(8, 'Dead card hrefs')
for path in all_md():
    content = open(path).read()
    page_dir = os.path.dirname(path)
    for m in re.finditer(r'href="([^"]+/)"', content):
        href = m.group(1)
        if href.startswith('http') or href.startswith('mailto'):
            continue
        target = os.path.join(page_dir, href)
        # Accept both dir/index.md and flat dir.md (flattened tree)
        flat_md = os.path.join(page_dir, href.rstrip('/') + '.md')
        if not os.path.isdir(target) and not os.path.isfile(flat_md):
            rel = os.path.relpath(path, REPO)
            warn(issues, f'{rel}: dead href="{href}"')

# ── Check 9: Diagram after kb-grid ───────────────────────────────────────────
issues = check(9, 'Diagram after kb-grid')
for path in all_md():
    content = open(path).read()
    grid_pos = content.find('<div class="kb-grid')
    if grid_pos == -1:
        continue
    after = content[grid_pos:]
    fence_m = re.search(r'^```text\n(?:[^\n]*\n)*?.*?[┌│└]', after, re.MULTILINE)
    if fence_m:
        rel = os.path.relpath(path, REPO)
        warn(issues, f'{rel}: ASCII diagram fence after kb-grid')

# ── Check 10: Missing kb-summary ─────────────────────────────────────────────
KNOWN_NO_SUMMARY = {'docs/index.md', 'docs/tags.md'}
issues = check(10, 'Missing kb-summary')
for path in all_md():
    if os.path.relpath(path, REPO) in KNOWN_NO_SUMMARY:
        continue
    content = open(path).read()
    if '<div class="kb-grid' in content and 'kb-summary' not in content:
        rel = os.path.relpath(path, REPO)
        warn(issues, f'{rel}: has kb-grid but no kb-summary')

# ── Check 11: Nav entries to missing files ────────────────────────────────────
issues = check(11, 'Nav entries to missing files')
mkdocs_yml = os.path.join(REPO, 'mkdocs.yml')
if os.path.exists(mkdocs_yml):
    for i, line in enumerate(open(mkdocs_yml).readlines(), 1):
        m = re.search(r':\s+(.+\.md)\s*$', line)
        if m:
            nav_path = os.path.join(REPO, 'docs', m.group(1).strip())
            if not os.path.exists(nav_path):
                warn(issues, f'mkdocs.yml:{i}: nav points to missing file "{m.group(1).strip()}"')

# ── Check 12: Missing H1 ─────────────────────────────────────────────────────
issues = check(12, 'Missing H1')
for path in all_md():
    if os.path.relpath(path, REPO) in KNOWN_NO_SUMMARY:
        continue
    content = open(path).read()
    if not re.search(r'^# .+', content, re.MULTILINE):
        rel = os.path.relpath(path, REPO)
        warn(issues, f'{rel}: no H1 heading')

# ── Check 13: Stub/empty pages ────────────────────────────────────────────────
KNOWN_STUB_OK = {'docs/tags.md'}
# Directories whose pages are intentional stubs (new sections under construction)
KNOWN_STUB_DIRS = {
    'docs/virtualization/nutanix',
    'docs/offline',   # PWA offline page — intentionally minimal
    'docs/stats',     # Stats page — intentionally minimal
    'docs/virtualization/vmware/reference/certification',  # placeholder cert notes
    'docs/itsm/servicenow/change-management',  # skeleton sections
    'docs/itsm/servicenow/templates',          # skeleton sections
    'docs/virtualization/vmware/reference/inventory',  # version/tool inventory stubs
}
issues = check(13, 'Stub/empty pages')
for path in all_md():
    if os.path.relpath(path, REPO) in KNOWN_STUB_OK:
        continue
    if any(os.path.relpath(path, REPO).startswith(d) for d in KNOWN_STUB_DIRS):
        continue
    lines = open(path).readlines()
    if len(lines) < 15:
        content = ''.join(lines)
        # architecture/index.md pages with SVG overviews are intentionally ~13L
        if path.endswith('architecture/index.md') and '![' in content:
            continue
        rel = os.path.relpath(path, REPO)
        warn(issues, f'{rel}: only {len(lines)} lines')

# ── Check 14: Diagram alignment ───────────────────────────────────────────────
issues = check(14, 'Diagram alignment')
for path in all_md():
    lines = open(path).readlines()
    in_fence = False
    fence_lines = []
    for i, line in enumerate(lines, 1):
        s = line.strip()
        if s.startswith('```text'):
            in_fence = True; fence_lines = []; continue
        if in_fence and s.startswith('```'):
            in_fence = False
            top = next(
                (l for l in fence_lines if not l[0].startswith(' ') and l[0].strip().startswith('┌')),
                None
            )
            if top and len(top[0].rstrip('\n')) != 105:
                rel = os.path.relpath(path, REPO)
                warn(issues, f'{rel}:{top[1]}: outer box width={len(top[0].rstrip())} (expected 105)')
            fence_lines = []
            continue
        if in_fence:
            fence_lines.append((line, i))

# ── Check 15: Redundancy ──────────────────────────────────────────────────────
issues = check(15, 'Redundancy / structural overlap')
# Sections excluded because they are actively being built out (more tracks pending)
_SKIP_THIN = {'reference'}
for d in sorted(os.listdir(DOCS)):
    full = os.path.join(DOCS, d)
    if not os.path.isdir(full) or d.startswith('.') or d in _SKIP_THIN:
        continue
    count = sum(1 for _, _, files in os.walk(full) for f in files if f == 'index.md')
    if 1 < count < 5:
        warn(issues, f'docs/{d}/: only {count} pages — potential thin/redundant section')

# ── Check 16: SVG XML validity ────────────────────────────────────────────────
issues = check(16, 'SVG XML validity')
if os.path.isdir(ASSETS):
    svg_count = 0
    for fname in sorted(os.listdir(ASSETS)):
        if not fname.endswith('.svg'):
            continue
        svg_count += 1
        path = os.path.join(ASSETS, fname)
        try:
            ET.fromstring(open(path, errors='replace').read())
        except ET.ParseError as e:
            warn(issues, f'assets/{fname}: {e}')
    results[16]['svg_count'] = svg_count

# ── Check 17: VMware section consolidation ────────────────────────────────────
issues = check(17, 'VMware section consolidation')
vmware = os.path.join(DOCS, 'virtualization', 'vmware')
if os.path.isdir(vmware):
    # 17a: thin sub-sections (count all .md files, including flat ones post-flatten)
    for d in sorted(os.listdir(vmware)):
        full = os.path.join(vmware, d)
        if not os.path.isdir(full):
            continue
        count = sum(1 for _, _, files in os.walk(full) for f in files if f.endswith('.md'))
        if count < 5:
            warn(issues, f'vmware/{d}/: only {count} pages — thin section')
    # 17b: knowledge section proliferation (>3 is actionable; 4 is borderline but acceptable)
    knowledge_types = ['concepts', 'internals', 'topics', 'reference']
    found = [d for d in knowledge_types if os.path.isdir(os.path.join(vmware, d))]
    if len(found) > 3:
        warn(issues, f'vmware/: {len(found)} knowledge sections coexist: {found} — consider consolidating')
    # 17c: product pair duplication — disabled after tree-flattening
    # All products now share the same template filenames (common-issues.md, health-checks.md, etc.)
    # so filename-overlap is a universal false positive. Content-diff check to be added later.

# ── Check 18: Mermaid node contrast ──────────────────────────────────────────
issues = check(18, 'Mermaid node contrast (light mode)')
def lum(hex_color):
    h = hex_color.lstrip('#')
    if len(h) == 3: h = ''.join(c*2 for c in h)
    if len(h) != 6: return 0
    r, g, b = int(h[0:2],16)/255, int(h[2:4],16)/255, int(h[4:6],16)/255
    def lin(v): return v/12.92 if v <= 0.03928 else ((v+0.055)/1.055)**2.4
    return 0.2126*lin(r) + 0.7152*lin(g) + 0.0722*lin(b)

light_fills = {}
for path in all_md():
    text = open(path).read()
    for m in re.finditer(r'classDef\s+\w+\s+fill:(#[0-9a-fA-F]{3,6})', text):
        hx = m.group(1)
        if lum(hx) > 0.25:
            rel = os.path.relpath(path, REPO)
            light_fills.setdefault(hx, []).append(rel)
for hx, paths in light_fills.items():
    warn(issues, f'Light fill {hx} (lum={lum(hx):.3f}) in {len(paths)} files — white text forced, invisible in light mode')
    for p in paths[:2]:
        warn(issues, f'  e.g. {p}')
    if len(paths) > 2:
        warn(issues, f'  ... and {len(paths)-2} more')

# ── Check 19: Prerequisites on procedure pages ────────────────────────────────
# 19a: no kb-grid landing page should have "## Before you begin"
# 19b: leaf procedure pages (no kb-grid, under proc dirs) should have one
PROC_DIRS_AUDIT = {'/deploy/', '/operations/', '/troubleshooting/', '/security/'}
issues = check(19, 'Prerequisites placement')
for path in all_md():
    content = open(path).read()
    rel  = os.path.relpath(path, DOCS)
    rpath = '/' + rel.replace(os.sep, '/')
    is_proc_dir = any(d in rpath for d in PROC_DIRS_AUDIT)

    # 19a: landing pages must NOT have "Before you begin"
    if '<div class="kb-grid' in content and '## Before you begin' in content:
        warn(issues, f'{rel}: landing page (kb-grid) has "Before you begin" — remove it')

    # 19b: leaf procedure pages SHOULD have "Before you begin"
    if (is_proc_dir
            and os.path.basename(path) not in ('faq.md', 'known-issues.md')
            and '<div class="kb-grid' not in content
            and '## Before you begin' not in content
            and '## Prerequisites' not in content
            and '## Requirements' not in content
            and len(content.splitlines()) > 20):  # skip genuine stubs
        warn(issues, f'{rel}: procedure page missing "Before you begin"')


# ── Check 22: Misplaced product sections ─────────────────────────────────────
# Detects product directories that exist both as a standalone section AND under
# their parent vendor directory — e.g. docs/virtualization/vxrail/ alongside
# docs/virtualization/vmware/vxrail/.  Both appear in auto-nav, creating
# duplicate entries and confusing users.
issues = check(22, 'Misplaced product sections (duplicate under vendor)')
_VENDOR_ROOTS = {
    os.path.join(DOCS, 'virtualization', 'vmware'): os.path.join(DOCS, 'virtualization'),
}
for vendor_dir, parent_dir in _VENDOR_ROOTS.items():
    if not os.path.isdir(vendor_dir):
        continue
    # Products that live correctly under the vendor dir
    vendor_products = {d for d in os.listdir(vendor_dir)
                       if os.path.isdir(os.path.join(vendor_dir, d))}
    # Siblings of the vendor dir (e.g. docs/virtualization/<name>/)
    siblings = {d for d in os.listdir(parent_dir)
                if os.path.isdir(os.path.join(parent_dir, d)) and d != 'vmware'}
    for name in sorted(vendor_products & siblings):
        vendor_path = os.path.relpath(os.path.join(vendor_dir, name), DOCS)
        sibling_path = os.path.relpath(os.path.join(parent_dir, name), DOCS)
        page_count = sum(1 for _, _, fs in os.walk(os.path.join(parent_dir, name))
                         for f in fs if f == 'index.md')
        warn(issues, (f'{sibling_path}/ duplicates {vendor_path}/ '
                      f'({page_count} orphaned pages — merge into vendor section)'))


# ── Check 20: Multi-H1 pages ─────────────────────────────────────────────────
# Uses line-by-line fence tracking — avoids false positives from bash # comments
# inside code blocks. Only flags genuine duplicate H1 headings in prose.
issues = check(20, 'Multi-H1 pages')
for path in all_md():
    raw = open(path).read()
    # Strip front matter
    body = re.sub(r'^---\n.*?\n---\n', '', raw, count=1, flags=re.DOTALL)
    lines = body.splitlines()
    in_fence = False
    h1s = []
    for line in lines:
        s = line.strip()
        if not in_fence:
            if s.startswith('```') or s.startswith('~~~'):
                in_fence = True
            elif line.startswith('# '):
                h1s.append(line.rstrip())
        else:
            if s == '```' or s == '~~~':
                in_fence = False
    if len(h1s) > 1:
        rel = os.path.relpath(path, DOCS)
        warn(issues, f'{rel}: {len(h1s)} H1 headings: {h1s[:3]}')


# ── Check 21: Duplicate page titles ──────────────────────────────────────────
issues = check(21, 'Duplicate page titles')
_title_map = {}
for path in all_md():
    raw = open(path).read()
    body = re.sub(r'^---\n.*?\n---\n', '', raw, count=1, flags=re.DOTALL)
    lines = body.splitlines()
    in_fence = False
    title = None
    for line in lines:
        s = line.strip()
        if not in_fence:
            if s.startswith('```') or s.startswith('~~~'):
                in_fence = True
            elif line.startswith('# ') and title is None:
                title = line[2:].strip()
                break
        else:
            if s == '```' or s == '~~~':
                in_fence = False
    if title:
        _title_map.setdefault(title, []).append(os.path.relpath(path, DOCS))

for title, paths in sorted(_title_map.items()):
    if len(paths) > 1:
        warn(issues, f'"{title}" appears on {len(paths)} pages: {paths}')


# ── Check 23: Backup retention ────────────────────────────────────────────────
issues = check(23, 'Backup retention')
_backup_dir = os.path.join(os.path.dirname(DOCS), 'backup')
if os.path.isdir(_backup_dir):
    _backups = sorted([
        d for d in os.listdir(_backup_dir)
        if os.path.isdir(os.path.join(_backup_dir, d)) and
        len(d) == 17 and d[4] == '-' and d[7] == '-'  # YYYY-MM-DD_HHMMSS
    ])
    _count = len(_backups)
    if _count > 10:
        warn(issues, f'{_count} backup snapshots exist (cap is 10) — run: cd backup && ls -1d */ | sort | head -n {_count - 10} | xargs rm -rf')
    elif _count == 0:
        warn(issues, 'No backups found — backup.sh may not be running')
    else:
        # Check total size (du -sk, quick estimate)
        try:
            import subprocess as _sp
            _result = _sp.run(['du', '-sk', _backup_dir], capture_output=True, text=True)
            _kb = int(_result.stdout.split()[0]) if _result.returncode == 0 else 0
            _gb = _kb / (1024 * 1024)
            if _gb > 15:
                warn(issues, f'Backup dir is {_gb:.1f} GB ({_count} snapshots) — run cleanup or reduce retention')
        except Exception:
            pass
else:
    warn(issues, f'Backup directory not found at {_backup_dir}')


# ── Check 24: ASCII diagram coverage ─────────────────────────────────────────
issues = check(24, 'ASCII diagram coverage')
_SKIP_DIAG = {'tags.md', 'site-map.md', 'usage-metrics.md', 'site-quality.md',
              'whats-new.md', 'reference/coming-dates.md'}  # news and a list of dates (2027-01-01)
_missing_diag = []
# Demanding a picture on every page produced hundreds of empty ones. Pages that explain how
# something works still need one; pages where people look something up don't.
_REF24 = re.compile(r'/(faq|ports|cli-reference|scripts|known-issues|common-issues|diagnostics|design-standards|integrations|'
                    r'access-control|authentication|encryption|hardening|backup-restore|install-upgrade|health-checks|escalation|procedures|'
                    r'guide|glossary|versions|gotchas)(/index)?\.md$|^/reference/cheat-sheets/')
for _path in all_md():
    _rel = os.path.relpath(_path, DOCS)
    _abs_rel = os.path.relpath(_path, REPO)
    if _rel in _SKIP_DIAG or _rel.startswith('stats/'):
        continue
    if _rel.endswith('release-notes.md'):
        continue  # a version table doesn't need a diagram (2026-12-31)
    if _REF24.search('/' + _rel):
        continue  # lists and look-up pages: a picture is welcome, not required (2026-12-31)
    if any(_abs_rel.startswith(d) for d in KNOWN_STUB_DIRS):
        continue
    _c = open(_path).read()
    if 'kb-card' in _c or 'kb-grid' in _c:
        continue  # nav pages don't need diagrams
    if re.search(r'\.(svg|png|jpg)\)', _c) or '<img ' in _c:
        continue  # pages with embedded images satisfy the diagram requirement
    if re.search(r'```(mermaid|d2|plantuml|vegalite)\b', _c):
        continue  # Mermaid/Kroki-rendered diagrams satisfy the requirement
    if not re.search(r'[┌│└┐┘]', _c):
        _missing_diag.append(_rel)
if _missing_diag:
    for _p in _missing_diag[:12]:
        warn(issues, f'No ASCII diagram: {_p}')
    if len(_missing_diag) > 12:
        warn(issues, f'... and {len(_missing_diag) - 12} more (run --full)')


# ── Check 25: See also coverage ───────────────────────────────────────────────
# Only flag leaf sub-pages inside known operational section types
_SEE_ALSO_SECTIONS = {
    'procedures', 'health-checks', 'cli-reference', 'scripts',
    'backup-restore', 'install-upgrade', 'common-issues', 'diagnostics',
    'escalation', 'access-control', 'authentication', 'encryption', 'hardening',
}
issues = check(25, 'See also cross-references')
_missing_see = []
for _path in all_md():
    _rel = os.path.relpath(_path, DOCS)
    if _rel.startswith('stats/') or _rel in {'tags.md', 'site-map.md', 'usage-metrics.md', 'site-quality.md'}:
        continue
    _parts = _rel.split(os.sep)
    # parent directory must be one of the known operational section names
    _parent = _parts[-2] if len(_parts) >= 2 else ''
    if _parent not in _SEE_ALSO_SECTIONS:
        continue
    _c = open(_path).read()
    if 'kb-card' in _c or 'kb-grid' in _c:
        continue
    if '## See also' not in _c:
        _missing_see.append(_rel)
if _missing_see:
    for _p in _missing_see[:12]:
        warn(issues, f'Missing "## See also": {_p}')
    if len(_missing_see) > 12:
        warn(issues, f'... and {len(_missing_see) - 12} more (run --full)')


# ── Check 26: Before you begin coverage ──────────────────────────────────────
issues = check(26, 'Before you begin prerequisites')
_BYB_DIRS = {'deploy', 'operations', 'troubleshooting'}
_missing_byb = []
for _path in all_md():
    _rel = os.path.relpath(_path, DOCS)
    _parts = _rel.split(os.sep)
    # only check files inside deploy/, operations/, or troubleshooting/ sub-dirs
    if not any(p in _BYB_DIRS for p in _parts[:-1]):
        continue
    _c = open(_path).read()
    if 'kb-card' in _c or 'kb-grid' in _c:
        continue
    # skip index.md landing pages (they're card-nav) and known-issues / escalation flat tables
    _fname = os.path.basename(_path)
    if _fname in ('known-issues.md', 'faq.md'):
        continue
    if len(_parts) < 3:
        continue
    if '## Before you begin' not in _c and 'Before you begin' not in _c:
        _missing_byb.append(_rel)
if _missing_byb:
    for _p in _missing_byb[:12]:
        warn(issues, f'Missing "Before you begin": {_p}')
    if len(_missing_byb) > 12:
        warn(issues, f'... and {len(_missing_byb) - 12} more (run --full)')


# ── Check 27: New platform section structure ──────────────────────────────────
issues = check(27, 'New platform section structure (OpenShift, Ceph, EVS)')
_NEW_SECTIONS = {
    'virtualization/openshift': ['architecture', 'deploy', 'operations', 'security', 'troubleshooting'],
    'storage/products/ceph':             ['architecture', 'deploy', 'operations', 'security', 'troubleshooting'],
    'cloud/aws/evs':            ['architecture', 'deploy', 'operations', 'security', 'troubleshooting'],
}
for _section, _required in _NEW_SECTIONS.items():
    _base = os.path.join(DOCS, _section)
    if not os.path.isdir(_base):
        warn(issues, f'Section missing: {_section}/')
        continue
    for _sub in _required:
        _sub_path = os.path.join(_base, _sub)
        if not os.path.isdir(_sub_path):
            warn(issues, f'{_section}/{_sub}/ missing')
        elif not os.path.exists(os.path.join(_sub_path, 'index.md')):
            # flat .md files are OK for EVS
            _flat = [f for f in os.listdir(_sub_path) if f.endswith('.md')]
            if not _flat:
                warn(issues, f'{_section}/{_sub}/ has no content')



# ── Check 28: Admin page staleness ────────────────────────────────────────────
issues = check(28, 'Admin page staleness (site-quality.md, usage-metrics.md)')
import re as _re
import datetime as _dt

_actual_count = sum(1 for _r, _ds, _fs in os.walk(DOCS) for _f in _fs if _f.endswith('.md'))

for _admin_page in ['site-quality.md', 'usage-metrics.md']:
    _page_path = os.path.join(DOCS, _admin_page)
    if not os.path.exists(_page_path):
        warn(issues, f'{_admin_page} missing')
        continue
    with open(_page_path) as _f:
        _text = _f.read()

    # Check stated page count vs actual
    _m = _re.search(r'\|\s*Total markdown pages\s*\|\s*([\d,]+)\s*\|', _text)
    if _m:
        _stated = int(_m.group(1).replace(',', ''))
        _delta = abs(_stated - _actual_count)
        _pct = _delta / _actual_count * 100 if _actual_count else 0
        if _pct > 5:
            warn(issues, f'{_admin_page}: stated {_stated} pages but actual is {_actual_count} (off by {_delta}, {_pct:.1f}%)')
    else:
        warn(issues, f'{_admin_page}: no "Total markdown pages" row found in table')

    # Check generated date — warn if more than 1 day old
    _dm = _re.search(r'Generated:\s*(\d{4}-\d{2}-\d{2})', _text)
    if _dm:
        _gen_date = _dt.date.fromisoformat(_dm.group(1))
        _age = (_dt.date.today() - _gen_date).days
        if _age > 1:
            warn(issues, f'{_admin_page}: Generated date {_dm.group(1)} is {_age} days old (>1 day)')
    else:
        warn(issues, f'{_admin_page}: no "Generated: YYYY-MM-DD" line found')


# ── Check 29: Orphaned assets ────────────────────────────────────────────────
issues = check(29, 'Orphaned assets (unreferenced files in docs/assets/)')
_referenced_assets = set()
for _path in all_md():
    _text = open(_path).read()
    for _m in re.finditer(r'(?:!\[.*?\]\(|src=")([^)"]+)', _text):
        _ref = _m.group(1)
        if _ref.startswith('http'):
            continue
        _abs = os.path.normpath(os.path.join(os.path.dirname(_path), _ref))
        _referenced_assets.add(_abs)
if os.path.isdir(ASSETS):
    for _fname in sorted(os.listdir(ASSETS)):
        _fpath = os.path.join(ASSETS, _fname)
        if not os.path.isfile(_fpath):
            continue
        if _fpath not in _referenced_assets:
            warn(issues, f'assets/{_fname}: not referenced by any page')


# ── Check 30: External link rot ───────────────────────────────────────────────
# Delegates both URL collection and HTTP checking to check_external_links.py
# rather than keeping a second copy of the same logic here. That script fixed
# two real bugs found 2026-07-04/07-08:
# 1. SSL: this Python install can't find the system CA bundle by default, so
#    every HTTPS url failed certificate verification regardless of validity.
# 2. Scope: the original URL collection here (and in check_external_links.py's
#    own first version) matched every bare http(s):// substring anywhere in a
#    page, including inside code fences. This KB's command/config examples are
#    full of intentionally-fake illustrative addresses (10.0.1.10,
#    jira.company.local, *.example.com, 169.254.169.254 cloud metadata,
#    localhost:PORT) that were never meant to resolve -- that version flagged
#    1441/1666 URLs as "dead", nearly all false positives. Real reference
#    links only appear as markdown `[text](https://...)` links outside code
#    fences; check_external_links.collect_urls() now matches only those.
# check_external_links.py also runs the requests concurrently (a plain
# sequential loop over ~1,100 URLs at an 8s timeout each is a ~2.4hr
# worst case, which is almost certainly why --check-links was never
# actually run in practice before now).
issues = check(30, 'External link rot')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_external_links import collect_urls as _collect_urls
_ext_urls = set(_collect_urls())
results[30]['url_count'] = len(_ext_urls)
if CHECK_LINKS:
    from check_external_links import check_one as _check_one
    from concurrent.futures import ThreadPoolExecutor as _TPE, as_completed as _as_completed
    with _TPE(max_workers=20) as _pool:
        _futures = {_pool.submit(_check_one, _url): _url for _url in _ext_urls}
        for _fut in _as_completed(_futures):
            _url, _status, _err = _fut.result()
            if _err:
                warn(issues, f'Error ({_err}): {_url}')
            elif _status and _status >= 400:
                warn(issues, f'HTTP {_status}: {_url}')


# ── Check 31: step pictures without steps ─────────────────────────────────────
# Until 2026-12-31 this check demanded a picture under every heading of procedures.md and
# health-checks.md. That produced 103 pictures that only said "0 steps", so it now does the opposite.
issues = check(31, 'Step pictures that contain no steps')
for _f31 in sorted(os.listdir(ASSETS)):
    if _f31.endswith('.svg') and '— 0 steps' in open(os.path.join(ASSETS, _f31), encoding='utf-8', errors='ignore').read():
        warn(issues, f'assets/{_f31}: the picture says "0 steps"; show the steps, or leave it out')


# ── Check 32: Tag coverage ────────────────────────────────────────────────────
issues = check(32, 'Tag coverage (product + domain tags)')
_mkdocs_text = open(os.path.join(REPO, 'mkdocs.yml')).read() if os.path.exists(os.path.join(REPO, 'mkdocs.yml')) else ''
_tags_enabled = bool(re.search(r'^\s*-\s*tags\b', _mkdocs_text, re.MULTILINE))
if not _tags_enabled:
    warn(issues, 'PENDING — tags plugin not enabled in mkdocs.yml (Spectacular Track 1)')
else:
    _SKIP_TAGS = {'tags.md', 'site-map.md', 'index.md', 'usage-metrics.md', 'site-quality.md',
                  'offline/index.md', 'stats/index.md'}
    for _path in all_md():
        _rel = os.path.relpath(_path, DOCS)
        if _rel in _SKIP_TAGS:
            continue
        _text = open(_path).read()
        if 'kb-grid' in _text or 'kb-card' in _text:
            continue
        _fm = re.match(r'^---\n(.*?)\n---', _text, re.DOTALL)
        if not _fm or 'tags:' not in _fm.group(1):
            warn(issues, f'{_rel}: no tags in front matter')


# ── Check 33: "Run This Routine" on health-check pages ───────────────────────
issues = check(33, '"Run This Routine" block on health-check pages')
_missing_routine = []
for _path in all_md():
    if os.path.basename(_path) != 'health-checks.md':
        continue
    _c = open(_path).read()
    if 'kb-grid' in _c or len(_c.splitlines()) < 20:
        continue
    if 'Run This Routine' not in _c:
        _missing_routine.append(os.path.relpath(_path, DOCS))
if _missing_routine:
    for _p in (_missing_routine if FULL else _missing_routine[:12]):
        warn(issues, f'Missing "Run This Routine": {_p}')
    if not FULL and len(_missing_routine) > 12:
        warn(issues, f'... and {len(_missing_routine)-12} more (run --full)')


# ── Check 34: Heading hierarchy ───────────────────────────────────────────────
issues = check(34, 'Heading hierarchy (H3 without H2, H4 without H3)')
for _path in all_md():
    _lines = open(_path).readlines()
    _in_fence = False
    _seen_h2 = _seen_h3 = False
    _violations = []
    for _i, _line in enumerate(_lines, 1):
        _s = _line.strip()
        if _s.startswith('```') or _s.startswith('~~~'):
            _in_fence = not _in_fence
        if _in_fence:
            continue
        if _line.startswith('## '):
            _seen_h2 = True; _seen_h3 = False
        elif _line.startswith('### '):
            if not _seen_h2:
                _violations.append(f'  line {_i}: H3 "{_line[4:].strip()}" before any H2')
            _seen_h3 = True
        elif _line.startswith('#### '):
            if not _seen_h3:
                _violations.append(f'  line {_i}: H4 "{_line[5:].strip()}" before any H3')
    if _violations:
        _rel = os.path.relpath(_path, DOCS)
        warn(issues, f'{_rel}:')
        for _v in _violations[:3]:
            warn(issues, _v)


# ── Check 35: "See also" link validity ───────────────────────────────────────
# Validates against site/ (built output) to account for MkDocs converting
# flat file.md → file/index.html, which shifts relative link depth by one.
# Falls back to docs/ resolution if site/ doesn't exist.
issues = check(35, '"See also" internal link validity')
_SITE = os.path.join(REPO, 'site')
_use_site = os.path.isdir(_SITE)
for _path in all_md():
    _c = open(_path).read()
    _sm = re.search(r'## See also\n(.*?)(?=\n##|\Z)', _c, re.DOTALL)
    if not _sm:
        continue
    # Directory links are resolved by the browser from the page's URL, and
    # MkDocs publishes flat file.md as file/index.html (use_directory_urls),
    # so a non-index page's effective dir is one level deeper than its source
    # dir. The no-site/ fallback used to use the source dir and reported
    # ~2,500 false "broken" links whenever site/ was absent.
    _base = _SITE if _use_site else DOCS
    _p = Path(os.path.relpath(_path, DOCS))
    if _p.name == 'index.md':
        _eff_dir = os.path.join(_base, str(_p.parent))
    else:
        _eff_dir = os.path.join(_base, str(_p.parent), _p.stem)
    for _lm in re.finditer(r'\[.*?\]\(([^)]+)\)', _sm.group(1)):
        _href = _lm.group(1).split('#')[0]
        if not _href or _href.startswith(('http', 'mailto', 'data:')):
            continue
        if _href.endswith('.md'):
            # .md links: MkDocs resolves from docs/ source position (not site/)
            _src_dir = os.path.dirname(_path)
            _tgt = os.path.normpath(os.path.join(_src_dir, _href[:-3]))
            _exists = (os.path.exists(_tgt + '.md')
                       or os.path.exists(os.path.join(_tgt, 'index.md')))
        else:
            _target = os.path.normpath(os.path.join(_eff_dir, _href))
            if _use_site:
                _exists = (os.path.exists(_target)
                           or os.path.exists(os.path.join(_target, 'index.html')))
            else:
                _exists = (os.path.exists(_target)
                           or os.path.exists(_target + '.md')
                           or os.path.exists(os.path.join(_target, 'index.md')))
        if not _exists:
            _rel = os.path.relpath(_path, DOCS)
            warn(issues, f'{_rel}: broken "See also" link "{_href}"')


# ── Check 36: Anchor fragment validity ───────────────────────────────────────
def _slug(text):
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    text = re.sub(r'[\s_]+', '-', text)
    return text.strip('-')

def _page_anchors(path):
    anchors = set()
    in_fence = False
    for line in open(path, errors='replace'):
        s = line.strip()
        if s.startswith('```') or s.startswith('~~~'):
            in_fence = not in_fence
        if in_fence:
            continue
        m = re.match(r'^(#{1,6})\s+(.+)', line)
        if m:
            anchors.add(_slug(m.group(2)))
        # attr_list explicit ids, e.g. **Term**{: #custom-id } or ## Heading {: #custom-id }
        for am in re.finditer(r'\{:\s*#([\w-]+)', line):
            anchors.add(am.group(1))
    return anchors

issues = check(36, 'Anchor fragment validity (internal #links)')
_anchor_cache = {}
for _path in all_md():
    _c = open(_path).read()
    _page_dir = os.path.dirname(_path)
    for _lm in re.finditer(r'\[.*?\]\(([^)#"]*)#([^)"]+)\)', _c):
        _file_ref, _fragment = _lm.group(1), _lm.group(2)
        if _file_ref.startswith('http'):
            continue
        if not _file_ref:
            _target_path = _path
        else:
            _raw = os.path.normpath(os.path.join(_page_dir, _file_ref))
            if os.path.isdir(_raw):
                _target_path = os.path.join(_raw, 'index.md')
            elif os.path.exists(_raw + '.md'):
                _target_path = _raw + '.md'
            elif os.path.exists(_raw):
                _target_path = _raw
            else:
                continue  # broken file ref — Check 35 already catches this
        if not os.path.exists(_target_path):
            continue
        if _target_path not in _anchor_cache:
            _anchor_cache[_target_path] = _page_anchors(_target_path)
        if _slug(_fragment) not in _anchor_cache[_target_path]:
            _rel = os.path.relpath(_path, DOCS)
            warn(issues, f'{_rel}: broken anchor "#{_fragment}" in link to "{_file_ref or "self"}"')


# ── Check 37: Missing "## Verify" on procedures pages ────────────────────────
issues = check(37, 'Missing "## Verify" section on procedures pages')
_missing_verify = []
for _path in all_md():
    if os.path.basename(_path) != 'procedures.md':
        continue
    _c = open(_path).read()
    if 'kb-grid' in _c or len(_c.splitlines()) < 20:
        continue
    if '## Verify' not in _c:
        _missing_verify.append(os.path.relpath(_path, DOCS))
if _missing_verify:
    for _p in (_missing_verify if FULL else _missing_verify[:12]):
        warn(issues, f'Missing "## Verify": {_p}')
    if not FULL and len(_missing_verify) > 12:
        warn(issues, f'... and {len(_missing_verify)-12} more (run --full)')


# ── Check 38: Video registry validity and coverage ───────────────────────────
issues = check(38, 'Video registry validity and coverage')
_videos_yml = os.path.join(REPO, 'docs', 'videos.yml')
if not os.path.exists(_videos_yml):
    warn(issues, 'docs/videos.yml not found')
else:
    try:
        import yaml as _yaml
        with open(_videos_yml) as _vf:
            _vdata = _yaml.safe_load(_vf)
        _ventries = _vdata.get('videos', []) if _vdata else []
        _bad_pages = []
        _bad_urls = []
        for _ve in _ventries:
            _vpage = os.path.join(REPO, _ve.get('page', ''))
            if not os.path.exists(_vpage):
                _bad_pages.append(_ve.get('page', '(missing page field)'))
            _vurl = _ve.get('url', '')
            if not _vurl.startswith('https://www.youtube.com/watch?v='):
                _bad_urls.append(f'{_ve.get("page","?")} — {_vurl}')
        for _p in _bad_pages:
            warn(issues, f'Registry page not found: {_p}')
        for _u in _bad_urls:
            warn(issues, f'Non-YouTube URL in registry: {_u}')
        results[38]['video_count'] = len(_ventries)
        results[38]['bad_pages'] = len(_bad_pages)
    except Exception as _e:
        warn(issues, f'Failed to parse videos.yml: {_e}')


# ── Check 39: Hub-and-spoke D2 blocks ────────────────────────────────────────
issues = check(39, 'No hub-and-spoke D2 blocks (center node with only outgoing edges)')
_D2_BLOCK = re.compile(r'```d2\n.*?\n```', re.DOTALL)
for _md in all_md():
    _txt = open(_md).read()
    if '```d2' not in _txt:
        continue
    for _blk in _D2_BLOCK.findall(_txt):
        if re.search(r'^center:', _blk, re.MULTILINE):
            warn(issues, os.path.relpath(_md, DOCS))
            break

# ── Check 40: Section Overview SVG references ─────────────────────────────────
issues = check(40, 'No Section Overview SVG references in pages')
_SEC_OV = re.compile(r'!\[[^\]]*\]\([^)]*\.svg\)|<img\s[^>]*src="[^"]*\.svg"')
_bad_svgs = set()
for _svg in os.listdir(ASSETS):
    if not _svg.endswith('.svg'):
        continue
    try:
        if 'Section Overview' in open(os.path.join(ASSETS, _svg)).read():
            _bad_svgs.add(_svg)
    except Exception:
        pass
if _bad_svgs:
    warn(issues, f'{len(_bad_svgs)} Section Overview SVG files still in assets/')
for _md in all_md():
    _txt = open(_md).read()
    for _m in _SEC_OV.finditer(_txt):
        _ref = _m.group(0)
        if any(b in _ref for b in _bad_svgs):
            warn(issues, os.path.relpath(_md, DOCS))
            break

# ── Check 41: Trivial generic D2 diagrams ────────────────────────────────────
issues = check(41, 'No trivial generic D2 diagrams (stage_N templates, hexagon hubs)')
for _md in all_md():
    _txt = open(_md).read()
    if '```d2' not in _txt:
        continue
    for _blk in _D2_BLOCK.findall(_txt):
        _nodes = re.findall(r'^(\w+):', _blk, re.MULTILINE)
        if any('stage_' in n for n in _nodes):
            warn(issues, f'{os.path.relpath(_md, DOCS)} — stage_N template')
            break
        if '{shape: hexagon}' in _blk or re.search(r'shape:\s*hexagon', _blk):
            if re.search(r'^center:', _blk, re.MULTILINE):
                warn(issues, f'{os.path.relpath(_md, DOCS)} — hexagon hub')
                break

# ── Check 42: Broken .md extension links in "See also" sections ──────────────
# MkDocs resolves .md links from docs/ source position, so valid .md links are
# fine. Only flag .md links where the target file doesn't exist in docs/ — those
# will 404 since MkDocs has no target to convert.
issues = check(42, 'No broken .md extension links in "See also" sections (would 404)')
_MD_LINK_PAT   = re.compile(r'\[([^\]]+)\]\(([^)#?]+\.md)\)')
_SEE_ALSO_BLOCK = re.compile(r'## See also.*?(?=\n##|\Z)', re.DOTALL | re.IGNORECASE)
for _md in all_md():
    _txt = open(_md).read()
    _src_dir = os.path.dirname(_md)
    for _block in _SEE_ALSO_BLOCK.finditer(_txt):
        for _lm in _MD_LINK_PAT.finditer(_block.group(0)):
            _href = _lm.group(2)
            if _href.startswith(('https://', 'http://')):
                continue  # another website, not a page that MkDocs converts
            _tgt = os.path.normpath(os.path.join(_src_dir, _href[:-3]))
            _exists = (os.path.exists(_tgt + '.md')
                       or os.path.exists(os.path.join(_tgt, 'index.md')))
            if not _exists:
                warn(issues, f'{os.path.relpath(_md, DOCS)}: [{_lm.group(1)}]({_href})')


# ── Check 43: SVG missing viewBox ────────────────────────────────────────────
# Without viewBox, CSS max-width:100% clips instead of scales the SVG,
# causing text near the right edge to appear truncated.
issues = check(43, 'SVG assets missing viewBox (causes text clipping on narrow screens)')
if os.path.isdir(ASSETS):
    for _fname in sorted(os.listdir(ASSETS)):
        if not _fname.endswith('.svg'):
            continue
        _first = open(os.path.join(ASSETS, _fname), errors='replace').readline()
        if 'viewBox' not in _first:
            warn(issues, f'assets/{_fname}: no viewBox on <svg> element')


# ── Check 44: TODO / placeholder text in published pages ─────────────────────
_TODO_PATTERNS = [
    (re.compile(r'\bTODO\b|\bFIXME\b', re.IGNORECASE), 'TODO/FIXME marker'),
    (re.compile(r'\bLorem ipsum\b', re.IGNORECASE), 'Lorem ipsum placeholder'),
    (re.compile(r'\[Content to be added\]|\[TBD\]|\[WIP\]', re.IGNORECASE), 'TBD/WIP marker'),
    # "Coming soon" only as a standalone line/heading, not inside paragraphs
    (re.compile(r'^#+\s*Coming soon\s*$|^Coming soon\.?\s*$', re.IGNORECASE | re.MULTILINE), 'Coming soon stub heading'),
]
# Skip pages that intentionally discuss historical changes, meta-docs, etc.
_TODO_SKIP = {'docs/tags.md', 'docs/site-map.md', 'docs/whats-new.md'}
issues = check(44, 'TODO / placeholder text in published pages')
for _path in all_md():
    _rel_doc = os.path.relpath(_path, REPO)
    if _rel_doc in _TODO_SKIP:
        continue
    _lines = open(_path, errors='replace').readlines()
    _in_fence = False
    for _i, _line in enumerate(_lines, 1):
        if _line.strip().startswith('```') or _line.strip().startswith('~~~'):
            _in_fence = not _in_fence
        if _in_fence:
            continue
        for _pat, _label in _TODO_PATTERNS:
            if _pat.search(_line):
                warn(issues, f'{os.path.relpath(_path, DOCS)}:{_i}: {_label}: {_line.strip()[:80]}')
                break


# ── Check 45: Missing "Applies to:" version marker ────────────────────────────
# Every content page (non-landing) should declare which product version it covers.
_APPLIES_PAT = re.compile(r'\*Applies to:', re.IGNORECASE)
_APPLIES_SKIP = {
    'tags.md', 'site-map.md', 'usage-metrics.md', 'site-quality.md',
    'index.md',
}
issues = check(45, 'Missing "*Applies to:*" version marker on content pages')
_missing_applies = []
for _path in all_md():
    _fname = os.path.basename(_path)
    if _fname in _APPLIES_SKIP:
        continue
    _c = open(_path, errors='replace').read()
    if 'kb-grid' in _c or 'kb-card' in _c:
        continue  # landing pages don't need version markers
    if len(_c.splitlines()) < 10:
        continue  # stubs
    if not _APPLIES_PAT.search(_c):
        _missing_applies.append(os.path.relpath(_path, DOCS))
if _missing_applies:
    for _p in (_missing_applies if FULL else _missing_applies[:12]):
        warn(issues, f'Missing *Applies to:*: {_p}')
    if not FULL and len(_missing_applies) > 12:
        warn(issues, f'... and {len(_missing_applies)-12} more (run --full)')

# Found 2026-12-27: Markdown in kb-summary boxes was never formatted, so 2,339 pages
# showed raw asterisks. hooks/kb_summary.py plus md_in_html fix that at build time.
_mk45 = open(os.path.join(REPO, 'mkdocs.yml'), encoding='utf-8').read()
for _need in ('  - md_in_html\n', '  - hooks/kb_summary.py\n'):
    if _need not in _mk45:
        warn(issues, f'mkdocs.yml: "{_need.strip()}" missing, summary boxes would show raw Markdown')
# Same day: tables squashed onto one line in boxes, and raw tables/images as search descriptions.
for _path in all_md():
    _c = open(_path, errors='replace').read()
    _rel = os.path.relpath(_path, DOCS)
    _m = re.search(r'\A---\n.*?^description: *([^\n]*)$.*?^---$', _c, re.S | re.M)
    if _m and re.search(r'\|-{3}|!\[', _m.group(1)):
        warn(issues, f'{_rel}: description contains a raw table or image')
    for _b in re.findall(r'<div class="kb-summary">(.*?)</div>', _c, re.S):
        if re.search(r'\| \|-{3}', _b):
            warn(issues, f'{_rel}: table squashed onto one line in the summary box')


# ── Check 46: Health-check pages missing bash command blocks ─────────────────
issues = check(46, 'Health-check pages missing executable command blocks')
_missing_bash = []
for _path in all_md():
    if os.path.basename(_path) != 'health-checks.md':
        continue
    _c = open(_path, errors='replace').read()
    if 'kb-grid' in _c or len(_c.splitlines()) < 20:
        continue
    if not re.search(r'```(bash|shell|sh|powershell|sql|cmd)\b', _c):
        _missing_bash.append(os.path.relpath(_path, DOCS))
if _missing_bash:
    for _p in (_missing_bash if FULL else _missing_bash[:12]):
        warn(issues, f'No command block: {_p}')
    if not FULL and len(_missing_bash) > 12:
        warn(issues, f'... and {len(_missing_bash)-12} more (run --full)')


# ── Check 47: Overly long pages (>1500 lines — candidates for splitting) ──────
# Exempt inherently long page types: cli-reference, scripts, procedures,
# certifications. These are reference pages that grow with content by design.
issues = check(47, 'Overly long pages (>1500 lines — split candidates)')
_LONG_SKIP = {'docs/tags.md', 'docs/site-map.md'}
_LONG_EXEMPT = ('cli-reference', 'scripts', 'procedures', 'certifications')
for _path in all_md():
    if os.path.relpath(_path, REPO) in _LONG_SKIP:
        continue
    if any(e in _path for e in _LONG_EXEMPT):
        continue
    _lc = sum(1 for _ in open(_path, errors='replace'))
    if _lc > 1500:
        warn(issues, f'{os.path.relpath(_path, DOCS)}: {_lc} lines')


# ── Check 48: FAQ pages without Q/A format ────────────────────────────────────
issues = check(48, 'FAQ pages without Q/A heading format')
_missing_qa = []
for _path in all_md():
    if os.path.basename(_path) != 'faq.md':
        continue
    _c = open(_path, errors='replace').read()
    if 'kb-grid' in _c or len(_c.splitlines()) < 10:
        continue
    # FAQ pages need either ### headings (question form) or **Q: markers
    if not re.search(r'^### .+\?', _c, re.MULTILINE) and not re.search(r'\*\*Q:', _c):
        _missing_qa.append(os.path.relpath(_path, DOCS))
if _missing_qa:
    for _p in (_missing_qa if FULL else _missing_qa[:12]):
        warn(issues, f'No Q/A format: {_p}')
    if not FULL and len(_missing_qa) > 12:
        warn(issues, f'... and {len(_missing_qa)-12} more (run --full)')


# ── Check 49: Unclosed code fences ────────────────────────────────────────────
issues = check(49, 'Unclosed code fences (odd number of triple-backtick lines)')
for _path in all_md():
    _lines = open(_path, errors='replace').readlines()
    _depth = 0
    _open_line = None
    for _i, _line in enumerate(_lines, 1):
        _s = _line.strip()
        if _s.startswith('```') or _s.startswith('~~~'):
            if _depth == 0:
                _depth = 1
                _open_line = _i
            else:
                _depth = 0
                _open_line = None
    if _depth > 0:
        _rel = os.path.relpath(_path, DOCS)
        warn(issues, f'{_rel}: unclosed fence opened at line {_open_line}')


# ── Check 50: Known-issues pages without a table ─────────────────────────────
issues = check(50, 'Known-issues pages without a Markdown table')
_missing_table = []
for _path in all_md():
    if os.path.basename(_path) != 'known-issues.md':
        continue
    _c = open(_path, errors='replace').read()
    if 'kb-grid' in _c or len(_c.splitlines()) < 10:
        continue
    if not re.search(r'^\|.+\|', _c, re.MULTILINE):
        _missing_table.append(os.path.relpath(_path, DOCS))
if _missing_table:
    for _p in (_missing_table if FULL else _missing_table[:12]):
        warn(issues, f'No table: {_p}')
    if not FULL and len(_missing_table) > 12:
        warn(issues, f'... and {len(_missing_table)-12} more (run --full)')


# ── Check 51: D2 node labels that are likely to overflow their boxes ──────────
# Labels using \n in D2 render as multi-line — check the longest *single line*.
issues = check(51, 'D2 node labels >40 chars (likely to overflow rendered box)')
_D2_LABEL = re.compile(r'```d2\n(.*?)\n```', re.DOTALL)
_D2_NODE_LABEL = re.compile(r'^\w[\w_.-]*\s*:\s*"([^"]+)"', re.MULTILINE)
for _md in all_md():
    _txt = open(_md, errors='replace').read()
    if '```d2' not in _txt:
        continue
    for _blk in _D2_LABEL.findall(_txt):
        for _lm in _D2_NODE_LABEL.finditer(_blk):
            _label = _lm.group(1)
            # D2 renders \n as line breaks — check max line length
            _max_line = max(len(ln) for ln in _label.split('\\n'))
            if _max_line > 55:
                warn(issues, f'{os.path.relpath(_md, DOCS)}: label "{_label[:55]}..."')
                break  # one warning per file is enough


# ── Check 52: PlantUML blocks without @startuml / @enduml ────────────────────
issues = check(52, 'PlantUML blocks missing @startuml / @enduml markers')
_PU_BLOCK = re.compile(r'```plantuml\n(.*?)\n```', re.DOTALL)
for _md in all_md():
    _txt = open(_md, errors='replace').read()
    if '```plantuml' not in _txt:
        continue
    for _blk in _PU_BLOCK.findall(_txt):
        if '@startuml' not in _blk or '@enduml' not in _blk:
            warn(issues, os.path.relpath(_md, DOCS))
            break


# ── Check 53: Broken all internal markdown links (not just See also) ──────────
# Checks every [text](href) link in every .md file where href is a relative
# path that ends with .md — the most common cause of 404s after page moves.
issues = check(53, 'Broken relative .md links anywhere in content (not only See also)')
_ALL_MD_LINK = re.compile(r'\[(?:[^\]]+)\]\(([^)#?]+\.md)\)')
for _md in all_md():
    _txt = open(_md, errors='replace').read()
    _src_dir = os.path.dirname(_md)
    for _lm in _ALL_MD_LINK.finditer(_txt):
        _href = _lm.group(1)
        if _href.startswith('http'):
            continue
        _tgt = os.path.normpath(os.path.join(_src_dir, _href[:-3]))
        if not (os.path.exists(_tgt + '.md')
                or os.path.exists(os.path.join(_tgt, 'index.md'))):
            warn(issues, f'{os.path.relpath(_md, DOCS)}: broken link "{_href}"')


# ── Check 54: Mermaid linear TD / subgraph diagrams (should be SVG or D2) ────
# Mermaid graph TB / flowchart TD render as narrow left-aligned diagrams that
# don't fill the content width.  Mermaid subgraph layouts cross arrows
# regardless of direction (LR subgraphs cross just as much as TD ones) --
# fixed 2026-07-03: the direction-only regex below let 130 LR-direction
# subgraph diagrams silently pass this check for days (a prior "fix" just
# changed TD->LR to satisfy the pattern-match, without removing the
# subgraphs that actually cause the crossing-arrow problem this check
# exists to catch). Both patterns should be replaced with D2 or custom SVG.
issues = check(54, 'Mermaid linear TD or subgraph diagrams (use D2/SVG instead)')
_MM_BLOCK = re.compile(r'```mermaid\n(.*?)\n```', re.DOTALL)
_MM_LINEAR = re.compile(r'^(flowchart|graph)\s+(TD|TB)\b', re.MULTILINE)
for _md in all_md():
    _txt = open(_md, errors='replace').read()
    if '```mermaid' not in _txt:
        continue
    for _blk in _MM_BLOCK.findall(_txt):
        if _MM_LINEAR.search(_blk) or 'subgraph' in _blk:
            _label = 'subgraph' if 'subgraph' in _blk else 'linear TD'
            warn(issues, f'{os.path.relpath(_md, DOCS)}: Mermaid {_label} — replace with D2 or SVG')
            break


# ── Check 55: Invented sample output or error advice ─────────────────────────
# In June 2026 a script had an AI model write "Expected output" and "Common
# errors" under almost every command, without running any of them. They were
# removed on 2026-12-22. This check stops that text from coming back (for
# example from an old branch or copy). A command with no output block is fine:
# sample output belongs here only if it was really captured or a vendor documents it.
issues = check(55, 'Invented sample output or error advice')
_FP55 = {l.strip() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'invented_output_fingerprints.txt')) if l.strip() and not l.startswith('#')}
if len(_FP55) < 10000:
    warn(issues, 'scripts/invented_output_fingerprints.txt is missing entries, so this check cannot run')

def _find_invented55(txt):
    """Yield (line number, kind) for text that matches the June 2026 script."""
    def _h(s):
        return hashlib.sha256(s.encode()).hexdigest()[:12]
    def _k(s):
        return re.sub(r'\s+', ' ', s).strip()
    if 'title="Expected output"' in txt:
        for m in re.finditer(r'```text title="Expected output"\n(.*?)```', txt, re.S):
            if _h('O' + _k(m[1])) in _FP55:
                yield txt.count('\n', 0, m.start()) + 1, 'output'
    if '"Common errors"' in txt:
        for m in re.finditer(r'^[ \t]{4,}\|\s*(.+?)\s*(?<!\\)\|\s*(.+?)\s*\|[ \t]*$', txt, re.M):
            e = re.sub(r'[`*\\|]+', '', _k(m[1])).strip().lower()
            if _h('E' + e + '|' + _k(m[2])) in _FP55:
                yield txt.count('\n', 0, m.start()) + 1, 'error advice'

for _md in all_md():
    for _ln, _kind in _find_invented55(open(_md, errors='replace').read()):
        warn(issues, f'{os.path.relpath(_md, DOCS)}:{_ln}: invented {_kind}; remove it or replace it with real, sourced output')


# ── Check 56: Directory-style relative links to nonexistent pages ────────────
# mkdocs --strict flags ANY link it can't statically pattern-match (including
# valid directory-style links like "../foo/" pointing at foo.md or foo/index.md,
# which resolve fine at runtime via directory URLs). This check instead verifies
# real existence using the same site/-relative effective-directory logic as
# Check 35 (flat file.md gets promoted to file/index.html, shifting relative
# link depth by one), to catch genuine 404s among non-.md-suffixed links
# anywhere in page content (not just "## See also" sections).
def _strip_fences56(text):
    out = []
    in_fence = False
    for line in text.splitlines(keepends=True):
        s = line.strip()
        if s.startswith('```') or s.startswith('~~~'):
            in_fence = not in_fence
            out.append(line)
            continue
        out.append('' if in_fence else line)
    return ''.join(out)

issues = check(56, 'Directory-style relative links to nonexistent pages')
for _path in all_md():
    _content = _strip_fences56(open(_path, errors='replace').read())
    if _use_site:
        _rel_to_docs = os.path.relpath(_path, DOCS)
        _p = Path(_rel_to_docs)
        if _p.name == 'index.md':
            _eff_dir = os.path.join(_SITE, str(_p.parent))
        else:
            _eff_dir = os.path.join(_SITE, str(_p.parent), _p.stem)
    else:
        _p = Path(os.path.relpath(_path, DOCS))
        if _p.name == 'index.md':
            _eff_dir = os.path.dirname(_path)
        else:
            _eff_dir = os.path.join(os.path.dirname(_path), _p.stem)
    # .xml covers the RSS plugin's build-time-generated feed files
    # (feed_rss_created.xml, feed_rss_updated.xml) -- real at build time,
    # invisible to this docs/-source-only check, same class as the already-
    # exempted .json (the plugin's JSON Feed counterpart).
    _ASSET_EXT56 = ('.svg', '.png', '.jpg', '.jpeg', '.gif', '.css', '.js', '.pdf', '.yml', '.yaml', '.zip', '.json', '.xml')
    for _lm in re.finditer(r'\[[^\]]*\]\(([^)"]+)\)', _content):
        if _lm.start() > 0 and _content[_lm.start() - 1] == '!':
            continue  # image embed — different resolution rule, Check 5's job
        _href = _lm.group(1).split('#')[0]
        if not _href or _href.startswith(('http', 'mailto', 'data', '#')):
            continue
        if _href.endswith('.md') or _href.lower().endswith(_ASSET_EXT56):
            continue  # Check 53's / Check 5's job
        if _href.startswith('/'):
            _root56 = _SITE if _use_site else DOCS
            _target = os.path.normpath(os.path.join(_root56, _href.lstrip('/')))
        else:
            _target = os.path.normpath(os.path.join(_eff_dir, _href))
        if _use_site:
            _exists = os.path.exists(_target) or os.path.exists(os.path.join(_target, 'index.html'))
        else:
            _exists = (os.path.exists(_target)
                       or os.path.exists(_target + '.md')
                       or os.path.exists(os.path.join(_target, 'index.md')))
        if not _exists:
            _rel = os.path.relpath(_path, REPO)
            warn(issues, f'{_rel}: directory-style link "{_href}" resolves to no real page')


# ── Check 57: SVG canvas smaller than its actual content ─────────────────────
# Found 2026-07-03: several diagram generators computed row Y-positions
# correctly but left a stale top-level <svg width height viewBox>, so footers
# and in a few cases entire rows rendered below/right of the visible canvas —
# invisible content, not just a cosmetic overflow. scripts/svg_canvas_fix.py
# (--apply) grows (never shrinks) the canvas to fit; this check just detects.
issues = check(57, 'SVG canvas smaller than actual content (invisible off-canvas elements)')
try:
    from svg_canvas_fix import content_extent
    if os.path.isdir(ASSETS):
        import re as _re57
        _SVG_TAG57 = _re57.compile(r'<svg\b[^>]*\bwidth="(\d+(?:\.\d+)?)"[^>]*\bheight="(\d+(?:\.\d+)?)"')
        for fname in sorted(os.listdir(ASSETS)):
            if not fname.endswith('.svg'):
                continue
            path = Path(os.path.join(ASSETS, fname))
            m = _SVG_TAG57.search(open(path, errors='replace').read())
            if not m:
                continue
            cur_w, cur_h = float(m.group(1)), float(m.group(2))
            extent = content_extent(path)
            if extent is None:
                continue
            max_x, max_y = extent
            if max_x > cur_w + 1 or max_y > cur_h + 1:
                warn(issues, f'assets/{fname}: canvas {cur_w:.0f}x{cur_h:.0f} but content '
                             f'reaches {max_x:.0f}x{max_y:.0f}')
except ImportError:
    pass


# ── Check 58: SVG "Diagram Type:" footer positioned before later content ─────
# Found 2026-07-03: distinct from Check 57 -- canvas can already be big enough
# to contain everything, but a nested <g transform="translate(...)"> pushes
# some content past a footer bar sized/positioned for shorter content, so the
# gray footer renders in the *middle* of the diagram instead of at the bottom.
issues = check(58, 'SVG footer bar rendered before (above) later diagram content')
try:
    from svg_overflow_check import NS as _NS58, walk_absolute as _walk58, local_text as _ltext58
    if os.path.isdir(ASSETS):
        for fname in sorted(os.listdir(ASSETS)):
            if not fname.endswith('.svg'):
                continue
            path = os.path.join(ASSETS, fname)
            try:
                _root58 = ET.parse(path).getroot()
            except ET.ParseError:
                continue
            _rects58, _footer_text_y = [], None
            for _elem, _ox, _oy in _walk58(_root58):
                if _elem.tag == f'{_NS58}rect':
                    try:
                        _x = float(_elem.get('x', 0)) + _ox
                        _y = float(_elem.get('y', 0)) + _oy
                        _w = float(_elem.get('width', 0))
                        _h = float(_elem.get('height', 0))
                    except ValueError:
                        continue
                    _rects58.append((_x, _y, _w, _h))
                elif _elem.tag == f'{_NS58}text':
                    _content = _ltext58(_elem)
                    if _content.strip().startswith('Diagram Type'):
                        _y_attr = _elem.get('y')
                        if _y_attr is not None:
                            _footer_text_y = float(_y_attr) + _oy
            if _footer_text_y is None or not _rects58:
                continue
            _footer_candidates = [r for r in _rects58 if r[1] <= _footer_text_y <= r[1] + r[3] + 5]
            if not _footer_candidates:
                continue
            _footer58 = max(_footer_candidates, key=lambda r: r[2])  # widest = real footer bar
            _fy, _fh = _footer58[1], _footer58[3]
            _other58 = [r for r in _rects58 if r != _footer58]
            _max_bottom58 = max((r[1] + r[3] for r in _other58), default=0)
            if _max_bottom58 - (_fy + _fh) > 5:
                warn(issues, f'assets/{fname}: footer at y={_fy:.0f} but content reaches y={_max_bottom58:.0f}')
except ImportError:
    pass


# ── Check 59: SVG text wider than its enclosing box ───────────────────────────
# Still a heuristic (no real font metrics -- estimates text width per
# character class), but PROMOTED 2026-07-09 from "soft, verify before
# fixing" to a trustworthy check: its false-positive source (documented
# 2026-07-03 -- "smallest enclosing rect" picking a nearby but semantically
# wrong box when multiple small rects spatially overlap, e.g. adjacent edge
# labels) was root-caused and fixed in svg_overflow_check.py. The correct
# rect is now selected by document-order proximity (every generator in this
# KB draws a label's background rect immediately before that label's text),
# not spatial smallest-area -- verified against all 6 previously-flagged
# files, all 6 confirmed false positives, full corpus re-scanned 0/2484.
issues = check(59, 'SVG text wider than its enclosing box')
try:
    from svg_overflow_check import analyze_svg as _analyze59
    if os.path.isdir(ASSETS):
        for fname in sorted(os.listdir(ASSETS)):
            if not fname.endswith('.svg'):
                continue
            path = Path(os.path.join(ASSETS, fname))
            findings, err = _analyze59(path)
            if findings:
                worst = max(f['overflow_px'] for f in findings)
                warn(issues, f'assets/{fname}: worst={worst:.0f}px over, {len(findings)} flagged text element(s)')
except ImportError:
    pass


# ── Check 60: Unconverted <br/> line-break tags leaking into SVG text ────────
# Found 2026-07-03 in mermaid_subgraph_to_svg.py: Mermaid labels using
# <br/>/<br> for line breaks (instead of \n) weren't being split, so the
# literal tag text rendered on the page (e.g. "Fork Remote<br/>github.com").
issues = check(60, 'Literal <br/> tags leaking into rendered SVG text')
if os.path.isdir(ASSETS):
    _BR_LEAK_RE = re.compile(r'<text\b[^>]*>[^<]*(?:&lt;br\s*/?&gt;)[^<]*</text>', re.IGNORECASE)
    for fname in sorted(os.listdir(ASSETS)):
        if not fname.endswith('.svg'):
            continue
        path = os.path.join(ASSETS, fname)
        _txt59 = open(path, errors='replace').read()
        if _BR_LEAK_RE.search(_txt59):
            warn(issues, f'assets/{fname}: literal <br/> tag found inside <text> content')


# ── Check 61: Code fence close line carries a language tag ───────────────────
# Found 2026-07-03 while investigating a wrong-title bug in a mermaid-to-SVG
# conversion: a real closing ``` fence should never have a language tag --
# if it does, that's proof an EARLIER fence was never properly closed (two
# opens got merged, one masquerading as the other's close). This causes
# real damage beyond cosmetics: any Markdown heading/prose that falls
# between the true unclosed open and this point gets silently swallowed as
# literal code-block text instead of rendering normally. Found and fixed 20
# instances across 14 files this way (2 independent bugs per file on
# average: an orphaned empty fence AND, separately, a heading+commands
# section missing its opening fence -- the two coincidentally canceled out
# in raw fence-count parity, which is why simple odd/even counting (see
# Check 49) didn't catch them).
issues = check(61, 'Code fence close line has a language tag (proof an earlier fence was never closed)')
for _md in all_md():
    _txt = open(_md, errors='replace').read()
    if '```' not in _txt and '~~~' not in _txt:
        continue
    _in_fence61 = False
    for _i, _line in enumerate(_txt.splitlines()):
        _s = _line.strip()
        if _s.startswith(('```', '~~~')):
            _tag61 = _s[3:].strip()
            if _in_fence61 and _tag61:
                warn(issues, f'{os.path.relpath(_md, DOCS)}:{_i+1}: "{_line.strip()}" '
                             f'closes a fence but carries a language tag')
            _in_fence61 = not _in_fence61


# ── Check 62: Empty <text> elements in generated SVGs ────────────────────────
# Found 2026-07-04: mermaid_subgraph_to_svg.py's fan-out parser split labels
# on every "&", including one that was a literal character inside a quoted
# label (e.g. "Command Authorization\n& Accounting"), producing a phantom
# garbage node and leaving an empty <text> element for the truncated
# original. An empty <text> element is never legitimate (there's nothing to
# render), so this is precise -- confirmed 0 false positives site-wide,
# unlike a broader "stray leading/trailing quote or bracket" heuristic tried
# first, which flagged 129 completely normal instances of instructional text
# that legitimately quotes an example phrase. Also confirmed via
# `python3 scripts/mermaid_subgraph_to_svg.py --selftest` that both known
# root causes (bare-quoted subgraph titles, and & inside quoted labels) are
# now regression-tested at the parser level, so this check is a second,
# independent safety net rather than the only line of defense.
issues = check(62, 'Empty <text> elements in generated SVGs (label-parsing failure signature)')
if os.path.isdir(ASSETS):
    _TEXT_CONTENT_RE = re.compile(r'<text\b[^>]*>([^<]*)</text>')
    for fname in sorted(os.listdir(ASSETS)):
        if not fname.endswith('.svg'):
            continue
        path = os.path.join(ASSETS, fname)
        _txt62 = open(path, errors='replace').read()
        for _m in _TEXT_CONTENT_RE.finditer(_txt62):
            if not _m.group(1).strip():
                warn(issues, f'assets/{fname}: empty <text> element (likely a truncated label)')


# ── Check 63: Raw HTML tags leaked into frontmatter description: ─────────────
# Found 2026-07-12: add_meta_descriptions.py derives descriptions from
# kb-summary <div> blocks, which can contain literal inline HTML (e.g.
# "<a href='index.md'>Operations</a>", "<code>esxcli</code>") -- the
# script's markdown-emphasis stripper didn't touch real HTML tags, so 108
# pages ended up with a <meta name="description" content="..."> attribute
# containing literal "<a href=...>"/"<code>" text instead of plain words.
# Fixed at the generator (HTML_TAG_RE strip) and all 108 regenerated; this
# check guards against the same class of bug recurring from any future
# description-generation path.
issues = check(63, 'Raw HTML tags leaked into frontmatter description:')
_DESC_HTML_RE = re.compile(r'^description:.*<[a-zA-Z][^>]*>', re.MULTILINE)
for _path in all_md():
    _fm_m = re.match(r'^---\n(.*?)\n---\n', open(_path, errors='replace').read(), re.DOTALL)
    if not _fm_m:
        continue
    if _DESC_HTML_RE.search(_fm_m.group(1)):
        warn(issues, f'{os.path.relpath(_path, DOCS)}: description: contains a raw HTML tag')


# ── Check 64: "Common errors" admonition rendered as prose, not a table ──────
# Found 2026-07-13: the "!!! warning \"Common errors\"" admonition pattern
# (error/fix pairs written as consecutive "**`code`** — explanation" lines)
# renders as one unbroken paragraph in MkDocs Material -- admonition body
# lines aren't auto-separated the way top-level paragraphs are. Converted
# 6,835+ blocks across 1,272 files to proper "| Error | Fix |" tables. This
# check catches the same prose pattern recurring from any future generator.
issues = check(64, '"Common errors" admonition rendered as prose, not a table')
_COMMON_ERR_RE = re.compile(
    r'!!! warning "Common errors"\n((?:[ \t]*\n)*[ \t]+\*\*[^\n]+ — [^\n]+\n)'
)
for _path in all_md():
    _text64 = open(_path, errors='replace').read()
    if _COMMON_ERR_RE.search(_text64):
        warn(issues, f'{os.path.relpath(_path, DOCS)}: "Common errors" block still uses prose lines, not a table')


# ── Check 65: SVG vertical box overflow / z-order text occlusion ─────────────
# Found 2026-07-13 by manual visual inspection (user-reported): a box's last
# text line sitting at/past its rect's bottom edge (Bug A), and a
# later-painted opaque rect's y-range overlapping an earlier text element's
# glyph area (Bug B) -- neither caught by Check 59 (which only measures
# horizontal width). Fixed 366 Bug-A + 1,314 Bug-B instances across 160
# files via scripts/svg_vertical_bugs_fix.py's "grow/shift, never shrink"
# cascade. ~16 files (mermaid-flowchart-generated diagrams + a handful of
# one-off hand-authored layouts) deferred -- their sibling/container
# geometry doesn't match the table/standalone patterns the fixer validates
# against, so this check reports them too rather than silently skipping.
issues = check(65, 'SVG vertical box overflow / z-order text occlusion')
try:
    from svg_vertical_bugs_fix import parse_elements as _parse65, find_bug_a as _find_a65, find_bug_b_events as _find_b65
    if os.path.isdir(ASSETS):
        for fname in sorted(os.listdir(ASSETS)):
            if not fname.endswith('.svg'):
                continue
            path65 = Path(os.path.join(ASSETS, fname))
            elems65 = _parse65(path65)
            if elems65 is None:
                continue
            a65 = _find_a65(elems65)
            b65 = _find_b65(elems65)
            if a65 or b65:
                warn(issues, f'assets/{fname}: {len(a65)} vertical-overflow, {len(b65)} occlusion instance(s) -- run scripts/svg_vertical_bugs_fix.py')
except ImportError:
    pass
# Added 2026-12-21: first line squeezed right under its card header (front page image).
try:
    from svg_edge_crossing import find_header_squeeze as _sq65
    if os.path.isdir(ASSETS):
        for fname in sorted(os.listdir(ASSETS)):
            if fname.endswith('.svg'):
                _h65 = _sq65(os.path.join(ASSETS, fname))
                if _h65:
                    warn(issues, f'assets/{fname}: {len(_h65)} card(s) with the first line squeezed under the header')
except ImportError:
    pass


# ── Common-errors table rows: shared row walker for Checks 66-67 ─────────────
def _common_error_rows():
    """Yield (path, lineno, row) for every table row in a "Common errors" admonition."""
    for _p in all_md():
        _L = open(_p, errors='replace').read().split('\n')
        for _i, _l in enumerate(_L):
            if _l != '!!! warning "Common errors"':
                continue
            _j = _i + 3  # skip "| Error | Fix |" header + separator
            while _j < len(_L) and _L[_j].startswith('    |'):
                yield _p, _j + 1, _L[_j]
                _j += 1

try:
    from fix_common_errors_stray_backtick import split_cells as _split_ce, error_cell_unbalanced as _unbal_ce
except ImportError:
    _split_ce = None


# ── Check 66: "Common errors" row doesn't split into exactly 2 cells ─────────
# Found 2026-11-23: the 2026-07-13 prose->table conversion left a stray
# trailing backtick in 48 Error cells ("| `code` (note)` | fix |"). The odd
# backtick count breaks code-span parsing for the rest of the row, so it
# renders with the wrong column split. Fix: scripts/fix_common_errors_stray_backtick.py
issues = check(66, '"Common errors" table row does not split into Error | Fix')
if _split_ce:
    for _p, _n, _row in _common_error_rows():
        if len(_split_ce(_row)) != 2 or _unbal_ce(_row):
            warn(issues, f'{os.path.relpath(_p, DOCS)}:{_n}: Error cell has a stray backtick / row splits into {len(_split_ce(_row))} cells')


# ── Check 67: "Common errors" Fix text truncated mid-sentence ────────────────
# Found 2026-11-23: rows generated by the 2026-06 command-output project
# (commit 8f6408d712) were cut off by the LLM's output limit -- e.g. "Ensure
# the JDK (not just JR", "Verify vpxd service is running with". The original
# text never existed in full, so these must be re-authored, not restored.
# Signature: Fix cell ends without terminal punctuation, or has an unclosed
# inline-code span.
issues = check(67, '"Common errors" Fix text truncated mid-sentence')
if _split_ce:
    for _p, _n, _row in _common_error_rows():
        _cells = _split_ce(_row)
        _fix = _cells[-1].strip() if len(_cells) == 2 else ''
        if _fix and (_fix.count('`') % 2 == 1 or not re.search(r'[.)`\]"\'!?>*]$', _fix)):
            warn(issues, f'{os.path.relpath(_p, DOCS)}:{_n}: Fix text appears truncated: "...{_fix[-50:]}"')


# ── Check 68: SVG arrow passes through an unrelated box ──────────────────────
# Found 2026-11-23: the Git "Distributed Model" and VCF "How It Works" Mermaid
# conversions drew straight arrows through boxes they don't connect (e.g.
# origin -> Dev B straight through "Fork Remote"). Checks 59/65 only look at
# text/box geometry, not edges. Detector: scripts/svg_edge_crossing.py
issues = check(68, 'SVG arrow passes through a box it does not connect')
try:
    from svg_edge_crossing import find_crossings as _cross68
    if os.path.isdir(ASSETS):
        for fname in sorted(os.listdir(ASSETS)):
            if fname.endswith('.svg'):
                _h68 = _cross68(os.path.join(ASSETS, fname))
                if _h68:
                    warn(issues, f'assets/{fname}: {len(_h68)} arrow/box crossing(s) -- run scripts/svg_edge_crossing.py for coordinates')
except ImportError:
    pass


# ── Check 69: connector line runs through box text ───────────────────────────
# Found 2026-11-24: the Mermaid converter drew within-subgraph edges as dashed
# centre-to-centre lines through both child boxes' text (351 lines, 86 SVGs;
# fixed by scripts/svg_fix_internal_connectors.py). Also catches hand-drawn
# diagrams whose arrows/dividers cross text. Detector: svg_edge_crossing.py
issues = check(69, 'SVG connector line runs through text')
try:
    from svg_edge_crossing import find_text_crossings as _tx69, find_child_overflow as _co70, find_text_on_text as _tt69
    if os.path.isdir(ASSETS):
        for fname in sorted(os.listdir(ASSETS)):
            if fname.endswith('.svg'):
                _h69 = _tx69(os.path.join(ASSETS, fname))
                if _h69:
                    warn(issues, f'assets/{fname}: {len(_h69)} line(s) through text')
                # Found 2026-12-22: two lines of text printed on each other in san-diagram.svg
                for _a69, _b69 in _tt69(os.path.join(ASSETS, fname)):
                    warn(issues, f'assets/{fname}: text overlaps: "{_a69[:40]}" / "{_b69[:40]}"')
except ImportError:
    _co70 = None


# ── Check 70: child box sticking out of its container ────────────────────────
# Found 2026-11-24: a child box taller than its siblings poked out of its group
# box (Commvault, NetApp ONTAP) -- leftover from an earlier automated fix.
issues = check(70, 'SVG child box sticks out of its container')
if _co70 and os.path.isdir(ASSETS):
    for fname in sorted(os.listdir(ASSETS)):
        if fname.endswith('.svg') and _co70(os.path.join(ASSETS, fname)):
            warn(issues, f'assets/{fname}: child box extends past its container')


# ── Check 71: dead "(#)" links / unflagged unverified release-notes tables ───
# Found 2026-11-25 (cert-KB Phase A): all 90 release-notes.md pages came from a
# template linking each version row to "[...](#)", and many tables hold invented
# versions (COD 3.2, DCNM 12.x, a "90-day max validity" rule). A release-notes
# version table with no real (http) source must carry the warning admonition
# added by scripts/fix_unverified_release_notes.py until Phase B verifies it.
issues = check(71, 'Dead "(#)" links or unflagged unverified release-notes table')
for _p in all_md():
    _t = open(_p, encoding='utf-8').read()
    _rel = os.path.relpath(_p, DOCS)
    for _n, _line in enumerate(_t.split('\n'), 1):
        if re.search(r'\]\(#\)', _line):
            warn(issues, f'{_rel}:{_n}: dead "(#)" link')
    if _p.endswith('release-notes.md') and '| Version |' in _t:
        _table = _t.split('| Version |', 1)[1].split('\n\n', 1)[0]
        if not re.search(r'https?://', _table) and 'Unverified version history' not in _t:
            warn(issues, f'{_rel}: version table has no source links and no "Unverified version history" warning')


# ── Check 73: verified-invalid vendor commands / API paths ───────────────────
# Found 2026-11-25 (cert-KB Phase A): nearly every vendor section contained commands,
# API paths and flags that do not exist in the vendor's own reference (e.g. NSX
# `get tunnel status`, esxcli `system settings advanced get`). Phase B1 fixes them
# section by section and registers each class in scripts/known_invalid_commands.py.
issues = check(73, 'Verified-invalid vendor command / API path')
try:
    from known_invalid_commands import RULES as _rules73
except ImportError:
    _rules73 = []
_compiled73 = [(r['scope'], re.compile(r['pattern']), r) for r in _rules73]
_seen73 = {}
if _compiled73:
    for _p in all_md():
        _rel = os.path.relpath(_p, DOCS)
        _active = [c for c in _compiled73 if _rel.startswith(c[0])]
        if not _active:
            continue
        # Same rules + same line = same answer, so reuse it (about half of all lines repeat).
        _seen = _seen73.setdefault(tuple(id(c) for c in _active), {})
        for _n, _line in enumerate(open(_p, encoding='utf-8'), 1):
            _hits = _seen.get(_line)
            if _hits is None:
                _hits = _seen[_line] = [_r for _scope, _rx, _r in _active if _rx.search(_line)]
            for _r in _hits:
                warn(issues, f'{_rel}:{_n}: {_r["wrong"]} -> {_r["right"]}')

# Found 2026-12-22: 67 different ncli/acli commands in the Nutanix section didn't exist or
# had wrong arguments. Every one is now compared with the official AOS 7.3 command reference.
from nutanix_cli_check import problems as _ntnx_problems
for _p in all_md():
    _t = open(_p, encoding='utf-8').read()
    if re.search(r'\b[an]cli\s', _t):
        for _cmd, _why in _ntnx_problems(_t):
            warn(issues, f'{os.path.relpath(_p, DOCS)}: Nutanix command "{_cmd}" -> {_why}')

# Found 2026-12-22: checklists on 200 pages showed "[ ]" as plain text, because the checkbox
# extension wasn't on. A list right after a line of text isn't seen as a list either.
_BOX = re.compile(r'\s*(?:[-*]|\d+\.) \[[ xX]\] ')
_BOXES_ON = 'pymdownx.tasklist' in open(os.path.join(os.path.dirname(DOCS.rstrip('/')), 'mkdocs.yml'), encoding='utf-8').read()
for _p in all_md():
    _l = re.sub(r'```.*?```', lambda m: '\n' * m[0].count('\n'), open(_p, encoding='utf-8').read(), flags=re.S).split('\n')
    for _n, _x in enumerate(_l):
        if _BOX.match(_x):
            if not _BOXES_ON:
                warn(issues, f'{os.path.relpath(_p, DOCS)}:{_n+1}: checkbox list, but pymdownx.tasklist is off in mkdocs.yml')
                break
            if _n and _l[_n-1] and not re.match(r'\s|#|[-*+] |\d+\. ', _l[_n-1]):
                warn(issues, f'{os.path.relpath(_p, DOCS)}:{_n+1}: checkbox list needs an empty line before it')

# Found 2026-12-22: Azure pages had az commands and options that don't exist, such as
# "az network vnet list-usage". Every one is now compared with Microsoft's CLI reference.
from az_cli_check import problems as _az_problems
for _p in all_md():
    _t = open(_p, encoding='utf-8').read()
    if re.search(r'\baz [a-z]', _t):
        for _cmd, _why in _az_problems(_t):
            warn(issues, f'{os.path.relpath(_p, DOCS)}: Azure command "{_cmd}" -> {_why}')

# Found 2026-11-30: an unclosed kb-summary div turned off Markdown for a whole page
# (its headings, warnings and tables showed as plain text). A line rule can't see this.
for _p in all_md():
    _m = re.search(r'<div class="kb-summary">(.*?)(?=\n#|\Z)', open(_p, encoding='utf-8').read(), re.S)
    if _m and '</div>' not in _m.group(1):
        warn(issues, f'{os.path.relpath(_p, DOCS)}: kb-summary box is never closed before the next heading -> add </div>')

# Found 2026-11-30: a mass Mermaid-to-d2 update dropped labels, so flowchart questions
# showed only their code ("B" or "checkDisk") while risky steps stayed. This can't see
# missing arrows. Only problem-solving pages are checked until the others are repaired.
_CODE_BOX = re.compile(r'^\s*([A-Z]\d?|[a-z]+[A-Z]\w*)\s*:\s*"?\1"?\s*(?:\{|$)', re.M)
for _p in all_md():
    _rel = os.path.relpath(_p, DOCS)
    if not re.search(r'troubleshooting|common-issues|diagnostics|escalation|runbook|scenario', _rel):
        continue
    for _m in re.finditer(r'^[ ]*```d2[^\n]*\n(.*?)^[ ]*```', open(_p, encoding='utf-8').read(), re.M | re.S):
        if _CODE_BOX.search(_m.group(1)):
            warn(issues, f'{_rel}: d2 diagram box shows only its code -> the label was lost; remove or fix the diagram')

# Found 2026-11-30: 7 pages had a warning inside a code block, so it showed as code
# beside the risky command. Any !!! or ??? box marker inside a fence is flagged.
for _p in all_md():
    _fence = None
    for _n, _line in enumerate(open(_p, encoding='utf-8'), 1):
        _m = re.match(r'^\s*(`{3,}|~{3,})(.*)$', _line)
        if _m:
            if _fence is None:
                _fence = _m.group(1)
            elif _m.group(1)[0] == _fence[0] and len(_m.group(1)) >= len(_fence) and not _m.group(2).strip():
                _fence = None
        elif _fence and re.match(r'^\s*(?:!!!|\?\?\?\+?) (?:danger|warning|caution|tip|note|info|success|failure|example|abstract)\b', _line):
            warn(issues, f'{os.path.relpath(_p, DOCS)}:{_n}: warning box is inside a code block -> move it out of the block')

# Found 2026-11-30: two pages broke SnapMirror BEFORE stopping the app or VM, so the
# last writes were never copied. Each command is fine alone; the order loses data.
# This only sees commands at the start of a line, up to 60 lines apart.
for _p in all_md():
    _brk = None
    for _n, _line in enumerate(open(_p, encoding='utf-8'), 1):
        if re.match(r'^\s*snapmirror break\b', _line):
            _brk = _n
        elif _brk and _n - _brk <= 60 and re.match(r'^\s*(?:ssh \S+ "?)?(?:sudo )?(?:Stop-VM\b|Stop-VMGuest\b|Shutdown-VMGuest\b|systemctl stop\b)', _line):
            warn(issues, f'{os.path.relpath(_p, DOCS)}:{_n}: app or VM is stopped AFTER snapmirror break (line {_brk}) -> stop it first, then confirm the final update succeeded')
            _brk = None


# ── Check 72: stale public TLS certificate lifetime ──────────────────────────
# Found 2026-11-25: pages stated the 397/398-day public TLS maximum as current.
# CA/B Forum ballot SC081: 200 days from 2026-03-15, 100 days from 2027-03-15,
# 47 days from 2029-03-15. A line citing 397/398 days must also give the
# current limit (mention 200 days) or it is flagged.
issues = check(72, 'Stale public TLS certificate lifetime (397/398 days as current)')
for _p in all_md():
    for _n, _line in enumerate(open(_p, encoding='utf-8'), 1):
        if re.search(r'\b39[78][ -]day', _line) and not re.search(r'\b200[ -]day', _line):
            warn(issues, f'{os.path.relpath(_p, DOCS)}:{_n}: cites 397/398-day TLS limit without the current 200-day rule')


# ── Check 74: wide tables on phones ──────────────────────────────────────────
# Found 2026-12-30 from a phone screenshot. The scroll-reveal script gave every table a class, so
# the theme no longer put tables in a scrolling box, and wide tables were cut off with no way to
# scroll. The first column also couldn't wrap, and a very tall table could stay invisible.
issues = check(74, 'Wide tables on phones (scrolling box, first column wraps, tall tables appear)')
_tpl74 = open(os.path.join(DOCS, 'overrides', 'main.html'), encoding='utf-8').read()
_css74 = re.sub(r'/\*.*?\*/', '', open(os.path.join(DOCS, 'stylesheets', 'extra.css'), encoding='utf-8').read(), flags=re.S)
_box74 = _tpl74.find("box.className = 'md-typeset__scrollwrap'")
_cls74 = _tpl74.find("classList.add('kb-reveal')")
if _cls74 != -1 and not 0 <= _box74 < _cls74:
    warn(issues, 'overrides/main.html: tables get a class before they are put in a .md-typeset__scrollwrap box, so wide tables are cut off on phones')
for _t74 in re.findall(r'threshold:\s*([\d.]+)', _tpl74):
    if float(_t74) > 0:
        warn(issues, f'overrides/main.html: IntersectionObserver threshold {_t74} -> use 0, or very tall tables may never appear on a phone')
if not re.search(r'\.md-typeset__scrollwrap\s*\{[^}]*overflow-x:\s*auto', _css74):
    warn(issues, 'stylesheets/extra.css: .md-typeset__scrollwrap needs overflow-x: auto')
if re.search(r'^\.md-typeset table td:first-child\s*\{[^}]*white-space:\s*nowrap', _css74, re.M) and not re.search(
        r'@media \(max-width: 600px\)\s*\{\s*\.md-typeset table td:first-child\s*\{[^}]*white-space:\s*normal', _css74):
    warn(issues, 'stylesheets/extra.css: the first table column has nowrap without a phone rule (max-width: 600px) that sets white-space: normal')
for _sel74 in re.findall(r'^([^{}@\n]*\b(?:td|table)\b[^{}\n]*)\{[^}]*white-space:\s*nowrap', _css74, re.M):
    if _sel74.strip() not in ('.md-typeset table th', '.md-typeset table td:first-child', '.kb-shortcuts-box table td:first-child'):
        warn(issues, f'stylesheets/extra.css: "{_sel74.strip()}" stops table text from wrapping; add a phone rule and list it in check 74')


# ── Check 75: phone layout ───────────────────────────────────────────────────
# Found 2026-12-30 from phone screenshots: two "back to top" buttons, dark icons on the dark bottom
# bar, an empty line under titles, and a menu where every submenu was called "Platforms".
issues = check(75, 'Phone layout (menu headers, bottom bar, title gap, back-to-top button)')
_tpl75 = open(os.path.join(DOCS, 'overrides', 'main.html'), encoding='utf-8').read()
_css75 = re.sub(r'/\*.*?\*/', '', open(os.path.join(DOCS, 'stylesheets', 'extra.css'), encoding='utf-8').read(), flags=re.S)
if 'kb-back-top' in _tpl75 and re.search(r'^\s*- navigation\.top\s*$', open(os.path.join(REPO, 'mkdocs.yml'), encoding='utf-8').read(), re.M):
    warn(issues, 'mkdocs.yml: navigation.top adds a second back-to-top button')
for _rx75, _msg75 in [
    (r'\.md-typeset \.kb-mobile-nav a\.kb-mobile-nav__btn\s*\{[^}]*color:\s*#7dd3fc', 'the bottom bar icons need their own light color, or the link color makes them dark'),
    (r'\.md-typeset :is\(h1, h2, h3, h4\) \.headerlink\s*\{[^}]*margin-right:\s*-', 'the title link needs a negative right margin on phones, or it leaves an empty line'),
    (r'\.md-sidebar--primary \.md-nav--primary \.md-nav__title\s*\{[^}]*position:\s*relative;[^}]*z-index:\s*auto;[^}]*padding:[^;}]*2\.2rem;', 'phone menu headers need position: relative, z-index: auto and room for the back arrow'),
]:
    if not re.search(_rx75, _css75):
        warn(issues, f'stylesheets/extra.css: {_msg75}')
if 'don\'t open an empty panel' not in _tpl75:
    warn(issues, 'overrides/main.html: the phone menu opens an empty panel for sections without pages below them')


# ── Check 76: filler diagrams ────────────────────────────────────────────────
# Found 2026-12-30 from a phone screenshot: 73 pages showed the same generic boxes for every
# product ("Identify Version ... Running Current", "Components ... Architecture Understood").
issues = check(76, 'Filler diagrams (same generic boxes on every product)')
_filler76 = {_f for _f in os.listdir(ASSETS) if _f.endswith('.svg') and re.search(
    r'(?s)Identify Version.*Running Current|Interactions.*Understood|(?:Network Port Topology|Frequently Asked Questions|Known Issue Lifecycle|Escalation Path|Diagnostic Decision Flow|Design Standards Flow|Integration Topology|Backup / Restore Workflow|Authentication Flow|Install / Upgrade Sequence|RBAC Access Control Flow|Encryption Layers|Hardening Taxonomy|Guide Overview|— Health Check|Automation / Script Flow|CLI Reference Flow|Fix Flow|Common Issues Overview|— Rollback Planning|— Post-Upgrade Validation|Quick Ref).*✓', open(os.path.join(ASSETS, _f), encoding='utf-8', errors='ignore').read())}
for _r76, _d76, _n76 in os.walk(DOCS):
    for _f76 in _n76:
        if _f76.endswith('.md'):
            for _b76 in re.findall(r'(?s)```d2\n(.*?)```', open(os.path.join(_r76, _f76), encoding='utf-8').read()):
                if re.search(r'(?m): uses$|Identify Symptom', _b76):
                    warn(issues, f'{os.path.relpath(os.path.join(_r76, _f76), DOCS)}: diagram is only the headings of the page with arrows')
for _r76, _d76, _n76 in os.walk(DOCS):
    for _f76 in _n76:
        if _f76.endswith('.md') and re.search(r'(?s)```vegalite\n(?:(?!```).)*?u2014 Thresholds', open(os.path.join(_r76, _f76), encoding='utf-8').read()):
            warn(issues, f'{os.path.relpath(os.path.join(_r76, _f76), DOCS)}: chart only draws a limit as a bar, write the limit in a table')
for _f in sorted(_filler76):
    warn(issues, f'assets/{_f}: filler diagram; draw what the page explains, or leave it out')


# ── Check 77: style files whose link never changes ───────────────────────────
# Found 2026-12-31 from phone screenshots: a fix was live for five hours, but the phone still
# showed the old design, because stylesheets/extra.css had the same link before and after.
issues = check(77, 'Style file links change when the file changes')
_yml77 = open(os.path.join(REPO, 'mkdocs.yml'), encoding='utf-8').read()
_hook77 = os.path.join(REPO, 'hooks', 'asset_version.py')
if not re.search(r'(?m)^\s+- hooks/asset_version\.py\s*$', _yml77) or not os.path.isfile(_hook77):
    warn(issues, 'hooks/asset_version.py is missing or not listed in mkdocs.yml: phones can keep an old design')
else:
    import runpy as _runpy77
    _css77 = re.findall(r'(?m)^extra_css:\n((?:[ \t]+- .*\n)+)', _yml77)
    _list77 = re.findall(r'- (\S+)', _css77[0]) if _css77 else []
    for _p in _runpy77.run_path(_hook77)['on_config']({'docs_dir': DOCS, 'extra_css': _list77})['extra_css']:
        if '://' not in _p and not re.search(r'\?v=[0-9a-f]{10}$', _p):
            warn(issues, f'{_p}: the link has no version (is the file missing?)')


# ── Check 78: diagrams whose boxes lost their arrows ─────────────────────────
# Found 2026-12-31: a conversion on 2026-06-28 dropped the decision boxes. The page still showed
# all other boxes, but nothing connected them. Also finds sequence pictures that only say "Output".
issues = check(78, 'Diagrams: boxes without arrows, or empty sequences')
for _r78, _d78, _n78 in os.walk(DOCS):
    for _f78 in _n78:
        if not _f78.endswith('.md'):
            continue
        _t78 = open(os.path.join(_r78, _f78), encoding='utf-8').read()
        _p78 = os.path.relpath(os.path.join(_r78, _f78), DOCS)
        if re.search(r'(?m)^\w+ --> \w+: Output$', _t78):
            warn(issues, f'{_p78}: sequence diagram that only says "Output"')
        for _b78 in re.findall(r'(?s)```d2\n(.*?)```', _t78):
            _b78 = re.sub(r'(?m)^\s*vars: \{.*$', '', _b78)
            if '{\n' in _b78:
                continue  # groups inside groups: names can't be compared this simply
            _nodes78 = set(re.findall(r'(?m)^\s*([\w-]+): "', _b78))
            _used78 = set()
            for _l78 in _b78.splitlines():
                _l78 = re.sub(r'\{.*', '', re.sub(r'"[^"]*"', '', _l78))
                _l78 = re.sub(r':.*', '', _l78)
                if re.search(r'->|<-|--', _l78):
                    _used78 |= {_x.strip() for _x in re.split(r'<->|->|<-|--', _l78)}
            _lone78 = sorted(_nodes78 - _used78)
            if _used78 and len(_lone78) >= 2:
                warn(issues, f'{_p78}: {len(_lone78)} of {len(_nodes78)} boxes have no arrow ({", ".join(_lone78[:4])})')


# ── Check 79: copy-paste filler text ─────────────────────────────────────────
# Found 2026-12-31: a generator wrote the same sentences on about 290 pages ("reference covering X, Y
# and 1 more sections", "confirm the operation completed without errors"), and cut descriptions with "...".
issues = check(79, 'Copy-paste filler text and cut-off descriptions')
_fill79 = re.compile(
    r'reference covering .* and \d+ more sections|Logging:\*\* capture command output — paste into'
    r'|Confirm the operation completed without errors in the log or management UI'
    r'|Rollback plan:\*\* document current state before any security control change'
    r'|A release containing significant new features or architectural changes; may require'
    r"|^Review the vendor's official upgrade documentation and compatibility matrix"
    r'|^description: ".*\.\.\."$')
for _p in all_md():
    for _n, _line in enumerate(open(_p, encoding='utf-8').read().split('\n'), 1):
        if _fill79.search(_line):
            warn(issues, f'{os.path.relpath(_p, DOCS)}:{_n}: filler text, write what this page really needs')


# ── Check 80: ONTAP commands ─────────────────────────────────────────────────
# Found 2026-12-31: options and field names that ONTAP doesn't have (snapmirror show -fields health,
# vserver show -fields state), and "| sort" on ONTAP's own command line.
issues = check(80, "ONTAP commands NetApp doesn't list")
from ontap_cli_check import problems as _ontap_problems
for _p in all_md():
    _t = open(_p, encoding='utf-8').read()
    if '/netapp/' in _p or re.search(r'\bONTAP\b', _t):
        for _c, _r in _ontap_problems(_t):
            warn(issues, f'{os.path.relpath(_p, DOCS)}: {_r}: {_c}')


# ── Check 81: esxcli and PowerCLI commands ───────────────────────────────────
# Found 2026-12-31: PowerCLI options and fields that don't exist (Get-VsanSpaceUsage has no
# UsedCapacityGB, so the space reports calculated with nothing), and scripts that write to $host.
issues = check(81, "VMware commands and fields Broadcom doesn't list")
from vmware_cli_check import problems as _vmware_problems
for _p in all_md():
    for _c, _r in _vmware_problems(open(_p, encoding='utf-8').read()):
        warn(issues, f'{os.path.relpath(_p, DOCS)}: {_r}: {_c}')


# ── Check 82: NSX API addresses ──────────────────────────────────────────────
# Found 2026-12-31: health checks that looped over a list that the answer doesn't have,
# so they printed nothing and looked healthy, and a virtual IP step with the wrong method.
issues = check(82, "NSX API addresses and fields Broadcom doesn't list")
from nsx_api_check import problems as _nsx_problems, load as _nsx_load
_nsx_table = _nsx_load()
for _p in all_md():
    for _c, _r in _nsx_problems(open(_p, encoding='utf-8').read(), _nsx_table):
        warn(issues, f'{os.path.relpath(_p, DOCS)}: {_r}: {_c}')

# ── Check 83: unsafe or broken code ──────────────────────────────────────────
# Found 2026-12-31: scripts with the certificate check or host key check switched off,
# a password in the code, and a Python script that could never start.
issues = check(83, 'Code with security checks off, a password, or Python that cannot run')
from code_safety_check import problems as _code_problems
for _p in all_md():
    for _c, _r in _code_problems(open(_p, encoding='utf-8').read()):
        warn(issues, f'{os.path.relpath(_p, DOCS)}: {_r}: {_c}')

# ── Check 84: PowerShell commands of Microsoft and Veeam ─────────────────────
# Found 2026-12-31: eleven Veeam commands that don't exist on two pages, and Set-GPO.
issues = check(84, "PowerShell commands and options Microsoft or Veeam doesn't list")
from powershell_cli_check import problems as _ps_problems, load as _ps_load
_ps_ref = _ps_load()
for _p in all_md():
    for _c, _r in dict.fromkeys(_ps_problems(open(_p, encoding='utf-8').read(), _ps_ref)):
        warn(issues, f'{os.path.relpath(_p, DOCS)}: {_c} {_r}')

# ── Check 85: AWS CLI commands ───────────────────────────────────────────────
# Found 2026-12-31: aws evs get-depot-url now needs --environment-id.
issues = check(85, "AWS CLI commands and options AWS doesn't list")
from aws_cli_check import problems as _aws_problems, load as _aws_load
_aws_ref = _aws_load()
for _p in all_md():
    for _c, _r in dict.fromkeys(_aws_problems(open(_p, encoding='utf-8').read(), _aws_ref)):
        warn(issues, f'{os.path.relpath(_p, DOCS)}: {_c} {_r}')

# ── Check 86: NSX command line and govc commands ─────────────────────────────
# Found 2026-12-31: the cheat sheets had NSX commands that don't exist.
issues = check(86, "NSX CLI and govc commands that the official lists don't have")
from cli_guide_check import problems as _guide_problems, nsx_file as _guide_nsx
for _p in all_md():
    _t = open(_p, encoding='utf-8').read()
    for _c, _r in _guide_problems(_t, _guide_nsx(os.path.relpath(_p, DOCS), _t)):
        warn(issues, f'{os.path.relpath(_p, DOCS)}: {_c} {_r}')

# ── Check 87: pages that claim to be for every product ───────────────────────
# Found 2026-12-31: 15 cheat sheets said this, and nobody had checked them.
issues = check(87, 'Pages that say "Applies to: All products"')
for _p in all_md():
    if os.path.relpath(_p, DOCS) == 'whats-new.md':  # about the whole site
        continue
    if re.search(r'^\*Applies to: All products\.?\*\s*$', open(_p, encoding='utf-8').read(), re.M):
        warn(issues, os.path.relpath(_p, DOCS))
# ── Check 88: diagrams with half-cut labels or equal parts in a chain ────────
# Found 2026-12-31: a script from June 2026 had cut "(Cisco Nexus 9504)" to
# "(Cisco Nexus 9504", and drew "Blade 1 -> Blade 2 -> Blade 3" for parts that
# stand next to each other.
issues = check(88, 'Diagrams with half-cut labels, or equal parts drawn as a chain')
_PEER = re.compile(r'^(?:\w+ )?(?:Node|Blade|Switch|Controller|Host|Rack|Server|ToR)\s+(?:\d+|[A-Z])\b')
for _p in all_md():
    for _b in re.findall(r'^ *```d2\n(.*?)^ *```', open(_p, encoding='utf-8').read(), re.M | re.S):
        _lab = dict(re.findall(r'^\s*([\w.-]+)\s*:\s*"((?:[^"\\]|\\.)*)"', _b, re.M))
        for _l in _lab.values():
            if _l.count('(') != _l.count(')'):
                warn(issues, f'{os.path.relpath(_p, DOCS)}: "{_l}"')
        for _x, _y in re.findall(r'^\s*([\w.-]+)\s*->\s*([\w.-]+)\s*$', _b, re.M):
            _i, _j = _PEER.match(_lab.get(_x, '')), _PEER.match(_lab.get(_y, ''))
            if _i and _j and _i[0] != _j[0] and re.sub(r'\S+$', '', _i[0]) == re.sub(r'\S+$', '', _j[0]):
                warn(issues, f'{os.path.relpath(_p, DOCS)}: {_i[0]} -> {_j[0]}')

# ── Check 89: end dates that passed, or a list that doesn't fit its page ──────
# Added 2027-01-01 with the monthly reminder (.github/workflows/coming-dates.yml).
issues = check(89, 'End dates that passed without an update (scripts/coming_dates.json)')
from coming_dates import problems as _date_problems
for _x in _date_problems():
    warn(issues, _x)

# ── Check 90: pictures with text too small for a phone ───────────────────────
# Found 2027-01-01 by the user on /virtualization/ and /san/: 111 old pictures
# showed their text about 4 pixels high. Use an upright d2 diagram or a list.
issues = check(90, 'Pictures with text under 7 pixels on a phone')
import glob as _glob
_svg_files = {os.path.basename(_s): _s for _s in _glob.glob(os.path.join(DOCS, '**', '*.svg'), recursive=True)}
for _p in all_md():
    _t = re.sub(r'^`{3,}.*?^`{3,}[ \t]*$', '', open(_p, encoding='utf-8').read(), flags=re.M | re.S)
    for _n in re.findall(r'!\[[^\]\n]*\]\([^)\n]*?([\w.-]+\.svg)\)', _t):
        if _n not in _svg_files:
            continue
        _x = open(_svg_files[_n], encoding='utf-8').read()
        _w = re.search(r'viewBox="[\d.-]+ [\d.-]+ ([\d.]+) ', _x)
        _f = sorted(float(_v) for _v in re.findall(r'font-size[=:]\s*"?\s*([\d.]+)', _x))
        if _w and _f and _f[len(_f) // 2] * min(1, 366 / float(_w[1])) < 7:
            warn(issues, f'{os.path.relpath(_p, DOCS)}: {_n}')

# ── Check 91: output boxes that say nothing ─────────────────────────────────
# Found 2027-01-01: 400 black boxes said only "Output varies ... see <address>".
# Write what a good answer looks like, or link to the official page.
issues = check(91, 'Output boxes that only say that the output varies')
for _p in all_md():
    _t = open(_p, encoding='utf-8').read()
    for _m in re.finditer(r'^[ \t]*```[^\n]*\n[ \t]*Output varies', _t, re.M):
        warn(issues, f'{os.path.relpath(_p, DOCS)}:{_t.count(chr(10), 0, _m.start()) + 1}')

# ── Check 92: wide tables become cards on a phone ────────────────────────────
# hooks/wide_tables.py names the cells, extra.css draws the cards. Both must stay, and the
# hook must still understand a normal table and leave a small one alone.
issues = check(92, 'Wide tables become cards on a phone (hooks/wide_tables.py)')
try:
    import runpy as _rp
    _wt = _rp.run_path('hooks/wide_tables.py')['on_page_content']
    def _tb(n):
        return ('<table>\n<thead>\n<tr>\n' + ''.join(f'<th>H{i}</th>\n' for i in range(n)) + '</tr>\n</thead>\n<tbody>\n<tr>\n'
                + ''.join(f'<td>c <a href="x">{i}</a></td>\n' for i in range(n)) + '</tr>\n</tbody>\n</table>')
    _o = _wt(_tb(5))
    if 'class="kb-stack"' not in _o or _o.count('data-label="H') != 5 or '<div>c <a href="x">4</a></div>' not in _o:
        issues.append('hooks/wide_tables.py: a table with 5 columns is not prepared for the phone')
    if _wt(_tb(3)) != _tb(3):
        issues.append('hooks/wide_tables.py: a table with 3 columns was changed')
    if '- hooks/wide_tables.py' not in open('mkdocs.yml').read():
        issues.append('mkdocs.yml: hooks/wide_tables.py is not switched on')
    if 'table.kb-stack' not in open('docs/stylesheets/extra.css').read():
        issues.append('docs/stylesheets/extra.css: the card style is missing')
except Exception as e:
    issues.append(f'hooks/wide_tables.py: {e}')

# ── Check 93: shorter product menus stay correct ─────────────────────────────
# hooks/nav_titles.py groups the menu of some products. Each of them needs its folder, no
# page that exists twice, and at most 9 entries on the first level of its menu.
issues = check(93, 'Product menus are short, without double pages (hooks/nav_titles.py)')
try:
    import runpy as _rp93
    _m = _rp93.run_path('hooks/nav_titles.py')
    for _p in _m['GROUPED_PRODUCTS']:
        _d = os.path.join('docs', _p)
        if not os.path.isdir(_d):
            issues.append(f'{_p}: in GROUPED_PRODUCTS, but the folder does not exist')
            continue
        _top = {n for n in os.listdir(_d) if os.path.isfile(os.path.join(_d, n, 'index.md'))}
        _left = set(_top)
        for _g, _names in _m['MENU_GROUPS'].items():
            _in = _top & _names
            if _g[0].isupper():
                _left = (_left - _in) | {_g} if len(_in) > 1 else _left
            elif _g in _top:
                _left -= _in
                for _n in sorted(_in):
                    if os.path.exists(os.path.join(_d, _g, _n + '.md')):
                        issues.append(f'{_p}: {_n}/ and {_g}/{_n}.md are the same page twice. Merge them')
        if 'integration' in _top and os.path.exists(os.path.join(_d, 'architecture/integrations.md')):
            issues.append(f'{_p}: integration/ and architecture/integrations.md are the same page twice. Merge them')
        if len(_left) > 9:
            issues.append(f'{_p}: {len(_left)} entries in the menu: {", ".join(sorted(_left))}')
    if not os.path.isfile('docs/javascripts/menu.js') or 'javascripts/menu.js' not in open('mkdocs.yml').read():
        issues.append('docs/javascripts/menu.js: missing or not switched on, so the phone menu can open on an empty list')
except Exception as e:
    issues.append(f'hooks/nav_titles.py: {e}')

# ── Check 94: search finds old names, commands and error messages ────────────
# hooks/search_trim.py prepares the index and the search program of the theme.
issues = check(94, 'Search: old names, commands and errors are found (hooks/search_trim.py)')
try:
    import runpy as _rp94, json as _js94, shutil as _sh94, subprocess as _sp94
    _s = _rp94.run_path('hooks/search_trim.py')
    _ix = _s['better_index']({'config': {'separator': ' ', 'fields': {'tags': {'boost': 1}}}, 'docs': [
        {'location': 'a/', 'title': 'A', 'text': 'x'},
        {'location': 'a/#b', 'title': 'B', 'text': '<p>x</p><pre><code># note\nesxcli storage core path list\nX=1\nmount: access denied by server\n</code></pre>'},
        {'location': 'a/#see-also', 'title': 'See also', 'text': 'x'},
        {'location': 'x/release-notes/', 'title': 'R', 'text': 'x'}]})['docs']
    if [d['location'] for d in _ix] != ['a/', 'a/#b', 'x/release-notes/']:
        issues.append('hooks/search_trim.py: the "See also" lists are back in the search')
    if 'esxcli storage core path list' not in _ix[1]['text'] or 'access denied by server' not in _ix[1]['text'] or 'X=1' in _ix[1]['text']:
        issues.append('hooks/search_trim.py: commands or error messages are not searchable')
    if _ix[2].get('boost', 1) >= 1:
        issues.append('hooks/search_trim.py: release notes come before the pages that help')
    _w = _js94.load(open('hooks/search_words.json', encoding='utf-8'))
    for _a, _b in _w.items():
        if _a != _a.lower() or '-' in _a or not _b.strip() or _a == _b:
            issues.append(f'hooks/search_words.json: "{_a}" must be small letters without "-", and lead to another word')
    _q = _s['query_program']()
    if '__ALIAS__' in _q or 'isilon' not in _q:
        issues.append('hooks/search_query.js: the list of old names is not put in')
    if _sh94.which('node'):
        _t = ('var seen=[],fn;var self={addEventListener:function(t,f){fn=f},postMessage:function(){}};' + _q +
              ';self.addEventListener("message",function(e){seen.push(e.data.data)});'
              'fn({data:{type:2,data:"Isilon not working"}});fn({data:{type:2,data:"ls --color \\"x y"}});console.log(JSON.stringify(seen))')
        _r = _sp94.run(['node', '-e', _t], capture_output=True, text=True, timeout=30)
        _o = _js94.loads(_r.stdout) if _r.returncode == 0 else ['', '']
        if '+powerscal' not in _o[0] or 'working' in _o[0] or '"' in _o[1] or '--' in _o[1]:
            issues.append('hooks/search_query.js: a question is not prepared well: ' + (_r.stderr[:120] or str(_o)))
except Exception as e:
    issues.append(f'hooks/search_trim.py: {e}')

# ── Report ────────────────────────────────────────────────────────────────────
print('\n' + '='*70)
print('KB SITE AUDIT REPORT')
print('='*70 + '\n')

clean = 0
for n in sorted(results):
    r = results[n]
    issues = r['issues']
    extra = ''
    if n == 16 and 'svg_count' in r:
        extra = f' — {r["svg_count"]} SVGs checked'
    if n == 30 and 'url_count' in r and not CHECK_LINKS:
        extra = f' — {r["url_count"]} URLs found (run --check-links to validate)'
    if n == 38 and 'video_count' in r:
        extra = f' — {r["video_count"]} videos registered'
    status = f'✅ Clean{extra}' if not issues else f'❌ {len(issues)} issue(s)'
    print(f'Check {n:2d}: {r["name"]}')
    print(f'         {status}')
    if issues:
        limit = None if FULL else 12
        for issue in issues[:limit]:
            print(f'         {issue}')
        if limit and len(issues) > limit:
            print(f'         ... and {len(issues)-limit} more (run --full to see all)')
    print()
    if not issues:
        clean += 1

print('='*70)
print(f'SUMMARY: {clean}/{len(results)} checks clean')
print('='*70 + '\n')
sys.exit(0 if clean == len(results) else 1)
