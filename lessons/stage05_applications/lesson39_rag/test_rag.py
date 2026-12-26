import json
import tempfile
import unittest
from pathlib import Path

from .rag import CASES, KnowledgeBase

MANUAL = Path(__file__).with_name("manual.json")


class TestRAG(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = self.tmp.name

    def tearDown(self):
        self.tmp.cleanup()

    def open_kb(self):
        return KnowledgeBase(self.folder)

    def test_import_and_answers(self):
        KnowledgeBase.import_manual(self.folder)
        kb = self.open_kb()
        for q, key in zip(CASES[:3], ("B:L2-3", "A:L1-2", "C:L1-2")):
            answer = kb.answer(q)
            self.assertTrue(answer.endswith(f"[{key}]"), (q, answer))
        for q in CASES[3:]:
            self.assertEqual(kb.answer(q), "证据不足")
        kb.close()

    def test_restart_consistency(self):
        KnowledgeBase.import_manual(self.folder)
        kb = self.open_kb()
        before = {q: kb.answer(q) for q in CASES}
        kb.close()
        again = self.open_kb()  # 重启：经过落盘段与 WAL 恢复
        after = {q: again.answer(q) for q in CASES}
        self.assertEqual(before, after)
        again.close()

    def test_new_query_from_stored_data(self):
        KnowledgeBase.import_manual(self.folder)
        kb = self.open_kb()
        # 不在 CASES 里的新问题：结果来自保存的语料，而不是固定规则
        answer = kb.answer("主库故障转移后怎么切？")
        self.assertIn("[B:", answer)
        self.assertIn("切换", answer)
        kb.close()

    def test_update_page(self):
        KnowledgeBase.import_manual(self.folder)
        kb = self.open_kb()
        kb.update_page("A", ["恢复误删的表时，请查阅表级恢复手册。", "先确认备份时间点。"])
        answer = kb.answer("如何恢复误删的表？")
        self.assertIn("[A:", answer)
        self.assertNotIn("适用版本", answer)
        kb.close()

    def test_delete_page(self):
        KnowledgeBase.import_manual(self.folder)
        kb = self.open_kb()
        kb.delete_page("B")
        answer = kb.answer("主库宕机后怎么恢复服务？")
        self.assertEqual(answer, "证据不足")  # 删除后不能从旧内存回答
        kb.close()
        again = self.open_kb()
        self.assertEqual(again.answer("主库宕机后怎么恢复服务？"), "证据不足")
        again.close()

    def test_zero_visible_corpus(self):
        # 只有 internal 页面：权限过滤后是合法的零候选状态，不能崩溃
        manual = Path(self.tmp.name) / "manual.json"
        manual.write_text(json.dumps({
            "D": {"scope": "internal", "title": "内部值班表",
                  "lines": ["演练排班详见内部值班表。"]}
        }))
        KnowledgeBase.import_manual(self.folder, manual)
        kb = self.open_kb()
        self.assertEqual(kb.rank("演练排班"), ([], [], [], []))
        self.assertEqual(kb.answer("演练排班"), "证据不足")
        kb.close()

    def test_all_empty_docs(self):
        manual = Path(self.tmp.name) / "manual.json"
        manual.write_text(json.dumps({
            "E": {"scope": "public", "title": "空", "lines": [""]}
        }))
        KnowledgeBase.import_manual(self.folder, manual)
        kb = self.open_kb()
        self.assertEqual(kb.answer("任意问题"), "证据不足")  # 不除零
        kb.close()


if __name__ == "__main__":
    unittest.main()
