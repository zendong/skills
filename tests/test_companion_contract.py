import json
from pathlib import Path
import re
import unittest


SKILL = Path(__file__).resolve().parents[1] / "skills" / "pracmo-companion"
AGENT_CLI = 'pracmocli --env prod --base https://apis.pracmo.com/open/v1 --agent "$AGENT_ID" '


class CompanionContract(unittest.TestCase):
    def test_repo_contains_only_the_self_contained_companion(self):
        self.assertEqual([p.name for p in SKILL.parent.iterdir() if p.is_dir()], [SKILL.name])
        self.assertFalse(any(p.is_symlink() for p in SKILL.rglob("*")))


    def test_deferred_feedback_is_outside_domestic_package(self):
        for path in SKILL.rglob("*.md"):
            body = path.read_text(encoding="utf-8")
            with self.subTest(path=path.relative_to(SKILL)):
                self.assertNotIn("learning-feedback.md", body)
                self.assertNotRegex(body, r"\bfeedback (add|list)\b")

    def test_has_one_domestic_entry_and_uses_scoped_read_commands(self):
        body = (SKILL / "SKILL.md").read_text()
        self.assertRegex(body, r"(?m)^name: pracmo-companion$")
        self.assertNotIn("pracmo.app", body)
        self.assertNotIn("--env global", body)
        self.assertIn("Pracmo Companion", (SKILL / "agents" / "openai.yaml").read_text())
        commands = re.findall(r"(?m)^pracmocli .+$", body)
        self.assertGreaterEqual(len(commands), 4)
        for command in commands:
            self.assertIn("--env prod", command)
            self.assertIn("--agent", command)
        self.assertIn("tracks context", body)
        self.assertIn("unknown", body.lower())

    def test_routes_to_three_complete_in_package_creation_workflows(self):
        entry = (SKILL / "SKILL.md").read_text()
        operations = {
            "exercise": ("collections list", "collections create", "validate collection",
                         "exercises add", "exercises image-replace", "validate replace-image"),
            "action": ("actions add", "actions get", "actions lookup"),
            "checklist": ("checklists add", "checklists get", "checklists lookup"),
        }
        for kind, commands in operations.items():
            with self.subTest(kind=kind):
                relative = f"references/{kind}/workflow.md"
                self.assertIn(relative, entry)
                workflow = SKILL / relative
                self.assertTrue(workflow.is_file(), relative)
                text = workflow.read_text()
                for command in commands + ("images compress", "images validate", "images finalize"):
                    self.assertIn(AGENT_CLI + command, text)
                self.assertIn("clientRequestId", text)
                self.assertTrue((workflow.parent / f"{kind}-json-contract.md").is_file())

    def test_action_creation_handoff_requires_user_to_review_and_resume(self):
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        for instruction in ("任何类型的行动确认创建成功后", "用户可见的答复", "不要替用户恢复"):
            self.assertIn(instruction, entry)

        workflow = (SKILL / "references" / "action" / "workflow.md").read_text(encoding="utf-8")
        for instruction in ("甲程详情 → 行动 → 已暂停", "检查行动内容、打卡时间和提醒设置",
                            "确认无误后手动点击「恢复行动」", "按你的提醒设置发送打卡通知"):
            self.assertIn(instruction, workflow)

    def test_action_recovered_receipt_handoff_uses_current_status(self):
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        workflow = (SKILL / "references" / "action" / "workflow.md").read_text(encoding="utf-8")
        recovery = (SKILL / "references" / "read-back-and-recovery.md").read_text(encoding="utf-8")
        self.assertIn("只有当前为「已暂停」才提示手动恢复", entry)
        for status in ("paused", "active", "ended", "archived", "unknown"):
            self.assertRegex(workflow, rf"(?m)^\| `{status}`")
        self.assertIn("回执的 `succeeded` 仅代表已创建", workflow)
        self.assertIn("甲程归档后仍可按原请求查回执", recovery)
        self.assertIn("旧记录缺少原请求摘要", recovery)

    def test_created_objects_share_the_clickable_app_handoff(self):
        recovery = (SKILL / "references" / "read-back-and-recovery.md").read_text()
        for field in ("data.appOpenUrl", "data.appDeepLink", "Markdown 链接", "在练成 App 打开"):
            self.assertIn(field, recovery)
        self.assertLess(recovery.index("data.appOpenUrl"), recovery.index("data.appDeepLink"))
        for kind in ("explore", "exercise", "action", "checklist"):
            workflow = (SKILL / "references" / kind / "workflow.md").read_text()
            self.assertIn("../read-back-and-recovery.md#打开已保存的对象", workflow)

    def test_creation_confirmation_keeps_internal_receipt_data_out_of_replies(self):
        recovery = (SKILL / "references" / "read-back-and-recovery.md").read_text()
        self.assertIn("链接地址只放在 Markdown 链接目标中", recovery)
        self.assertIn("内部字段名、对象 ID、请求 ID、原始状态枚举", recovery)
        self.assertIn("原始 JSON、CLI 输出", recovery)
        for kind in ("action", "checklist", "exercise"):
            workflow = (SKILL / "references" / kind / "workflow.md").read_text()
            feedback = workflow.split("## 幂等与反馈", 1)[1].split("\n## ", 1)[0]
            self.assertNotRegex(feedback, r"(?m)^- 成功后报告.*`(?:trackId|actionId|checklistId|exerciseId|collectionId)`")
        action = (SKILL / "references" / "action" / "workflow.md").read_text()
        paused = next(line for line in action.splitlines() if line.startswith("| `paused` |"))
        self.assertIn("恢复后才会按计划安排打卡", paused)
        self.assertIn("按你的提醒设置发送打卡通知", paused)

    def test_local_reference_links_and_agent_cli_examples_stay_inside_package(self):
        for path in SKILL.rglob("*.md"):
            with self.subTest(path=path.relative_to(SKILL)):
                text = path.read_text()
                self.assertNotRegex(text, r"pracmo-add-(action|checklist|exercise)|\bPRACMO_API_KEY\b|\bworkbuddy\b")
                for target in re.findall(r"\]\(([^) ]+)\)", text):
                    if "://" in target or target.startswith("#"):
                        continue
                    resolved = (path.parent / target.split("#")[0]).resolve()
                    self.assertTrue(resolved.is_relative_to(SKILL))
                    self.assertTrue(resolved.is_file(), target)
                for command in re.findall(r"(?m)^pracmocli .+$", text):
                    if command == "pracmocli version":
                        continue
                    self.assertTrue(command.startswith(AGENT_CLI), command)

    def test_default_cli_install_with_compatible_minimum(self):
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        track = (SKILL / "references" / "track-reading.md").read_text(encoding="utf-8")
        readme = (SKILL.parents[1] / "README.md").read_text(encoding="utf-8")
        minimum = re.search(r'(?m)^  cli_min_version: "(\d+\.\d+\.\d+)"$', entry)
        self.assertIsNotNone(minimum)
        self.assertGreaterEqual(tuple(map(int, minimum[1].split("."))), (0, 1, 14),
                                "extended checklists and follow plans require the new local validator")
        self.assertIn(f"CLI {minimum[1]} 或更新版本", entry)
        self.assertIn(f"最低 CLI 版本为 {minimum[1]}。", track)
        self.assertIn(f"CLI {minimum[1]} 或更新版本", readme)
        self.assertIn("npm install -g @pracmo/pracmo-cli --registry=https://registry.npmjs.org/", track)
        self.assertNotIn("npm install -g @pracmo/pracmo-cli@", track)

    def test_release_skill_does_not_ship_other_endpoints_or_credentials(self):
        forbidden = (
            r"(?i)https?://(?:localhost|127\.0\.0\.1|apis[-.](?:pre|dev|staging)[-.]|apis\.pracmo\.app)",
            r"--env\s+(?:pre|local|dev|global|staging)\b|TARGET_ENV",
            r"-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----",
            r"\b(?:gh[pousr]_[A-Za-z0-9]{24,}|github_pat_[A-Za-z0-9_]{24,}|(?:AKIA|ASIA)[A-Z0-9]{16}|LTAI[A-Za-z0-9]{12,}|sk-(?:proj-)?[A-Za-z0-9_-]{24,}|npm_[A-Za-z0-9]{24,}|xox[bpars]-[A-Za-z0-9-]{15,})\b",
            r"(?i)(?:api[_-]?key|access[_-]?key|client[_-]?secret|admin[_-]?token|password|authorization|cookie)[\x22\x27]?\s*[:=]\s*[\x22\x27](?!\$|<|example|YOUR_|FIXTURE)[A-Za-z0-9_+./=-]{16,}",
            r"(?<!\d)1[3-9]\d{9}(?!\d)|/Users/[\w.-]+/|高质量练法收集库",
            r"(?i)https?://[^\s`<>\x22]+[?&](?:token|signature|api_key|auth|access_token|sign)=[^&\s]+",
        )
        allowed = {".md", ".json", ".yaml", ".py", ".svg"}
        for p in SKILL.rglob("*"):
            if not p.is_file() or "__pycache__" in p.parts:
                continue
            text = p.read_text(encoding="utf-8")
            self.assertIn(p.suffix, allowed, p.relative_to(SKILL))
            for pattern in forbidden:
                self.assertIsNone(re.search(pattern, text), p.relative_to(SKILL))

    def test_exercise_readback_uses_agent_scoped_cli(self):
        readback = SKILL / "references" / "exercise" / "read-back-and-migration.md"
        self.assertTrue(readback.is_file())
        text = readback.read_text()
        self.assertIn(AGENT_CLI + "exercises get", text)
        self.assertIn(AGENT_CLI + "exercises questions", text)
        self.assertIn(AGENT_CLI + "exercises record", text)
        self.assertIn(AGENT_CLI + "exercises lookup", text)
        self.assertIn(AGENT_CLI + "exercises sources", text)
        self.assertIn("revisionId", text)
        self.assertIn("options[].explanation", text)
        workflow = (readback.parent / "workflow.md").read_text()
        for field in ("collections lookup", "exerciseCount", "questionCount"):
            self.assertIn(field, workflow)

    def test_explore_source_uses_selected_collection_and_recovers_real_receipt(self):
        reference = SKILL / "references" / "explore"
        workflow = (reference / "workflow.md").read_text(encoding="utf-8")
        for command in ("explore-collections list", "explore-collections create", "explore-collections lookup",
                        "explores list", "explores add", "explores get", "explores move", "explores lookup", "explores practices",
                        "materials prepare", "materials get"):
            self.assertIn(AGENT_CLI + command, workflow)
        for field in ("collectionId", "exploreId", "preparedRevisionId", "succeeded", "not_found", "gone",
                      "fromCollectionId", "appDeepLink", "lastOpenedAt", "readConfirmedAt"):
            self.assertIn(field, workflow)
        contract = (reference / "explore-json-contract.md").read_text(encoding="utf-8")
        self.assertIn('"schemaVersion": "pracmo-track-explore@v1"', contract)
        self.assertIn('"contentMode": "source_import"', contract)

    def test_bilibili_preview_metadata_is_a_submit_gate(self):
        reference = SKILL / "references" / "explore"
        for path in (SKILL / "SKILL.md", reference / "workflow.md", reference / "explore-json-contract.md"):
            body = path.read_text(encoding="utf-8")
            for field in ("sourceMetadata.author", "sourceMetadata.coverUrl"):
                self.assertIn(field, body)
        workflow = (reference / "workflow.md").read_text(encoding="utf-8")
        for behavior in ("待补资料", "不提交", "不阻塞其余合格条目", "缺字幕本身不阻断",
                         "config.uploaderName", "config.coverUrl", "待验证的展示"):
            self.assertIn(behavior, workflow)
        curation = (reference / "curation.md").read_text(encoding="utf-8")
        self.assertIn("暂不提交该条", (SKILL / "SKILL.md").read_text(encoding="utf-8"))
        self.assertIn("因缺作者或封面而未保存", curation)
        scenarios = json.loads((SKILL / "evals" / "evals.json").read_text(encoding="utf-8"))["evals"]
        self.assertTrue(any("sourceMetadata.author" in case["expected_output"] and
                            "sourceMetadata.coverUrl" in case["expected_output"] and
                            "Does not submit or replace B" in case["expected_output"]
                            for case in scenarios))

    def test_bilibili_complete_subtitle_and_series_requirements(self):
        reference = SKILL / "references" / "explore"
        workflow = (reference / "workflow.md").read_text(encoding="utf-8")
        for rule in ("原样使用 `truncated: false` 的 `block.text`",
                     "将文字与 CLI 输出逐字比较", "--require-source-body",
                     "不能把截断文本、提炼或原站介绍登记为完整字幕"):
            self.assertIn(rule, workflow)
        curation = (reference / "curation.md").read_text(encoding="utf-8")
        self.assertIn("严格大于 1000", curation)
        self.assertIn("同一 UP 主的一个完整版本，按原讲次提交", curation)

    def test_external_retrieval_fallback_installs_agent_reach_on_demand(self):
        entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        reference = SKILL / "references" / "explore"
        tools = (reference / "retrieval-tools.md").read_text(encoding="utf-8")
        self.assertIn("references/explore/retrieval-tools.md", entry)
        for workflow in ("curation.md", "workflow.md", "explore-json-contract.md"):
            self.assertIn("(retrieval-tools.md)", (reference / workflow).read_text(encoding="utf-8"))
        self.assertIn("uv tool install https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip", tools)
        for command in ("agent-reach version", "agent-reach setup", "agent-reach channels",
                        "agent-reach bilibili search", "agent-reach bilibili read",
                        "agent-reach web search", "agent-reach web read"):
            self.assertIn(command, tools)
        self.assertNotIn("Skill 不自动安装", tools)


if __name__ == "__main__":
    unittest.main()
