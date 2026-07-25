"""智能体报告生成层 - ReportAgent。

输入确定性引擎结果 → 输出分段结构化报告 + 追问接口。
依赖 context.py / prompt.py / llm.py 三个子模块。
"""

import json
import os
import time

from .context import load_knowledge_base, build_context
from .prompt import build_report_messages, build_ask_messages
from .llm import call_llm, call_llm_text


class ReportAgent:
    """报告生成智能体。

    输入: 确定性引擎的结构化结果
    输出: 分段结构化报告 JSON + 追问接口
    """

    def __init__(self, llm_api_key: str | None = None, llm_base_url: str | None = None):
        self.llm_api_key = llm_api_key or os.getenv("LLM_API_KEY", "")
        self.llm_base_url = llm_base_url or os.getenv("LLM_BASE_URL", "")
        self.knowledge_base = load_knowledge_base()

    def generate_report(
        self,
        engine_result: dict,
        rules_traced: list[str],
        user_brief: str = "",
    ) -> dict:
        """生成分段结构化报告。

        如果 LLM 不可用, 降级返回确定性引擎的结构化 findings。
        """
        report_id = f"r_{int(time.time())}"

        # 尝试调用 LLM
        if self.llm_api_key:
            try:
                context = build_context(self.knowledge_base, engine_result, rules_traced)
                messages = build_report_messages(context, user_brief)
                llm_response = call_llm(
                    messages,
                    api_key=self.llm_api_key,
                    base_url=self.llm_base_url,
                )
                if llm_response:
                    # 如果 LLM 返回的是原始文本, 包装为简单结构
                    if "_raw_text" in llm_response:
                        raw = llm_response["_raw_text"]
                        return {
                            "report_id": report_id,
                            "summary": {"headline": raw[:100], "score": 70},
                            "cards": [
                                {"type": "text", "title": "报告", "data": {"text": raw}}
                            ],
                            "rules_traced": rules_traced,
                        }
                    llm_response["report_id"] = report_id
                    return llm_response
            except Exception:
                pass  # 降级

        # 降级: 返回确定性引擎的结构化结果
        return self._fallback_report(engine_result, rules_traced, report_id)

    def _fallback_report(self, engine_result: dict, rules_traced: list[str], report_id: str) -> dict:
        """降级报告: 直接从确定性引擎结果生成结构化卡片。"""
        findings = engine_result.get("findings", [])
        structured = engine_result.get("structured_data", {})

        cards = []

        # 八字卡片
        bazi = structured.get("bazi", {})
        if bazi:
            cards.append({"type": "bazi", "title": "命主分析", "data": bazi})

        # 宅命相配卡片
        bazhai = structured.get("bazhai", {})
        if bazhai:
            match = bazhai.get("house_life_match", {})
            cards.append({"type": "house_match", "title": "宅命相配", "data": match})

        # 问题与化解卡片
        issues = [f for f in findings if f.get("category") in ("缺角", "煞气")]
        if issues:
            cards.append({"type": "issues", "title": "问题与化解", "data": issues})

        # 飞星盘卡片
        flying = structured.get("flying_stars", {})
        if flying:
            cards.append({
                "type": "flying_stars",
                "title": f"{flying.get('period', '?')}运飞星盘",
                "data": flying,
            })

        # 综合评分
        auspicious_count = sum(1 for f in findings if f.get("result") == "吉")
        sha_count = sum(1 for f in findings if f.get("category") in ("缺角", "煞气"))
        score = max(30, 80 - sha_count * 5 + auspicious_count * 3)

        headline = self._generate_headline(findings, structured)

        return {
            "report_id": report_id,
            "summary": {"headline": headline, "score": score},
            "cards": cards,
            "rules_traced": rules_traced,
        }

    def _generate_headline(self, findings: list, structured: dict) -> str:
        """生成报告标题。"""
        bazhai = structured.get("bazhai", {})
        life_info = bazhai.get("life_gua_info", {})
        life_gua = life_info.get("gua_name", "")

        match = bazhai.get("house_life_match", {})
        compat = match.get("compatibility", "")

        parts = []
        if life_gua:
            parts.append(f"命卦{life_gua}")
        if compat:
            parts.append(f"宅命{compat}")
        sha_count = sum(1 for f in findings if f.get("category") in ("缺角", "煞气"))
        if sha_count > 0:
            parts.append(f"发现{sha_count}处问题需化解")
        else:
            parts.append("格局方正，无明显煞气")

        return "，".join(parts)

    def ask(self, report_context: dict, question: str) -> dict:
        """追问接口: 带原始报告上下文继续作答。"""
        report_id = report_context.get("report_id", "r_unknown")

        if self.llm_api_key:
            try:
                context_json = json.dumps(report_context, ensure_ascii=False)
                messages = build_ask_messages(context_json, question)
                answer = call_llm_text(
                    messages,
                    api_key=self.llm_api_key,
                    base_url=self.llm_base_url,
                )
                if answer:
                    return {"report_id": report_id, "answer": answer}
            except Exception:
                pass

        # 降级: 简单提示
        return {
            "report_id": report_id,
            "answer": (
                f"根据您的风水报告分析，关于「{question}」，"
                f"建议参考报告中的问题与化解卡片。"
                f"如需详细方案，请联系专业风水师实地勘察。"
                f"相关规则编号见报告rules_traced。"
            ),
        }
