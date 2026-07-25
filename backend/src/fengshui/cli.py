"""CLI 入口 (Typer)。

本地验证用: 八字/户型/报告/原始报告。
"""

import json
import sys
import typer
from typing import Optional

app = typer.Typer(help="风水算命核心引擎 CLI")


@app.command()
def bazi(
    born: str = typer.Option(..., "--born", "-b", help="出生时间 YYYY-MM-DD HH:MM"),
    male: bool = typer.Option(True, "--male/--female", help="性别"),
    longitude: float = typer.Option(116.4, "--lon", help="经度"),
):
    """八字盘计算。"""
    from fengshui.bazi import BaZiEngine

    engine = BaZiEngine()
    result = engine.calculate(born, male, longitude)
    typer.echo(json.dumps(result, ensure_ascii=False, indent=2))


@app.command()
def floor_plan(
    image: str = typer.Option(..., "--image", "-i", help="户型图路径"),
    door_direction: str = typer.Option("南", "--door", "-d", help="大门朝向"),
):
    """户型图识别。"""
    from fengshui.floor_plan import FloorPlanRecognizer

    recognizer = FloorPlanRecognizer()
    result = recognizer.recognize(image, door_direction)
    # 去除numpy数组字段
    clean = {k: v for k, v in result.items() if k != "walls"}
    typer.echo(json.dumps(clean, ensure_ascii=False, indent=2, default=str))


@app.command()
def report(
    born: str = typer.Option(..., "--born", "-b", help="出生时间"),
    male: bool = typer.Option(True, "--male/--female"),
    door: str = typer.Option("南", "--door", help="大门朝向"),
    image: Optional[str] = typer.Option(None, "--image", "-i", help="户型图路径"),
    brief: str = typer.Option("", "--brief", help="用户简述"),
):
    """完整报告 (确定性引擎+智能体)。"""
    from fengshui.bazi import BaZiEngine
    from fengshui.rules import FengshuiEngine
    from fengshui.agent import ReportAgent
    from datetime import datetime

    dt = datetime.strptime(born, "%Y-%m-%d %H:%M")
    birth_year = dt.year

    bazi_engine = BaZiEngine()
    bazi_result = bazi_engine.calculate(born, male)

    floor_plan_data = None
    if image:
        from fengshui.floor_plan import FloorPlanRecognizer
        recognizer = FloorPlanRecognizer()
        floor_plan_data = recognizer.recognize(image, door)

    feng_engine = FengshuiEngine()
    feng_result = feng_engine.calculate(birth_year, male, door, floor_plan_data)
    feng_result["structured_data"]["bazi"] = bazi_result

    agent = ReportAgent()
    report = agent.generate_report(feng_result, feng_result["rules_traced"], brief)

    typer.echo(json.dumps(report, ensure_ascii=False, indent=2, default=str))


@app.command(name="report-raw")
def report_raw(
    born: str = typer.Option(..., "--born", "-b", help="出生时间"),
    male: bool = typer.Option(True, "--male/--female"),
    door: str = typer.Option("南", "--door", help="大门朝向"),
    image: Optional[str] = typer.Option(None, "--image", "-i", help="户型图路径"),
):
    """原始报告 (只跑确定性引擎, 不调 LLM)。"""
    from fengshui.bazi import BaZiEngine
    from fengshui.rules import FengshuiEngine
    from datetime import datetime

    dt = datetime.strptime(born, "%Y-%m-%d %H:%M")
    birth_year = dt.year

    bazi_engine = BaZiEngine()
    bazi_result = bazi_engine.calculate(born, male)

    floor_plan_data = None
    if image:
        from fengshui.floor_plan import FloorPlanRecognizer
        recognizer = FloorPlanRecognizer()
        floor_plan_data = recognizer.recognize(image, door)

    feng_engine = FengshuiEngine()
    feng_result = feng_engine.calculate(birth_year, male, door, floor_plan_data)
    feng_result["structured_data"]["bazi"] = bazi_result

    typer.echo(json.dumps(feng_result, ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    app()
