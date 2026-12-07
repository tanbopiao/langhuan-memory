# langhuan-memory (琅嬛)

[中文](README.md) | English

A layered-memory standard library for agent sessions: desk scrolls (working-memory window) → the full library (session history) → distilled digests (semantic summaries) → the catalog index (retrieval). Pure Python standard library, zero dependencies.

Langhuan is the legendary celestial library where all classics are shelved by collection and retrieved on demand. Session memory works the same way — frequently read scrolls stay on the desk, the full collection is shelved without losing a page, backlogged volumes are distilled into digests, and retrieval runs through the catalog index.

## Concept mapping

| Langhuan element | Layered-memory mechanism |
|----------|--------------|
| Desk scrolls | L0 working-memory window: the most recent N messages are instantly available; the window rolls |
| Full library | L1 session history: every message is retained permanently and written to disk for auditability |
| Distilled digests | L2 semantic summary: backlog beyond a threshold is automatically compressed into digests via a hook; originals are archived |
| Catalog index | L3 retrieval: an inverted term-frequency index over the full collection (CJK bigrams + Latin words), retrieved on demand |
| Book restorer | Pluggable summary hook: mechanical compression by default; semantic compression is injected by the caller |

## Quick start

```python
from langhuan_memory import LanghuanMemory

mem = LanghuanMemory(window_size=10, summarize_after=50)
mem.add("user", "Trip to Hangzhou next week")
mem.add("assistant", "Noted")

mem.working()            # L0: the most recent 10 messages
mem.history()            # L1: the full collection
mem.summary()            # L2: digests so far
mem.search("Hangzhou")        # L3: retrieve on demand

mem.save("/var/lib/agent/session.json")   # Atomic persistence (temp file + rename)
mem2 = LanghuanMemory.load("/var/lib/agent/session.json")
```

- `stats()`: a layered inventory (total / working / archived / digests / tokens).
- Summary hook: `LanghuanMemory(summary_hook=your_fn)`, where `your_fn(list[dict]) -> str`.
- Persistence is human-readable JSON; `load` returns an empty memory when the file is missing, without raising.

## Honest boundaries

- The default summary hook performs mechanical compression only (truncation and concatenation), not semantic summarization — inject your own hook for semantic compression.
- Retrieval is a term-frequency inverted index (ranked by hit score), not vector semantic search; paraphrases will not match.
- Designed as a single-session, in-memory structure; no cross-session sharing or multi-writer coordination.

## Expected integration points

- Agent exercise session memory: exercises leave traces via `add`, feed immediate context through `working`, and revisit past conversations via `search`.
- Session-history pipelines that need durable traces and lookback: the persisted JSON is auditable.

Integration probation: an integration is considered live once the caller wires up the `add / working / search` interfaces and retains call records; if no calls are observed within one week of onboarding a follow-up is due, and after two weeks without calls the integration is marked for downgrade.

## Provenance and attribution

Layered agent memory (working memory / session history / semantic summary / retrieval augmentation) is a shared engineering current of 2025–2026, visible in
the Mastra four-layer memory system (v1.0, 2026-01), claude-mem (cross-session persistent memory),
Mem-∞ (arXiv:2612.05129, 2026-12-03, test-time evolving memory),
E2Mem (arXiv:2612.05645, 2026-12-03, semantic-boundary segmented memory evolution), and
BRIDGE (arXiv:2611.22179, NeurIPS 2026 — a minimal RAG memory reaching SOTA, a hint that layered complexity should stay restrained), among others.
This repository is an independent general-purpose standard-library implementation with no affiliation to the projects above (retrieved 2026-12-07).

## Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">
  🌐 <a href="https://www.huodouai.com">火斗云智 AIOS · 官网</a> ｜
  🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope</a> ｜
  🧭 <a href="https://github.com/tanbopiao#从这里开始--start-here">更多作品 · 门面导航</a>
</p>

<p align="center"><sub>Portal links auto-appended · 只增不覆盖 · Powered by YUANSHU</sub></p>
<!-- PORTAL:END -->
