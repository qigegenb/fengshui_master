"""LLM 路径小样本抽查：验证不同输入下 LLM 报告措辞确实随输入变化、不收敛。

用法:
    python backend/scripts/selftest_llm_spot.py [样本数，默认5]

每组输入真实调用一次 LLM（约15-25s/次），打印 headline/score/overview 前80字。
"""

import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

# 加载 .env
env_path = Path(__file__).resolve().parents[1] / ".env"
if env_path.exists():
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

from fengshui.bazi import BaZiEngine
from fengshui.rules import FengshuiEngine
from fengshui.agent import ReportAgent

# 5 组差异明显的输入
SAMPLES = [
    {"birth_time": "1990-05-15 14:30", "is_male": True},
    {"birth_time": "1985-11-02 03:30", "is_male": False},
    {"birth_time": "2000-02-20 23:30", "is_male": True},
    {"birth_time": "1972-08-08 09:30", "is_male": False},
    {"birth_time": "2015-12-25 17:30", "is_male": True},
]


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else len(SAMPLES)
    samples = SAMPLES[:n]

    agent = ReportAgent()
    if not agent.llm_api_key:
        print("LLM_API_KEY 未配置, 无法抽查 LLM 路径")
        return

    print(f"LLM 路径抽查: {len(samples)} 组不同输入 (模型 {os.getenv('LLM_MODEL')})\n")
    headlines = []
    for i, s in enumerate(samples, 1):
        dt = datetime.strptime(s["birth_time"], "%Y-%m-%d %H:%M")
        bazi = BaZiEngine().calculate(s["birth_time"], s["is_male"], 116.4)
        feng = FengshuiEngine().calculate(dt.year, s["is_male"], "南", None)
        feng["structured_data"]["bazi"] = bazi
        rep = agent.generate_report(feng, feng["rules_traced"], "")
        is_llm = "_fallback" not in str(rep.get("_source", "")) and rep.get("summary", {}).get("overview")
        summ = rep.get("summary", {})
        hl = summ.get("headline", "")
        ov = summ.get("overview", "")[:80]
        headlines.append(hl)
        print(f"[{i}] {s['birth_time']} {'男' if s['is_male'] else '女'} "
              f"| score={summ.get('score')} | LLM={'是' if is_llm else '降级'}")
        print(f"    headline: {hl}")
        print(f"    overview: {ov}...")
        print()

    uniq = len(set(headlines))
    print(f"headline 唯一数: {uniq}/{len(headlines)}")
    print("结论:", "措辞随输入变化良好" if uniq == len(headlines) else "存在收敛, 需关注")


if __name__ == "__main__":
    main()
