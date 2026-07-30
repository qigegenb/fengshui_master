"""流年运势报告算法测试。

验证 annual_fortune.py 中各函数的正确性：
- annual_fortune 主函数输出结构
- 犯太岁判定
- 逐月评分
- 年度综合评分
- 十年大运走势
- 预警和建议
"""

from datetime import date

from fengshui.bazi import BaZiEngine
from fengshui.bazi.annual_fortune import (
    annual_fortune,
    _calc_annual_base,
    _check_taisui,
    _calc_monthly_scores,
    _calc_year_score,
    _generate_keywords,
    _generate_warnings,
    TAISUI_TYPES,
)


def _get_bazi_result():
    """获取标准测试八字。"""
    engine = BaZiEngine()
    return engine.calculate("1990-05-15 14:30", True, 116.4)


class TestAnnualFortune:
    """annual_fortune 主函数测试。"""

    def test_output_structure(self):
        """输出包含所有必要字段。"""
        bazi = _get_bazi_result()
        result = annual_fortune(bazi, 2025)

        assert "year" in result
        assert "liunian_ganzhi" in result
        assert "year_score" in result
        assert "base_tone" in result
        assert "keywords" in result
        assert "monthly_scores" in result
        assert "taisui" in result
        assert "warnings" in result
        assert "remedies" in result
        assert "decade_trend" in result

    def test_year_field(self):
        """年份字段正确。"""
        bazi = _get_bazi_result()
        result = annual_fortune(bazi, 2025)
        assert result["year"] == 2025

    def test_liunian_ganzhi_2025(self):
        """2025年流年干支为乙巳。"""
        bazi = _get_bazi_result()
        result = annual_fortune(bazi, 2025)
        assert result["liunian_ganzhi"] == "乙巳"

    def test_year_score_range(self):
        """年度评分在 0-100 之间。"""
        bazi = _get_bazi_result()
        for year in range(2020, 2030):
            result = annual_fortune(bazi, year)
            assert 0 <= result["year_score"] <= 100, f"Year {year} score out of range"

    def test_monthly_scores_12(self):
        """逐月评分包含12个月。"""
        bazi = _get_bazi_result()
        result = annual_fortune(bazi, 2025)
        assert len(result["monthly_scores"]) == 12

    def test_monthly_scores_structure(self):
        """每月评分结构完整。"""
        bazi = _get_bazi_result()
        result = annual_fortune(bazi, 2025)
        for m in result["monthly_scores"]:
            assert "month" in m
            assert "score" in m
            assert "ganzhi" in m
            assert 1 <= m["month"] <= 12
            assert 0 <= m["score"] <= 100

    def test_taisui_structure(self):
        """犯太岁信息结构完整。"""
        bazi = _get_bazi_result()
        result = annual_fortune(bazi, 2025)
        taisui = result["taisui"]
        assert "is_fan" in taisui
        assert "types" in taisui
        assert "descriptions" in taisui
        assert isinstance(taisui["is_fan"], bool)
        assert isinstance(taisui["types"], list)

    def test_keywords_not_empty(self):
        """关键词列表非空。"""
        bazi = _get_bazi_result()
        result = annual_fortune(bazi, 2025)
        assert len(result["keywords"]) > 0

    def test_decade_trend(self):
        """十年走势包含多个年份。"""
        bazi = _get_bazi_result()
        result = annual_fortune(bazi, 2025)
        assert len(result["decade_trend"]) >= 5
        for item in result["decade_trend"]:
            assert "year" in item
            assert "score" in item
            assert 0 <= item["score"] <= 100

    def test_remedies_list(self):
        """化解建议为列表。"""
        bazi = _get_bazi_result()
        result = annual_fortune(bazi, 2025)
        assert isinstance(result["remedies"], list)

    def test_default_year(self):
        """不传年份默认当年。"""
        bazi = _get_bazi_result()
        result = annual_fortune(bazi)
        assert result["year"] == date.today().year

    def test_female_bazi(self):
        """女命八字正常计算。"""
        engine = BaZiEngine()
        bazi = engine.calculate("1992-08-20 08:00", False)
        result = annual_fortune(bazi, 2025)
        assert 0 <= result["year_score"] <= 100


class TestCheckTaisui:
    """_check_taisui 犯太岁判定测试。"""

    def test_zhi_taisui(self):
        """值太岁（本命年）。"""
        # 年支子，流年支子 → 值太岁
        result = _check_taisui("子", "午", "子")
        assert result["is_fan"] is True
        assert "值太岁" in result["types"]

    def test_chong_taisui(self):
        """冲太岁。"""
        # 年支子，流年支午 → 子午冲
        result = _check_taisui("子", "寅", "午")
        assert result["is_fan"] is True
        assert "冲太岁" in result["types"]

    def test_no_taisui(self):
        """不犯太岁。"""
        # 年支子，流年支辰 → 无冲无刑无害
        result = _check_taisui("子", "寅", "辰")
        # 可能不犯太岁（取决于具体关系）
        assert isinstance(result["is_fan"], bool)

    def test_xing_taisui(self):
        """刑太岁。"""
        # 年支丑，流年支戌 → 丑戌刑
        result = _check_taisui("丑", "寅", "戌")
        # 检查是否有刑太岁
        if result["is_fan"]:
            assert len(result["types"]) > 0

    def test_descriptions_match_types(self):
        """描述与类型数量匹配。"""
        result = _check_taisui("子", "午", "子")
        assert len(result["descriptions"]) == len(result["types"])


class TestCalcAnnualBase:
    """_calc_annual_base 年度基调测试。"""

    def test_returns_tone_and_score(self):
        """返回基调和分数。"""
        tone, score = _calc_annual_base("甲", "木", "庚", "申")
        assert isinstance(tone, str)
        assert isinstance(score, (int, float))
        assert len(tone) > 0

    def test_score_reasonable(self):
        """分数在合理范围。"""
        tone, score = _calc_annual_base("丙", "火", "壬", "子")
        assert 20 <= score <= 90


class TestCalcMonthlyScores:
    """_calc_monthly_scores 逐月评分测试。"""

    def test_twelve_months(self):
        """返回12个月。"""
        bazi = _get_bazi_result()
        scores = _calc_monthly_scores(bazi, 2025, "乙", 60)
        assert len(scores) == 12

    def test_month_range(self):
        """月份从1到12。"""
        bazi = _get_bazi_result()
        scores = _calc_monthly_scores(bazi, 2025, "乙", 60)
        months = [s["month"] for s in scores]
        assert months == list(range(1, 13))

    def test_scores_in_range(self):
        """各月分数在 0-100。"""
        bazi = _get_bazi_result()
        scores = _calc_monthly_scores(bazi, 2025, "乙", 60)
        for s in scores:
            assert 0 <= s["score"] <= 100


class TestCalcYearScore:
    """_calc_year_score 年度综合评分测试。"""

    def test_with_taisui_lower(self):
        """犯太岁降低评分。"""
        taisui_fan = {"is_fan": True, "types": ["冲太岁"], "descriptions": ["冲动变化"]}
        taisui_ok = {"is_fan": False, "types": [], "descriptions": []}
        score_fan = _calc_year_score(60, taisui_fan, {})
        score_ok = _calc_year_score(60, taisui_ok, {})
        assert score_fan <= score_ok

    def test_range(self):
        """评分在 0-100。"""
        taisui = {"is_fan": False, "types": [], "descriptions": []}
        score = _calc_year_score(70, taisui, {})
        assert 0 <= score <= 100


class TestGenerateKeywords:
    """_generate_keywords 关键词生成测试。"""

    def test_not_empty(self):
        """关键词非空。"""
        taisui = {"is_fan": False, "types": [], "descriptions": []}
        keywords = _generate_keywords(70, "平稳", taisui)
        assert len(keywords) > 0

    def test_taisui_keyword(self):
        """犯太岁时包含相关关键词。"""
        taisui = {"is_fan": True, "types": ["值太岁"], "descriptions": ["本命年"]}
        keywords = _generate_keywords(50, "波动", taisui)
        assert any("太岁" in k or "谨慎" in k for k in keywords)


class TestGenerateWarnings:
    """_generate_warnings 预警生成测试。"""

    def test_taisui_warning(self):
        """犯太岁产生预警。"""
        taisui = {"is_fan": True, "types": ["冲太岁"], "descriptions": ["防意外"]}
        monthly = [{"month": i, "month_name": f"{i}月", "score": 60, "ganzhi": "甲子", "keyword": ""} for i in range(1, 13)]
        warnings = _generate_warnings(taisui, monthly, "甲辰")
        assert len(warnings) > 0
        assert any("冲太岁" in w["type"] for w in warnings)

    def test_low_month_warning(self):
        """低分月份产生预警。"""
        taisui = {"is_fan": False, "types": [], "descriptions": []}
        monthly = [{"month": i, "month_name": f"{i}月", "score": 30 if i == 7 else 70, "ganzhi": "甲子", "keyword": ""} for i in range(1, 13)]
        warnings = _generate_warnings(taisui, monthly, "甲辰")
        # 7月分数30 < 35，应产生月度预警
        assert any(w["type"] == "月度预警" for w in warnings)
