"""风水规则引擎顶层。

组合八宅+玄空+煞气子引擎, 输出结构化吉凶清单。
"""

from .bazhai import calculate as bazhai_calculate
from .xuankong import full_chart, annual_flying_star
from .shengsha import detect_all_shengsha, check_missing_corner


class FengshuiEngine:
    """风水规则引擎 (确定性)。

    只输出结构化的吉凶条目 + 规则出处, 不做自然语言渲染。
    """

    def calculate(
        self,
        birth_year: int,
        is_male: bool,
        door_direction: str,
        floor_plan_data: dict | None = None,
        mountain: str = "子",
        facing: str = "午",
    ) -> dict:
        """综合风水计算。

        Args:
            birth_year: 出年 (用于命卦)
            is_male: 是否男命
            door_direction: 大门朝向 (如 "南")
            floor_plan_data: 户型图识别结果 (可选)
            mountain: 坐山 (二十四山)
            facing: 朝向 (二十四山)
        """
        findings = []
        rules_traced = []

        # 八宅
        bazhai_result = bazhai_calculate(birth_year, is_male, door_direction)
        match = bazhai_result["house_life_match"]
        findings.append({
            "category": "宅命相配",
            "result": match["compatibility"],
            "detail": f"{match['life_gua']}命配{match['house_gua']}宅，{match['compatibility_detail']}",
            "rule": "BAZHAI-PM-005",
        })
        rules_traced.extend(match.get("rules_applied", []))

        # 玄空飞星
        xuankong_result = full_chart(birth_year, mountain, facing)
        findings.append({
            "category": "飞星",
            "result": f"{xuankong_result['period']}运盘",
            "detail": f"{xuankong_result['yuan']} {xuankong_result['period']}运",
            "rule": "XUANKONG-PN-009",
        })
        rules_traced.extend(xuankong_result.get("rules_applied", []))

        # 流年飞星
        current_year = 2024
        annual_stars = annual_flying_star(current_year)

        # 煞气 + 缺角 (需要户型图数据)
        if floor_plan_data:
            # 缺角
            eight_palaces = floor_plan_data.get("eight_palaces", {})
            for palace_name, palace_data in eight_palaces.items():
                missing_ratio = palace_data.get("missing_ratio", 0)
                if missing_ratio > 0:
                    mc = check_missing_corner(palace_name, missing_ratio)
                    if mc:
                        findings.append(mc)
                        rules_traced.append(mc["rule"])

            # 煞气
            sha_findings = detect_all_shengsha(floor_plan_data)
            for sf in sha_findings:
                findings.append(sf)
                rules_traced.append(sf["rule"])

        return {
            "findings": findings,
            "structured_data": {
                "bazhai": bazhai_result,
                "flying_stars": xuankong_result,
                "annual_stars": annual_stars,
                "floor_plan": floor_plan_data or {},
            },
            "rules_traced": list(set(rules_traced)),
        }
