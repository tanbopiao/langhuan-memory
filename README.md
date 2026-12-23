# 琅嬛 · 分层记忆 langhuan-memory

[中文](README.md) | English

> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
智能体会话的分层记忆标准库：案头常卷（工作记忆窗）→ 书库全藏（会话史）→ 提要钩玄（语义摘要）→ 书目索引（检索取阅）。纯 Python 标准库，零依赖。

琅嬛福地，天帝藏书之所：典籍分库藏放，按需取阅。会话记忆同理——窗内常翻的留在案头，全藏入库不丢一页，积压的旧卷钩玄成提要，取阅靠书目索引。

## 道统映射

| 琅嬛要素 | 分层记忆机制 |
|----------|--------------|
| 案头常卷 | L0 工作记忆窗：最近 N 条消息随时可取，窗口滚动 |
| 书库全藏 | L1 会话史：全部消息永久留存，落盘可审计 |
| 提要钩玄 | L2 语义摘要：窗外积压超阈值自动经钩子压缩为提要，原卷归档 |
| 书目索引 | L3 检索：全藏建词频倒排（CJK 二元组＋拉丁词），按需取阅 |
| 修书匠 | 摘要钩子可插拔：默认机械压缩，语义压缩由调用方注入 |

## 快速上手

```python
from langhuan_memory import LanghuanMemory

mem = LanghuanMemory(window_size=10, summarize_after=50)
mem.add("user", "下周去杭州出差")
mem.add("assistant", "好的，已记下")

mem.working()            # L0：最近 10 条
mem.history()            # L1：全藏
mem.summary()            # L2：历次提要
mem.search("杭州")        # L3：按需取阅

mem.save("/var/lib/agent/session.json")   # 原子落盘（临时文件＋rename）
mem2 = LanghuanMemory.load("/var/lib/agent/session.json")
```

- `stats()`：分层清册（total / working / archived / digests / tokens）。
- 摘要钩子：`LanghuanMemory(summary_hook=your_fn)`，`your_fn(list[dict]) -> str`。
- 落盘为人工可读 JSON；文件缺失时 `load` 返回空记忆，不抛错。

## 诚实的边界

- 默认摘要钩子只做机械压缩（截断拼接），不做语义摘要——语义压缩请注入自己的钩子。
- 检索为词频倒排（命中度排序），不是向量语义检索；同义改写查不到。
- 单会话内存态设计，不做跨会话共享与多写者协调。

## 预期集成点（体系内）

- 智能体演习会话记忆：演习过程以 `add` 留痕、`working` 供即时上下文、`search` 回查旧对话。
- 会话历史类产线的留痕与回查：落盘 JSON 可审计。

验活方式：调用方接入 `add / working / search` 三接口并留存调用记录；入列满一周无调用回访、两周无调用降级标注（集成点前置规则）。

## 机制出处与归属声明

智能体分层记忆（工作记忆／会话历史／语义摘要／检索增强）是 2025–2026 年的公共工程思潮，可见于
Mastra 四层记忆体系（v1.0，2026-01）、claude-mem（跨会话持久记忆）、
Mem-∞（arXiv:2612.05129，2026-12-03，测试时演化记忆）、
E2Mem（arXiv:2612.05645，2026-12-03，语义边界分段记忆演化）、
BRIDGE（arXiv:2611.22179，NeurIPS 2026——极简 RAG 记忆即达 SOTA，提示分层复杂度应克制）等。
本仓库为独立的通用标准库实现，与上述项目无从属关系（2026-12-07 检索）。

## 测试

```bash
python -m unittest discover -s tests -v
```

## 许可

MIT

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">
  🌐 <a href="https://www.huodouai.com">火斗云智AIOS · 官网</a> ｜
  🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope</a> ｜
  🧭 <a href="https://github.com/tanbopiao#从这里开始--start-here">更多作品 · 门面导航</a>
</p>

<p align="center"><sub>Portal links auto-appended · 只增不覆盖 · Powered by 火斗云智AIOS</sub></p>
<!-- PORTAL:END -->


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is langhuan-memory?**
琅嬛 · 分层记忆 langhuan-memory (langhuan-memory) — 智能体会话的分层记忆标准库：案头常卷（工作记忆窗）→ 书库全藏（会话史）→ 提要钩玄（语义摘要）→ 书目索引（检索取阅）。纯 Python 标准库，零依赖。. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.

## Agent 一键接入

```bash
# 安装与使用见 README 快速开始节
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)
