import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from langhuan_memory import LanghuanMemory, default_summary_hook


def hook(messages):
    return f"钩子摘要×{len(messages)}"


class TestWorkingWindow(unittest.TestCase):
    def test_window_rollover(self):
        mem = LanghuanMemory(window_size=3)
        for i in range(5):
            mem.add("user", f"消息{i}")
        working = mem.working()
        self.assertEqual(len(working), 3)
        self.assertEqual([m["content"] for m in working], ["消息2", "消息3", "消息4"])

    def test_window_larger_than_history(self):
        mem = LanghuanMemory(window_size=100)
        mem.add("user", "只有一条")
        self.assertEqual(len(mem.working()), 1)

    def test_invalid_window_size(self):
        with self.assertRaises(ValueError):
            LanghuanMemory(window_size=0)


class TestHistoryAndSummary(unittest.TestCase):
    def test_history_keeps_all(self):
        mem = LanghuanMemory(window_size=2)
        for i in range(10):
            mem.add("user", f"m{i}")
        self.assertEqual(len(mem.history()), 10)

    def test_summary_triggers_after_threshold(self):
        mem = LanghuanMemory(window_size=2, summarize_after=3, summary_hook=hook)
        for i in range(7):  # 窗外积压 5 条 ≥ 3，触发归档
            mem.add("user", f"m{i}")
        self.assertIn("钩子摘要", mem.summary())
        self.assertEqual(mem.stats()["archived"], 3)

    def test_default_hook_truncates(self):
        digest = default_summary_hook([{"role": "user", "content": "x" * 100}])
        self.assertTrue(digest.endswith("…"))
        self.assertLess(len(digest), 80)


class TestRetrieval(unittest.TestCase):
    def test_search_chinese(self):
        mem = LanghuanMemory()
        mem.add("user", "明天去杭州出差")
        mem.add("assistant", "好的，已记下杭州行程")
        mem.add("user", "晚饭吃饺子")
        hits = mem.search("杭州")
        self.assertEqual(len(hits), 2)
        self.assertEqual(hits[0]["content"], "明天去杭州出差")

    def test_search_english_case_insensitive(self):
        mem = LanghuanMemory()
        mem.add("user", "deploy the service")
        mem.add("user", "write a poem")
        hits = mem.search("Deploy")
        self.assertEqual(len(hits), 1)

    def test_search_no_hit(self):
        mem = LanghuanMemory()
        mem.add("user", "杭州")
        self.assertEqual(mem.search("不存在词"), [])


class TestPersistence(unittest.TestCase):
    def test_save_load_roundtrip(self):
        mem = LanghuanMemory(window_size=2, summarize_after=2, summary_hook=hook)
        for i in range(6):
            mem.add("user", f"内容{i}")
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "mem.json")
            mem.save(path)
            mem2 = LanghuanMemory.load(path)
        self.assertEqual(mem2.history(), mem.history())
        self.assertEqual(mem2.summary(), mem.summary())
        self.assertEqual(mem2.stats()["archived"], mem.stats()["archived"])
        self.assertEqual(len(mem2.search("不存在的词")), 0)
        self.assertEqual(mem2.search("内容3")[0]["content"], "内容3")

    def test_save_is_atomic(self):
        mem = LanghuanMemory()
        mem.add("user", "hello")
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "mem.json")
            mem.save(path)
            leftovers = [f for f in os.listdir(d) if f.endswith(".tmp")]
            self.assertEqual(leftovers, [])

    def test_load_missing_file_returns_empty(self):
        mem = LanghuanMemory.load("/nonexistent/path/mem.json")
        self.assertEqual(mem.history(), [])


class TestStats(unittest.TestCase):
    def test_stats_shape(self):
        mem = LanghuanMemory(window_size=5)
        mem.add("user", "alpha beta")
        s = mem.stats()
        for key in ("total", "working", "archived", "digests", "tokens"):
            self.assertIn(key, s)
        self.assertEqual(s["total"], 1)
        self.assertEqual(s["working"], 1)


if __name__ == "__main__":
    unittest.main()
