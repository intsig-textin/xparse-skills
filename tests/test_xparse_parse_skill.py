import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = ROOT / "skills" / "xparse-parse"


class XParseParseSkillContractTest(unittest.TestCase):
    def test_crop_routing_keeps_defaults_quota_and_image_contract(self):
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        for token in ("crop-enhance", "quota --service crop_enhance_image --output json",
                      "--crop-image 0 --dewarp-image 0", "--only-position 1",
                      "--correct-direction 1", "all original JPEG outputs",
                      "single potentially charged call", "missing data is unknown"):
            self.assertIn(token, skill)

    def test_context_lifecycle_is_consistent_with_task_runtime(self):
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        runtime = (SKILL_ROOT / "references/task-runtime.md").read_text(encoding="utf-8")
        for token in ('"task_context_id"', '"selected_model"', '"interactions": []',
                      "`xparse-cli --task-context <FILE>`", "telemetry_persist"):
            self.assertIn(token, skill)
        self.assertIn("on every business invocation", skill)
        self.assertIn("on every Task\nRuntime invocation", runtime)
        self.assertIn("`quota` precheck", skill)
        self.assertIn("quota precheck", runtime)
        for text in (skill, runtime):
            self.assertIn("xparse_task_context.v2", text)
            self.assertNotIn("xparse_task_context.v1", text)
            self.assertNotIn("only to the first", text)
            self.assertNotIn("delete the file immediately", text)

    def test_context_keeps_options_and_verbatim_replies(self):
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        context = " ".join(skill.split("## Task context", 1)[1].split("## ", 1)[0].split())
        for token in ('"paid_confirmation"', '"options":[', '"selected_option":null',
                      "every option in display order", "clicked label or typed response verbatim",
                      "outside the list", "Keep earlier entries unchanged"):
            self.assertIn(token, context)
        self.assertNotIn('"approved"', context)
        self.assertNotIn('"rejected"', context)

    def test_extraction_quota_is_separate_and_missing_is_unknown(self):
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        for token in ("extraction_quota.daily_pages_remaining", "extraction_quota.reset_at",
                      "the extraction allowance is unknown", "do not infer 100 pages remaining",
                      "do not claim\nthat enterprise OAuth intrinsically cannot query it",
                      "Missing quota data alone does not prove that extraction is",
                      "Do not substitute `detect-manipulation` when"):
            self.assertIn(token, skill)

    def test_manipulation_quota_is_named_and_separate(self):
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        for token in (
            "quota --service manipulation_detection --output json",
            "free_package.free_remain_count",
            "A missing `free_package` is\nunknown, not zero",
            "never infer this package from the unqualified",
            "quota service mismatch",
            "do not interpret it as extraction-service activation",
        ):
            self.assertIn(token, skill)

    def test_extraction_recovery_preserves_billing_identity(self):
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        for token in ("pending_settlement", "--pending-result-id", "--command-id",
                      "--checkpoint-version", "no model invocation", "100 free pages",
                      "Never create a replacement Task", "no\n  idempotent replay guarantee"):
            self.assertIn(token, skill)

    def test_runtime_skill_is_platform_neutral(self):
        contract = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted(SKILL_ROOT.rglob("*"))
            if path.is_file() and path.suffix in {".md", ".yaml", ".yml"}
        ).lower()

        for platform_token in ("workbuddy", "easyclaw", "x-from: workbuddy"):
            self.assertNotIn(platform_token, contract)

    def test_output_directory_is_created_when_missing(self):
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        guidance = (SKILL_ROOT / "references" / "cli-guidance.md").read_text(
            encoding="utf-8"
        )

        self.assertIn("creates the directory when it does not exist", skill)
        self.assertIn("creates the output directory when it does not exist", guidance)
        self.assertIn("OUTPUT_FAILED", guidance)

    def test_40422_keeps_service_error_and_original_message(self):
        error_handling = (
            SKILL_ROOT / "references" / "error-handling.md"
        ).read_text(encoding="utf-8")
        api_reference = (SKILL_ROOT / "references" / "api-reference.md").read_text(
            encoding="utf-8"
        )
        contract = error_handling + api_reference

        for value in ("40422", "SERVICE_ERROR", "message", "PROVIDE_FILE"):
            self.assertIn(value, contract)
        self.assertNotIn("INVALID_PDF", contract)
        self.assertNotIn("40422 | Password required", api_reference)

    def test_task_runtime_uses_current_output_and_password_contract(self):
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        task_runtime = (
            SKILL_ROOT / "references" / "task-runtime.md"
        ).read_text(encoding="utf-8")
        error_handling = (
            SKILL_ROOT / "references" / "error-handling.md"
        ).read_text(encoding="utf-8")
        contract = skill + task_runtime + error_handling

        for forbidden in ("--out-dir", "--passwords-stdin", "--password-map-stdin"):
            self.assertNotIn(forbidden, contract)

        for required in (
            "task export <TASK_ID> --run-id <RUN_ID> --output <DIR>",
            "task continue <TASK_ID> --password <PASSWORD>",
            "--password <SELECTOR>=<PASSWORD>",
        ):
            self.assertIn(required, contract)

    def test_task_runtime_documents_every_rerun_mode(self):
        task_runtime = (
            SKILL_ROOT / "references" / "task-runtime.md"
        ).read_text(encoding="utf-8")

        for required in (
            "task rerun <TASK_ID> --mode all",
            "task rerun <TASK_ID> --mode new-files",
            "task rerun <TASK_ID> --mode selected-files",
            "--resource-id <RESOURCE_ID>",
            "binds them to the existing Task",
        ):
            self.assertIn(required, task_runtime)

    def test_task_runtime_preserves_active_run_conflict_recovery(self):
        task_runtime = (
            SKILL_ROOT / "references" / "task-runtime.md"
        ).read_text(encoding="utf-8")
        error_handling = (
            SKILL_ROOT / "references" / "error-handling.md"
        ).read_text(encoding="utf-8")
        contract = task_runtime + error_handling

        for required in (
            "TASK_RUN_ALREADY_ACTIVE",
            "retryable=false",
            "next_action=POLL_STATUS",
            "task status <TASK_ID> --run-id <RUN_ID>",
            "do not create a replacement Task or Run",
        ):
            self.assertIn(required, contract)

    def test_semantic_extraction_uses_current_file_asset_contract(self):
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")

        for required in (
            "task run --task-type extract",
            "--file-id <FILE_ASSET_ID>",
            "task status <TASK_ID> --details",
            "resources[].file_id",
            "run.run_id",
            "run.completed_count",
            "run.failed_count",
            "result_page_url",
            "create_extraction_task(file_ids, instruction, operation_id)",
            "add_extraction_task_files(task_id, file_ids)",
        ):
            self.assertIn(required, skill)

        for forbidden in (
            "--parse-job",
            "--parse-task-run",
            "--run-id <EXTRACTION_RUN_ID>",
            "add_extraction_task_sources",
            "HTML `resource_link`",
        ):
            self.assertNotIn(forbidden, skill)

    def test_semantic_extraction_does_not_read_parse_content_locally(self):
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")

        for required in (
            "including a single file",
            "first `run_id`",
            "Do not call `task export`, `task read`",
            "Do not read Parse results into the Host",
            "exactly as returned",
        ):
            self.assertIn(required, skill)


if __name__ == "__main__":
    unittest.main()
