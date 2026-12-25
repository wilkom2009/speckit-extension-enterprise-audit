import sys
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Optional
import re
from collections import Counter

class AuditStatus(Enum):
    PASS = "PASS"
    FAIL = "FAIL"
    SKIPPED = "SKIPPED"


@dataclass(frozen=True)
class AuditCheck:
    rule_id: str
    status: AuditStatus
    message: str = ""

def print_report(checks: list[AuditCheck]) -> bool:
    for check in checks:
        print(
            f"[{check.status.value}] "
            f"{check.rule_id} {check.message}".rstrip()
        )

    success = all(
        check.status is not AuditStatus.FAIL
        for check in checks
    )

    print(f"Overall status: {'PASSED' if success else 'FAILED'}")

    return success

def read_artifact(path: Path) -> Optional[str]:
    return (
        path.read_text(encoding="utf-8")
        if path.is_file()
        else None
    )


def check_section(
    content: Optional[str],
    heading: str
) -> AuditStatus:
    if content is None:
        return AuditStatus.SKIPPED

    return (
        AuditStatus.PASS
        if heading in content
        else AuditStatus.FAIL
    )

def check_task_ids(content: Optional[str]) -> AuditCheck:
    if content is None:
        return AuditCheck("EA-005", AuditStatus.SKIPPED)

    ids = re.findall(
        r"^[ \t]*-[ \t]+\[[ xX]\][ \t]+(T[0-9]+)(?=[ \t]|$)",
        content,
        re.MULTILINE,
    )

    duplicates = sorted(
        task_id
        for task_id, count in Counter(ids).items()
        if count > 1
    )

    if duplicates:
        return AuditCheck(
            "EA-005",
            AuditStatus.FAIL,
            "Duplicate task IDs: " + ", ".join(duplicates),
        )

    return AuditCheck("EA-005", AuditStatus.PASS)

def main():
    if len(sys.argv) < 2:
        print(
            "ERROR: Missing feature directory. "
            "Usage: python3 scripts/validate_artifacts.py <feature_dir>",
            file=sys.stderr,
        )
        return 2

    feature_dir = Path(sys.argv[1])

    if not feature_dir.is_dir():
        print(
            f"ERROR: Invalid feature directory: {feature_dir}",
            file=sys.stderr
        )
        return 2

    artifacts = {}

    for name in ("spec.md", "plan.md", "tasks.md"):
        try:
            artifacts[name] = read_artifact(feature_dir / name)

        except UnicodeDecodeError:
            print(
                f"ERROR: Invalid UTF-8 in {name}",
                file=sys.stderr,
            )
            return 2

        except OSError as exc:
            print(
                f"ERROR: Cannot read {name}: {exc.strerror}",
                file=sys.stderr,
            )
            return 2

    missing = [
        name for name, content in artifacts.items()
        if content is None
    ]

    presence = AuditCheck(
        "EA-001",
        AuditStatus.FAIL if missing else AuditStatus.PASS,
        "Missing " + ", ".join(missing) if missing else "",
    )

    checks = [
        presence,
        AuditCheck(
            "EA-002",
            check_section(
                artifacts["spec.md"],
                "## Business Decision Traceability"
            )
        ),
        AuditCheck(
            "EA-003",
            check_section(
                artifacts["plan.md"],
                "## Enterprise Engineering Review"
            )
        ),
        AuditCheck(
            "EA-004",
            check_section(
                artifacts["tasks.md"],
                "## Enterprise Completion Gates"
            )
        ),
        check_task_ids(artifacts["tasks.md"]),
    ]

    success = print_report(checks)

    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())