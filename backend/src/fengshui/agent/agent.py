"""智能体报告生成层 - ReportAgent。

输入确定性引擎结果 → 输出分段结构化报告 + 追问接口。
依赖 context.py / prompt.py / llm.py 三个子模块。
"""

import json
import os
import time

from .context import load_knowledge_base, build_context
from .prompt import build_report_messages, build_ask_messages, build_marriage_messages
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
        tier: str = "pro",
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
                    tier=tier,
                )
                if llm_response:
                    # 解析成功的结构化 JSON 才直接采用
                    if "_raw_text" not in llm_response:
                        llm_response["report_id"] = report_id
                        return llm_response
                    # LLM 返回了无法解析的原始文本: 不向用户展示原文(避免满屏 JSON 串),
                    # 降级到下方确定性引擎报告
            except Exception:
                pass  # 降级

        # 降级: 返回确定性引擎的结构化结果
        return self._fallback_report(engine_result, rules_traced, report_id)

    def _fallback_report(self, engine_result: dict, rules_traced: list[str], report_id: str) -> dict:
        """降级报告: 直接从确定性引擎结果生成结构化卡片。"""
        findings = engine_result.get("findings", [])
        structured = engine_result.get("structured_data", {})

        cards = []

        # 八字卡片：用中文大白话格式化，避免把后端原始字段直接展示给用户
        bazi = structured.get("bazi", {})
        if bazi:
            four = bazi.get("four_pillars", {})
            wuxing_count = bazi.get("wuxing_count", {}) or {}
            favor = bazi.get("favorable_elements", []) or []
            favor_unique: list = []
            for el in favor:
                if el and el not in favor_unique:
                    favor_unique.append(el)
            bazi_card: dict = {
                "日主": bazi.get("day_master_name", ""),
                "四柱": " ".join([four.get("year", ""), four.get("month", ""), four.get("day", ""), four.get("hour", "")]).strip(),
                "身强弱": bazi.get("strength", ""),
                "喜用神": "、".join(favor_unique),
            }
            if wuxing_count:
                bazi_card["五行分布"] = "；".join(f"{k}：{v:.1f}" for k, v in wuxing_count.items())
            cards.append({"type": "bazi", "title": "命主分析", "data": bazi_card})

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

        # 综合评分: 在原有煞气/吉项基础上, 引入五行平衡度与日主旺衰,
        # 使不同八字的分数合理变化(仍是输入的确定性函数, 不随机)。
        auspicious_count = sum(1 for f in findings if f.get("result") == "吉")
        sha_count = sum(1 for f in findings if f.get("category") in ("缺角", "煞气"))
        bazi = structured.get("bazi", {})
        wuxing = bazi.get("wuxing_count", {}) or {}
        strength = bazi.get("strength", "")
        if wuxing:
            vals = [float(v) for v in wuxing.values()]
            imbalance = max(vals) - min(vals)  # 0~4.5+, 越大越偏枯
        else:
            imbalance = 2.0
        balance_score = max(0.0, 10.0 - imbalance * 2.0)  # 0~10, 越平衡越高
        strength_adj = 2 if strength == "中和" else 0
        score = max(30, min(95, int(round(
            70 - sha_count * 5 + auspicious_count * 3 + balance_score + strength_adj
        ))))

        headline = self._generate_headline(findings, structured)

        return {
            "report_id": report_id,
            "summary": {"headline": headline, "score": score},
            "cards": cards,
            "rules_traced": rules_traced,
        }

    def _generate_headline(self, findings: list, structured: dict) -> str:
        """生成报告标题: 嵌入日主/喜用神/命卦等输入特异信息, 避免不同盘口雷同。"""
        bazi = structured.get("bazi", {})
        day_master_name = bazi.get("day_master_name", "")
        favorable = bazi.get("favorable_elements", []) or []
        fav_unique: list = []
        for el in favorable:
            if el and el not in fav_unique:
                fav_unique.append(el)

        bazhai = structured.get("bazhai", {})
        life_info = bazhai.get("life_gua_info", {})
        life_gua = life_info.get("gua_name", "")

        match = bazhai.get("house_life_match", {})
        compat = match.get("compatibility", "")

        # 最旺/最弱五行 (大白话嵌入标题, 进一步提高不同盘口的区分度)
        wuxing = bazi.get("wuxing_count", {}) or {}
        strongest_el = weakest_el = ""
        if wuxing:
            ordered = sorted(wuxing.items(), key=lambda kv: -float(kv[1]))
            strongest_el = ordered[0][0]
            weakest_el = ordered[-1][0]

        parts = []
        if day_master_name:
            parts.append(f"{day_master_name}日主")
        if life_gua:
            parts.append(f"命卦{life_gua}")
        if fav_unique:
            parts.append("喜" + "、".join(fav_unique))
        if strongest_el and weakest_el and strongest_el != weakest_el:
            parts.append(f"{strongest_el}气最旺、{weakest_el}气偏弱")
        if compat:
            parts.append(f"宅命{compat}")
        sha_count = sum(1 for f in findings if f.get("category") in ("缺角", "煞气"))
        if sha_count > 0:
            parts.append(f"发现{sha_count}处问题需化解")
        else:
            parts.append("格局方正，无明显煞气")

        return "，".join(parts)

    def polish_marriage(self, engine_result: dict, tier: str = "pro") -> dict:
        """LLM 润色姻缘时机结果。

        无 Key / 调用失败 / 返回不可解析时, 降级返回引擎自带的规则兜底文案。
        只覆盖大白话字段(natal_reading/summary/advice/year_comments), 结构化数据不动。
        """
        fallback = {
            k: engine_result.get(k)
            for k in ("natal_reading", "summary", "advice", "year_comments")
        }
        if not self.llm_api_key:
            return fallback
        try:
            messages = build_marriage_messages(engine_result)
            resp = call_llm(
                messages,
                api_key=self.llm_api_key,
                base_url=self.llm_base_url,
                tier=tier,
            )
            if resp and "_raw_text" not in resp:
                return {**fallback, **{k: resp[k] for k in fallback if resp.get(k)}}
        except Exception:
            pass
        return fallback

    def ask(self, report_context: dict, question: str, tier: str = "pro") -> dict:
        report_id = report_context.get("report_id", "r_unknown")

        if self.llm_api_key:
            try:
                context_json = json.dumps(report_context, ensure_ascii=False)
                messages = build_ask_messages(context_json, question)
                answer = call_llm_text(
                    messages,
                    api_key=self.llm_api_key,
                    base_url=self.llm_base_url,
                    tier=tier,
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
                f"建议参考报告中的问题与化解方案。"
                f"如需详细方案，请联系专业风水师实地勘察。"
            ),
        }
