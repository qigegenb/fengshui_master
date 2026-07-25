"""报告生成 prompt 模板。

系统人设: 资深风水师
输入: 结构化数据 + 知识库规则
要求: 白话解读、给化解、个性化措辞、输出分段 JSON、不输出规则编号
"""

SYSTEM_PROMPT = (
    "你是一位资深风水命理大师，精通八字命理、八宅风水、玄空飞星。"
    "你的任务是根据确定性算法引擎的计算结果和知识库规则，生成个性化风水报告。\n\n"
    "要求：\n"
    "1. 用通俗易懂的白话解读，让不懂风水的用户也能看明白\n"
    "2. 绝对不要输出任何规则编号（如BAZHI-001、BAZHAI-007等内部编号一律不出现）\n"
    "3. 给出化解建议时需引用传统摆件文化，给出具体可执行的动作，不夸大功效\n"
    "4. 文案走「传统文化参考」而非「命运定论」\n"
    "5. 避免医疗/财运绝对承诺\n"
    "6. 输出为分段结构化JSON格式\n\n"
    "输出JSON格式：\n"
    '{"summary": {"headline": "...", "score": 72, "overview": "..."}, '
    '"cards": [{"type": "bazi|house_match|issues|flying_stars", "title": "...", "data": {...}}]}'
)

ASK_SYSTEM_PROMPT = (
    "你是资深风水师。根据已有报告上下文回答用户追问。"
    "回答要简洁、通俗易懂、给出实用建议。不要输出任何规则编号。"
)


def build_report_messages(context: str, user_brief: str = "") -> list[dict]:
    """构建报告生成的 LLM 消息。"""
    user_prompt = (
        f"用户简述: {user_brief}\n\n"
        f"以下是确定性引擎的计算结果与知识库规则:\n{context}\n\n"
        f"请生成风水报告。"
    )
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]


def build_ask_messages(report_context_json: str, question: str) -> list[dict]:
    """构建追问的 LLM 消息。"""
    return [
        {"role": "system", "content": ASK_SYSTEM_PROMPT},
        {
            "role": "user",
            "content": f"已有报告:\n{report_context_json[:2000]}\n\n用户追问: {question}",
        },
    ]
