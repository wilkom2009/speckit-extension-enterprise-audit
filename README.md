# Spec Kit Enterprise Audit

Deterministic, read-only structural validation of GitHub Spec Kit
artifacts against predefined enterprise engineering conventions.

**Version:** 0.1.0 | **Rules:** 5 | **Automated tests:** 14 | **License:** MIT

## Overview

Enterprise Audit validates feature specifications, implementation
plans, and task definitions through a standalone Python engine
available directly from the CLI or through GitHub Copilot.

It aggregates compliance violations into a single report with
standardized rule identifiers and exit codes.

## Why Enterprise Audit?

Enterprise conventions defined through templates, presets, and AI
instructions can be lost during artifact generation or revision.

Enterprise Audit provides repeatable checks for decision traceability,
engineering reviews, completion gates, and task identifier uniqueness.

Business decisions, technical approvals, and implementation readiness
remain under human responsibility.

## Native Spec Kit vs Enterprise Audit

Enterprise Audit complements Spec Kit's native capabilities
with deterministic, organization-specific compliance checks.

| Capability                   | Native Spec Kit             | Enterprise Audit                     |
| ---------------------------- | --------------------------- | ------------------------------------ |
| Artifact existence           | Workflow prerequisites      | Aggregated validation                |
| Requirements consistency     | AI-assisted analysis        | Out of scope                         |
| Requirements quality         | Generated checklists        | Out of scope                         |
| Enterprise-specific headings | Customizable templates      | Automated detection                  |
| Task ID uniqueness           | Task formatting conventions | Deterministic validation             |
| Validation results           | Workflow-dependent          | Standardized rule IDs and exit codes |
| Standalone validation        | Individual CLI scripts      | Dedicated Python validator           |

Use Spec Kit for specification-driven workflows and
cross-artifact analysis. Use Enterprise Audit to verify
structural compliance with predefined engineering conventions.

## Architecture

```mermaid
flowchart TD
    A[GitHub Copilot] --> B[Spec Kit Extension]
    B --> C[Feature Directory Resolution]
    C --> D[Python Validation Engine]
    E[CLI / CI Pipeline] --> D
    D --> F[EA-001 to EA-005]
    F --> G[Audit Report and Exit Code]
```

## Compliance Rules

| ID     | Artifact   | Requirement                                    |
| ------ | ---------- | ---------------------------------------------- |
| EA-001 | All        | `spec.md`, `plan.md` and `tasks.md` must exist |
| EA-002 | `spec.md`  | Contains `## Business Decision Traceability`   |
| EA-003 | `plan.md`  | Contains `## Enterprise Engineering Review`    |
| EA-004 | `tasks.md` | Contains `## Enterprise Completion Gates`      |
| EA-005 | `tasks.md` | Task identifiers must be unique                |

### Rule Statuses

- `PASS` — Requirement satisfied.
- `FAIL` — Compliance violation detected.
- `SKIPPED` — Required artifact unavailable.

All applicable rules are evaluated in a single audit.
Only task IDs immediately following supported Markdown checkboxes are checked for uniqueness. Sequential numbering is not required.

## Prerequisites

| Requirement                      | Standalone CLI | Copilot Integration                       |
| -------------------------------- | -------------- | ----------------------------------------- |
| Python 3.9+ (`python3`)          | Required       | Required                                  |
| Spec Kit >=1.4.0, <2.0.0         | —              | Required                                  |
| Initialized Spec Kit project     | —              | Required                                  |
| GitHub Copilot with Agent Skills | —              | Required                                  |
| Bash                             | —              | Required for automatic feature resolution |

The validation engine uses only the Python standard library.
No additional Python packages or virtual environment are required.

Tested on macOS with Spec Kit 1.4.0 and GitHub Copilot.

## Installation

### From GitHub (Recommended)

Install the published release from an initialized Spec Kit project:

```bash
specify extension add enterprise-audit \
  --from https://github.com/wilkom2009/speckit-extension-enterprise-audit/archive/refs/tags/v0.1.0.zip
```

Review and confirm the external source when prompted.

### Local Development

From the root of an initialized Spec Kit project, install
the extension from a local checkout:

```bash
specify extension add --dev ../speckit-extension-enterprise-audit
```

Adjust the relative path to match your directory structure.

Spec Kit installs the extension and registers the Copilot skill:

- `.specify/extensions/enterprise-audit/`
- `.github/skills/speckit-enterprise-audit-check/SKILL.md`

### Update

After modifying the extension source, reinstall it:

```bash
specify extension add --dev --force ../speckit-extension-enterprise-audit
```

Local source changes are not automatically propagated.
Edit the extension source rather than the generated skill.

## Usage

### GitHub Copilot

Audit the active Spec Kit feature:

```text
/speckit-enterprise-audit-check
```

Audit a specific feature directory:

```text
/speckit-enterprise-audit-check specs/003-paginated-municipality-listing
```

Relative paths are resolved from the project root.

### Standalone CLI

From the extension repository root:

```bash
python3 scripts/validate_artifacts.py /path/to/feature
```

### Example Output

```text
[PASS] EA-001
[FAIL] EA-002
[FAIL] EA-003
[FAIL] EA-004
[PASS] EA-005
Overall status: FAILED
```

The audit reports violations without modifying artifacts
or attempting automatic remediation.

## Exit Codes

| Code | Status | Meaning                              |
| ---- | ------ | ------------------------------------ |
| `0`  | PASSED | All applicable checks passed         |
| `1`  | FAILED | One or more compliance violations    |
| `2`  | ERROR  | Invalid input or artifact read error |

Validation reports are written to `stdout`.
Technical errors are written to `stderr`.

CI pipelines can use these exit codes to distinguish compliance failures from technical errors.

## Testing

Run the automated test suite from the extension repository root:

```bash
python3 -m unittest discover -s tests -v
```

The 14 automated scenarios cover:

- Compliant artifacts and missing files.
- Required sections and task ID uniqueness.
- Multiple simultaneous violations.
- Invalid arguments, directories and UTF-8 encoding.
- Read-only behavior and exit codes.

Tests use Python's built-in `unittest` framework and
isolated temporary directories.

## Design Decisions

| Decision                      | Rationale                                                       |
| ----------------------------- | --------------------------------------------------------------- |
| Deterministic Python engine   | Reproducible validation independent of the LLM                  |
| Markdown orchestration        | Native Spec Kit integration without an additional shell wrapper |
| Native feature resolution     | Reuse existing Spec Kit mechanisms                              |
| Python standard library       | Minimize dependencies and installation overhead                 |
| Explicit `python3` invocation | Avoid binding generated commands to a local virtual environment |
| Aggregated violations         | Reduce repeated audit and correction cycles                     |
| Read-only validation          | Preserve artifacts and human control over remediation           |
| Standardized exit codes       | Support automation and CI/CD integration                        |

## Known Limitations

- Structural checks only. Semantic and business validation
  require separate review.
- Case-sensitive heading detection without Markdown parsing.
- Task IDs must match the supported `T` followed by digits format.
- Rules are predefined and non-configurable.
- Copilot execution depends on agent behavior and permissions.
- Integration testing is currently limited to macOS.

## Author

**Wilson Koffi KOMLAN**  
Technical Lead | Software Architecture | Engineering Leadership | AI Enablement

[GitHub](https://github.com/wilkom2009)

## License

Released under the [MIT License](LICENSE).
