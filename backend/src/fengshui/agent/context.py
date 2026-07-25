"""RAG 上下文组装。

组装确定性引擎结构化结果 + 相关知识库规则原文（按 rule 编号检索）。
"""

import json
from pathlib import Path


def load_knowledge_base() -> dict[str, str]:
    """加载知识库 Markdown 文件，返回 {相对路径: 内容} 字典。"""
    kb: dict[str, str] = {}
    kb_root = Path(__file__).parent.parent.parent.parent / "knowledge"
    if not kb_root.exists():
        return kb
    for md in kb_root.rglob("*.md"):
        if md.name == "INDEX.md":
            continue
        rel_path = str(md.relative_to(kb_root))
        try:
            kb[rel_path] = md.read_text(encoding="utf-8")
        except Exception:
            pass
    return kb


def find_rule_in_kb(kb: dict[str, str], rule_id: str) -> str | None:
    """在知识库中查找指定规则编号的原文段落。"""
    for _path, content in kb.items():
        if rule_id in content:
            idx = content.find(rule_id)
            start = max(0, content.rfind("\n## ", 0, idx))
            if start == -1:
                start = max(0, content.rfind("\n", 0, idx))
            end = content.find("\n## ", idx + 1)
            if end == -1:
                end = idx + 500
            return content[start:end].strip()
    return None


def build_context(
    kb: dict[str, str],
    engine_result: dict,
    rules_traced: list[str],
) -> str:
    """组装 RAG 上下文: 确定性引擎结果 + 相关知识库规则。"""
    context_parts = [
        "## 确定性引擎计算结果",
        json.dumps(engine_result, ensure_ascii=False, indent=2),
    ]

    context_parts.append("\n## 相关知识库规则")
    for rule_id in rules_traced[:10]:
        relevant = find_rule_in_kb(kb, rule_id)
        if relevant:
            context_parts.append(f"### {rule_id}\n{relevant}")

    return "\n".join(context_parts)
