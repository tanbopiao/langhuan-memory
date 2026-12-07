"""琅嬛 · 分层记忆 langhuan-memory

智能体会话的分层记忆标准库：案头常卷（工作记忆窗）→ 书库全藏（会话史）
→ 提要钩玄（语义摘要）→ 书目索引（检索取阅）。纯 Python 标准库，零依赖。
"""

from __future__ import annotations

import json
import os
import re
import tempfile
from collections import Counter
from typing import Callable, Dict, Iterable, List, Optional

Message = Dict[str, object]

# 摘要钩子签名：把一批消息压缩成一段提要文字
SummaryHook = Callable[[List[Message]], str]

_WORD_RE = re.compile(r"[a-z0-9]+")


def _tokens(text: str) -> List[str]:
    """检索分词：拉丁文取小写词，CJK 取二元组（纯标准库，不引分词依赖）。"""
    lower = text.lower()
    tokens = _WORD_RE.findall(lower)
    cjk = re.findall(r"[\u4e00-\u9fff]", lower)
    tokens.extend(f"{cjk[i]}{cjk[i + 1]}" for i in range(len(cjk) - 1))
    return tokens


def default_summary_hook(messages: List[Message]) -> str:
    """默认提要：机械压缩（截断拼接），不做语义改写。"""
    parts = []
    for m in messages:
        role = str(m.get("role", "?"))
        content = str(m.get("content", ""))
        parts.append(f"{role}: {content[:60]}{'…' if len(content) > 60 else ''}")
    return "；".join(parts)


class LanghuanMemory:
    """四层会话记忆。

    - 案头常卷（L0 工作记忆窗）：最近 ``window_size`` 条消息，随时可取。
    - 书库全藏（L1 会话史）：全部消息，永不丢弃，落盘可审计。
    - 提要钩玄（L2 语义摘要）：窗外的积压消息超过 ``summarize_after`` 条时，
      经摘要钩子压缩为提要，积压消息归档（史册仍留全藏）。
    - 书目索引（L3 检索）：对全藏建词频倒排，按需取阅。
    """

    def __init__(
        self,
        window_size: int = 10,
        summarize_after: int = 50,
        summary_hook: Optional[SummaryHook] = None,
    ) -> None:
        if window_size < 1:
            raise ValueError("window_size 必须 ≥ 1")
        if summarize_after < 1:
            raise ValueError("summarize_after 必须 ≥ 1")
        self.window_size = window_size
        self.summarize_after = summarize_after
        self.summary_hook: SummaryHook = summary_hook or default_summary_hook
        self._messages: List[Message] = []      # L1 全藏
        self._archived = 0                      # 已归档条数（前缀）
        self._digests: List[str] = []           # L2 提要
        self._index: Counter = Counter()        # L3 倒排：token -> 出现次数

    # ---------- 写入 ----------

    def add(self, role: str, content: str, **meta: object) -> Message:
        """新增一条消息；窗外积压超阈值时自动提要归档。"""
        msg: Message = {"role": role, "content": content}
        if meta:
            msg["meta"] = meta
        self._messages.append(msg)
        for tok in _tokens(content):
            self._index[tok] += 1
        self._maybe_summarize()
        return msg

    def _maybe_summarize(self) -> None:
        pending = len(self._messages) - self._archived - self.window_size
        if pending < self.summarize_after:
            return
        batch = self._messages[self._archived : self._archived + pending]
        digest = self.summary_hook(batch)
        if digest:
            self._digests.append(digest)
        self._archived += len(batch)

    # ---------- 读取 ----------

    def working(self) -> List[Message]:
        """L0 案头常卷：最近 window_size 条。"""
        return self._messages[-self.window_size :]

    def history(self) -> List[Message]:
        """L1 书库全藏：全部消息（含已归档）。"""
        return list(self._messages)

    def summary(self) -> str:
        """L2 提要钩玄：历次摘要拼接。"""
        return "\n".join(self._digests)

    def search(self, query: str, limit: int = 5) -> List[Message]:
        """L3 按需取阅：按 token 命中度倒序返回最相关的消息。"""
        qtokens = set(t for t in _tokens(query) if t in self._index)
        if not qtokens:
            return []
        scored: List[tuple] = []
        for m in self._messages:
            content = str(m.get("content", ""))
            hit = len(set(_tokens(content)) & qtokens)
            if hit > 0:
                scored.append((hit, m))
        scored.sort(key=lambda pair: -pair[0])
        return [m for _, m in scored[:limit]]

    def stats(self) -> Dict[str, int]:
        """分层清册：各层条数一目了然。"""
        return {
            "total": len(self._messages),
            "working": min(len(self._messages), self.window_size),
            "archived": self._archived,
            "digests": len(self._digests),
            "tokens": len(self._index),
        }

    # ---------- 落盘 ----------

    def save(self, path: str) -> None:
        """原子落盘（临时文件＋rename），人工可读 JSON。"""
        payload = {
            "version": 1,
            "window_size": self.window_size,
            "summarize_after": self.summarize_after,
            "messages": self._messages,
            "archived": self._archived,
            "digests": self._digests,
        }
        directory = os.path.dirname(os.path.abspath(path)) or "."
        fd, tmp = tempfile.mkstemp(dir=directory, suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=1)
            os.replace(tmp, path)
        except BaseException:
            if os.path.exists(tmp):
                os.unlink(tmp)
            raise

    @classmethod
    def load(cls, path: str, summary_hook: Optional[SummaryHook] = None) -> "LanghuanMemory":
        """从落盘文件重建记忆；文件不存在时返回空记忆。"""
        if not os.path.exists(path):
            return cls(summary_hook=summary_hook)
        with open(path, "r", encoding="utf-8") as f:
            payload = json.load(f)
        mem = cls(
            window_size=payload.get("window_size", 10),
            summarize_after=payload.get("summarize_after", 50),
            summary_hook=summary_hook,
        )
        mem._messages = payload.get("messages", [])
        mem._archived = payload.get("archived", 0)
        mem._digests = payload.get("digests", [])
        for m in mem._messages:
            for tok in _tokens(str(m.get("content", ""))):
                mem._index[tok] += 1
        return mem
