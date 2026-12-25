import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class TestValidateArtifacts(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.project_dir = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def create_compliant_artifacts(self):
        (self.project_dir / "spec.md").write_text(
            "## Business Decision Traceability\n",
            encoding="utf-8"
        )

        (self.project_dir / "plan.md").write_text(
            "## Enterprise Engineering Review\n",
            encoding="utf-8"
        )

        (self.project_dir / "tasks.md").write_text(
            "- [ ] T001 Create project\n"
            "- [ ] T002 Configure dependencies\n"
            "## Enterprise Completion Gates\n",
            encoding="utf-8"
        )

    def run_validator(self):
        return subprocess.run(
            [
                sys.executable,
                "scripts/validate_artifacts.py",
                str(self.project_dir)
            ],
            capture_output=True,
            text=True
        )

    def test_001_compliant_artifacts(self):
        # Arrange
        self.create_compliant_artifacts()

        # Act
        result = self.run_validator()

        # Assert
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.count("[PASS]"), 5)
        self.assertIn("Overall status: PASSED", result.stdout)

    def test_002_missing_spec(self):
        # Arrange
        self.create_compliant_artifacts()
        (self.project_dir / "spec.md").unlink()

        # Act
        result = self.run_validator()

        # Assert
        self.assertEqual(result.returncode, 1)
        self.assertIn("[FAIL] EA-001", result.stdout)
        self.assertIn("spec.md", result.stdout)
        self.assertIn("[SKIPPED] EA-002", result.stdout)
        self.assertIn("[PASS] EA-003", result.stdout)
        self.assertIn("[PASS] EA-004", result.stdout)
        self.assertIn("[PASS] EA-005", result.stdout)
        self.assertIn("Overall status: FAILED", result.stdout)

    def test_003_missing_plan(self):
        # Arrange
        self.create_compliant_artifacts()
        (self.project_dir / "plan.md").unlink()

        # Act
        result = self.run_validator()

        # Assert
        self.assertEqual(result.returncode, 1)
        self.assertIn("[FAIL] EA-001", result.stdout)
        self.assertIn("plan.md", result.stdout)
        self.assertIn("[PASS] EA-002", result.stdout)
        self.assertIn("[SKIPPED] EA-003", result.stdout)
        self.assertIn("[PASS] EA-004", result.stdout)
        self.assertIn("[PASS] EA-005", result.stdout)
        self.assertIn("Overall status: FAILED", result.stdout)

    def test_004_missing_tasks(self):
        # Arrange
        self.create_compliant_artifacts()
        (self.project_dir / "tasks.md").unlink()

        # Act
        result = self.run_validator()

        # Assert
        self.assertEqual(result.returncode, 1)
        self.assertIn("[FAIL] EA-001", result.stdout)
        self.assertIn("tasks.md", result.stdout)
        self.assertIn("[PASS] EA-002", result.stdout)
        self.assertIn("[PASS] EA-003", result.stdout)
        self.assertIn("[SKIPPED] EA-004", result.stdout)
        self.assertIn("[SKIPPED] EA-005", result.stdout)
        self.assertIn("Overall status: FAILED", result.stdout)

    def test_005_missing_traceability_section(self):
        # Arrange
        self.create_compliant_artifacts()

        (self.project_dir / "spec.md").write_text(
            "# Feature specification\n",
            encoding="utf-8"
        )

        # Act
        result = self.run_validator()

        # Assert
        self.assertEqual(result.returncode, 1)
        self.assertIn("[PASS] EA-001", result.stdout)
        self.assertIn("[FAIL] EA-002", result.stdout)
        self.assertIn("[PASS] EA-003", result.stdout)
        self.assertIn("[PASS] EA-004", result.stdout)
        self.assertIn("[PASS] EA-005", result.stdout)
        self.assertIn("Overall status: FAILED", result.stdout)

    def test_006_missing_engineering_review_section(self):
        # Arrange
        self.create_compliant_artifacts()

        (self.project_dir / "plan.md").write_text(
            "# Implementation plan\n",
            encoding="utf-8"
        )

        # Act
        result = self.run_validator()

        # Assert
        self.assertEqual(result.returncode, 1)
        self.assertIn("[PASS] EA-001", result.stdout)
        self.assertIn("[PASS] EA-002", result.stdout)
        self.assertIn("[FAIL] EA-003", result.stdout)
        self.assertIn("[PASS] EA-004", result.stdout)
        self.assertIn("[PASS] EA-005", result.stdout)
        self.assertIn("Overall status: FAILED", result.stdout)

    def test_007_missing_completion_gates_section(self):
        # Arrange
        self.create_compliant_artifacts()

        (self.project_dir / "tasks.md").write_text(
            "- [ ] T001 Create project\n"
            "- [ ] T002 Configure dependencies\n",
            encoding="utf-8"
        )

        # Act
        result = self.run_validator()

        # Assert
        self.assertEqual(result.returncode, 1)
        self.assertIn("[PASS] EA-001", result.stdout)
        self.assertIn("[PASS] EA-002", result.stdout)
        self.assertIn("[PASS] EA-003", result.stdout)
        self.assertIn("[FAIL] EA-004", result.stdout)
        self.assertIn("[PASS] EA-005", result.stdout)
        self.assertIn("Overall status: FAILED", result.stdout)

    def test_008_duplicate_task_id(self):
        # Arrange
        self.create_compliant_artifacts()

        (self.project_dir / "tasks.md").write_text(
            "- [ ] T012 Create project\n"
            "- [ ] T012 Configure dependencies\n"
            "## Enterprise Completion Gates\n",
            encoding="utf-8"
        )

        # Act
        result = self.run_validator()

        # Assert
        self.assertIn("[FAIL] EA-005", result.stdout)
        self.assertIn("T012", result.stdout)
        self.assertEqual(result.returncode, 1)

        for rule in ("EA-001", "EA-002", "EA-003", "EA-004"):
            self.assertIn(f"[PASS] {rule}", result.stdout)

        self.assertIn("Overall status: FAILED", result.stdout)

    def test_009_distinct_task_ids(self):
        # Arrange
        self.create_compliant_artifacts()

        (self.project_dir / "tasks.md").write_text(
            "- [X] T012 Create project\n"
            "- [ ] T021 Configure Maven (depends on T012)\n"
            "## Enterprise Completion Gates\n",
            encoding="utf-8",
        )

        # Act
        result = self.run_validator()

        # Assert
        self.assertEqual(result.returncode, 0)
        self.assertIn("[PASS] EA-005", result.stdout)
        self.assertIn("Overall status: PASSED", result.stdout)

    def test_010_multiple_violations(self):
        # Arrange
        self.create_compliant_artifacts()

        (self.project_dir / "spec.md").unlink()

        (self.project_dir / "tasks.md").write_text(
            "- [ ] T012 Create project\n"
            "- [ ] T012 Configure Maven\n",
            encoding="utf-8",
        )

        # Act
        result = self.run_validator()

        # Assert
        self.assertEqual(result.returncode, 1)
        self.assertIn("[FAIL] EA-001", result.stdout)
        self.assertIn("spec.md", result.stdout)
        self.assertIn("[SKIPPED] EA-002", result.stdout)
        self.assertIn("[PASS] EA-003", result.stdout)
        self.assertIn("[FAIL] EA-004", result.stdout)
        self.assertIn("[FAIL] EA-005", result.stdout)
        self.assertIn("T012", result.stdout)
        self.assertIn("Overall status: FAILED", result.stdout)

    def test_011_missing_directory(self):
        # Arrange
        self.project_dir = self.project_dir / "missing-feature"

        # Act
        result = self.run_validator()

        # Assert
        self.assertEqual(result.returncode, 2)
        self.assertIn("ERROR", result.stderr)
        self.assertNotIn("EA-001", result.stdout)

    def test_012_missing_argument(self):
        # Act
        result = subprocess.run(
            [sys.executable, "scripts/validate_artifacts.py"],
            capture_output=True,
            text=True,
        )

        # Assert
        self.assertEqual(result.returncode, 2)
        self.assertIn("ERROR", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_013_read_only(self):
        def snapshot():
            return {
                path.relative_to(self.project_dir): (
                    path.stat().st_mtime_ns,
                    path.read_bytes() if path.is_file() else None,
                )
                for path in self.project_dir.rglob("*")
            }

        self.create_compliant_artifacts()

        for expected_code in (0, 1):
            with self.subTest(expected_code=expected_code):

                # Arrange
                if expected_code == 1:
                    (self.project_dir / "spec.md").unlink()

                before = snapshot()

                # Act
                result = self.run_validator()

                # Assert
                self.assertEqual(snapshot(), before)
                self.assertEqual(result.returncode, expected_code)

    def test_014_invalid_utf8_spec(self):
        # Arrange
        self.create_compliant_artifacts()

        (self.project_dir / "spec.md").write_bytes(b"\xff")

        # Act
        result = self.run_validator()

        # Assert
        self.assertEqual(result.returncode, 2)
        self.assertIn("ERROR", result.stderr)
        self.assertIn("spec.md", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(result.stdout, "")