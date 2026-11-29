---
tags:
  - python
description: "Version history and release notes for Python."
---
# Python — Release Notes

*Applies to: Python 3.9 – 3.15 (support status as of 2026-11-26)*

<div class="kb-summary">
Version history and release notes for Python.
</div>

![Release Notes](../../assets/python-release-notes.svg)

## Version History

Release dates, support status and end-of-life dates are from the Python Developer's Guide ([Status of Python versions](https://devguide.python.org/versions/)); latest patch releases are from the [python.org release list](https://www.python.org/downloads/). Python has no LTS releases: each feature release gets bugfix releases for two years (18 months for versions before 3.13), then security-only releases until its end of life five years after release.

| Version | Released | Summary | Notes |
|---------|----------|---------|-------|
| 3.15 | 2026-10-09 | Explicit lazy imports (PEP 810), `frozendict` built-in (PEP 814), sentinel built-in (PEP 661), dedicated profiling package (PEP 799), upgraded experimental JIT | Bugfix; EOL 2031-10; latest 3.15.2 (2026-10-25) — [What's New](https://docs.python.org/3.15/whatsnew/3.15.html) |
| 3.14 | 2025-10-07 | Deferred evaluation of annotations (PEP 649/749), template string literals (PEP 750), multiple interpreters in the stdlib (PEP 734), Zstandard support (PEP 784) | Bugfix; EOL 2030-10; latest 3.14.10 (2026-10-25) — [What's New](https://docs.python.org/3.14/whatsnew/3.14.html) |
| 3.13 | 2024-10-07 | New interactive interpreter, experimental free-threaded build, experimental JIT compiler; PEP 594 "dead batteries" (`cgi`, `telnetlib`, `crypt`, ...) and `2to3`/`lib2to3` removed | Security fixes only; EOL 2029-10; latest 3.13.18 (2026-10-25) — [What's New](https://docs.python.org/3.13/whatsnew/3.13.html) |
| 3.12 | 2023-10-02 | Type parameter syntax (PEP 695), formalized f-strings (PEP 701), per-interpreter GIL (PEP 684); `distutils`, `imp`, `asynchat`/`asyncore` removed; `datetime.utcnow()` deprecated | Security fixes only; EOL 2028-10; latest 3.12.16 (2026-10-25) — [What's New](https://docs.python.org/3.12/whatsnew/3.12.html) |
| 3.11 | 2022-10-24 | Faster CPython, fine-grained error locations in tracebacks (PEP 657), exception groups and `except*` (PEP 654) | Security fixes only; EOL 2027-10; latest 3.11.18 (2026-10-25) — [What's New](https://docs.python.org/3.11/whatsnew/3.11.html) |
| 3.10 | 2021-10-04 | Structural pattern matching (PEP 634), parenthesized context managers, union type operator (PEP 604) | **End of life 2026-10-01**; last release 3.10.22 (2026-10-01) — [What's New](https://docs.python.org/3.10/whatsnew/3.10.html) |
| 3.9 | 2020-10-05 | Dict merge/update operators, `str.removeprefix()`/`removesuffix()`, generics in standard collections, new `zoneinfo` module | **End of life 2025-10-31**; last release 3.9.25 (2025-10-31) — [What's New](https://docs.python.org/3.9/whatsnew/3.9.html) |

## Key Terminology

**Major Version**
: A release containing significant new features or architectural changes; may require additional planning and testing.

**Patch Release**
: A targeted fix release that addresses bugs or security issues within a major/minor version.

**EOL (End of Life)**
: Date after which the vendor no longer provides updates, security patches, or technical support.

**Upgrade Path**
: The supported sequence of versions a system must traverse to reach a target version (some versions cannot be skipped).

## Upgrade Path

Review the vendor's official upgrade documentation and compatibility matrix before beginning any version change. Validate that all dependent components (OS, drivers, integration plugins) support the target version. Perform upgrades in a staged approach: dev/test environment first, then production. Capture a snapshot or backup immediately prior to the upgrade window. After the upgrade, run post-validation health checks and confirm all services are operating normally.
