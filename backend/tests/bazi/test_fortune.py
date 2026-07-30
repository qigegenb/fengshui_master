"""每日运势算法测试。

验证 fortune.py 中各函数的正确性：
- daily_fortune 主函数输出结构
- _base_score 日干与日主生克关系评分
- _zhi_modifiers 地支刑冲合害加减分
- _dayun_modifier 大运修正系数
- _four_dimensions 四维评分范围
- _yi_ji_list 宜忌列表生成
- 幸运色/数字/贵人方位
"""

from datetime import date

from fengshui.bazi import BaZiEngine
from fengshui.bazi.fortune import (
    daily_fortune,
    _base_score,
    _zhi_modifiers,
    _dayun_modifier,
    _four_dimensions,
    _yi_ji_list,
    _get_lucky_element,
    _get_lucky_number,
    _generate_summary,
    _pair_in,
    _in_san_he,
)


def _get_bazi_result():
    """获取标准测试八字。"""
    engine = BaZiEngine()
    return engine.calculate("1990-05-15 14:30", True, 116.4)


class TestDailyFortune:
    """daily_fortune 主函数测试。"""

    def test_output_structure(self):
        """输出包含所有必要字段。"""
        bazi = _get_bazi_result()
        result = daily_fortune(bazi, date(2025, 1, 15))

        assert "date" in result
        assert "day_ganzhi" in result
        assert "score" in result
        assert "dimensions" in result
        assert "yi" in result
        assert "ji" in result
        assert "lucky_color" in result
        assert "lucky_number" in result
        assert "nobleman_direction" in result
        assert "summary" in result

    def test_date_format(self):
        """日期格式正确。"""
        bazi = _get_bazi_result()
        result = daily_fortune(bazi, date(2025, 3, 20))
        assert result["date"] == "2025-03-20"

    def test_score_range(self):
        """综合评分在 0-100 之间。"""
        bazi = _get_bazi_result()
        for d in range(1, 28):
            result = daily_fortune(bazi, date(2025, 6, d))
            assert 0 <= result["score"] <= 100

    def test_dimensions_range(self):
        """四维评分均在 0-100 之间。"""
        bazi = _get_bazi_result()
        result = daily_fortune(bazi, date(2025, 1, 15))
        dims = result["dimensions"]
        assert "career" in dims
        assert "wealth" in dims
        assert "love" in dims
        assert "health" in dims
        for key, val in dims.items():
            assert 0 <= val <= 100, f"{key}={val} out of range"

    def test_yi_ji_not_empty(self):
        """宜忌列表非空。"""
        bazi = _get_bazi_result()
        result = daily_fortune(bazi, date(2025, 1, 15))
        assert len(result["yi"]) > 0
        assert len(result["ji"]) > 0

    def test_day_ganzhi_length(self):
        """日干支为两字。"""
        bazi = _get_bazi_result()
        result = daily_fortune(bazi, date(2025, 1, 15))
        assert len(result["day_ganzhi"]) == 2

    def test_lucky_color_valid(self):
        """幸运色为有效颜色。"""
        bazi = _get_bazi_result()
        result = daily_fortune(bazi, date(2025, 1, 15))
        valid_colors = ["白色", "绿色", "黑色", "红色", "黄色"]
        assert result["lucky_color"] in valid_colors

    def test_lucky_number_range(self):
        """幸运数字在 1-9 之间。"""
        bazi = _get_bazi_result()
        result = daily_fortune(bazi, date(2025, 1, 15))
        assert 1 <= result["lucky_number"] <= 9

    def test_nobleman_direction_valid(self):
        """贵人方位为有效方位。"""
        bazi = _get_bazi_result()
        result = daily_fortune(bazi, date(2025, 1, 15))
        valid_dirs = ["东方", "南方", "西方", "北方", "中宫"]
        assert result["nobleman_direction"] in valid_dirs

    def test_summary_not_empty(self):
        """运势简述非空。"""
        bazi = _get_bazi_result()
        result = daily_fortune(bazi, date(2025, 1, 15))
        assert len(result["summary"]) > 0

    def test_default_date_today(self):
        """不传日期默认今天。"""
        bazi = _get_bazi_result()
        result = daily_fortune(bazi)
        assert result["date"] == date.today().strftime("%Y-%m-%d")

    def test_different_dates_different_scores(self):
        """不同日期评分应有差异（非全部相同）。"""
        bazi = _get_bazi_result()
        scores = set()
        for d in range(1, 15):
            result = daily_fortune(bazi, date(2025, 7, d))
            scores.add(result["score"])
        assert len(scores) > 1, "14天内评分全部相同，算法可能有误"

    def test_female_bazi(self):
        """女命八字也能正常计算。"""
        engine = BaZiEngine()
        bazi = engine.calculate("1992-08-20 08:00", False)
        result = daily_fortune(bazi, date(2025, 5, 1))
        assert 0 <= result["score"] <= 100


class TestBaseScore:
    """_base_score 基础评分测试。"""

    def test_sheng_relation(self):
        """日干生日主（印）→ 高分。"""
        # 甲(木)生丙(火): 日干甲木生日主丙火
        score = _base_score("丙", "甲")
        assert score == 75

    def test_tong_relation(self):
        """日干同日主（比劫）→ 中吉。"""
        # 甲(木)与乙(木)同类
        score = _base_score("甲", "乙")
        assert score == 70

    def test_ke_relation(self):
        """日干克日主（官杀）→ 偏凶。"""
        # 庚(金)克甲(木)
        score = _base_score("甲", "庚")
        assert score == 40

    def test_bei_ke_relation(self):
        """日主克日干（财）→ 中吉。"""
        # 甲(木)克戊(土): 日主甲木克日干戊土
        score = _base_score("甲", "戊")
        assert score == 65

    def test_bei_sheng_relation(self):
        """日主生日干（食伤）→ 中平。"""
        # 甲(木)生丙(火): 日主甲木生日干丙火
        score = _base_score("甲", "丙")
        assert score == 60


class TestZhiModifiers:
    """_zhi_modifiers 地支加减分测试。"""

    def test_liu_he_positive(self):
        """六合加分。"""
        # 子丑合
        pillars = {"year": "甲子", "month": "乙丑", "day": "丙寅", "hour": "丁卯"}
        mod = _zhi_modifiers("丑", pillars)
        assert mod > 0

    def test_liu_chong_negative(self):
        """六冲减分。"""
        # 子午冲
        pillars = {"year": "甲子", "month": "乙丑", "day": "丙寅", "hour": "丁卯"}
        mod = _zhi_modifiers("午", pillars)
        assert mod < 0

    def test_modifier_range(self):
        """修正值在 [-30, 30] 之间。"""
        pillars = {"year": "甲子", "month": "乙丑", "day": "丙寅", "hour": "丁卯"}
        for zhi in "子丑寅卯辰巳午未申酉戌亥":
            mod = _zhi_modifiers(zhi, pillars)
            assert -30 <= mod <= 30

    def test_empty_pillars(self):
        """空四柱不崩溃。"""
        pillars = {"year": "", "month": "", "day": "", "hour": ""}
        mod = _zhi_modifiers("子", pillars)
        assert mod == 0


class TestDayunModifier:
    """_dayun_modifier 大运修正系数测试。"""

    def test_no_dayun_returns_1(self):
        """无大运数据返回 1.0。"""
        bazi = {"dayun": [], "solar_time": "1990-05-15 14:30", "day_master": "甲"}
        mod = _dayun_modifier(bazi, date(2025, 1, 1))
        assert mod == 1.0

    def test_with_dayun(self):
        """有大运数据返回合理系数。"""
        bazi = _get_bazi_result()
        mod = _dayun_modifier(bazi, date(2025, 6, 15))
        assert 0.5 <= mod <= 1.5

    def test_no_solar_time(self):
        """无出生时间返回 1.0。"""
        bazi = {"dayun": [{"age": 5, "ganzhi": "甲子"}], "solar_time": "", "day_master": "甲"}
        mod = _dayun_modifier(bazi, date(2025, 1, 1))
        assert mod == 1.0


class TestFourDimensions:
    """_four_dimensions 四维评分测试。"""

    def test_all_dimensions_present(self):
        """包含四个维度。"""
        dims = _four_dimensions(60, "甲", "子", "木")
        assert set(dims.keys()) == {"career", "wealth", "love", "health"}

    def test_range(self):
        """各维度在 0-100 之间。"""
        for score in [0, 30, 50, 70, 100]:
            dims = _four_dimensions(score, "甲", "子", "木")
            for key, val in dims.items():
                assert 0 <= val <= 100


class TestYiJiList:
    """_yi_ji_list 宜忌列表测试。"""

    def test_high_score_more_yi(self):
        """高分时宜多忌少。"""
        yi, ji = _yi_ji_list(80, "甲子")
        assert len(yi) >= 3
        assert len(ji) <= 2

    def test_low_score_more_ji(self):
        """低分时忌多宜少。"""
        yi, ji = _yi_ji_list(30, "甲子")
        assert len(yi) <= 2
        assert len(ji) >= 3

    def test_same_day_consistent(self):
        """同一天同一干支结果一致。"""
        yi1, ji1 = _yi_ji_list(60, "甲子")
        yi2, ji2 = _yi_ji_list(60, "甲子")
        assert yi1 == yi2
        assert ji1 == ji2

    def test_no_duplicates(self):
        """宜忌列表无重复。"""
        yi, ji = _yi_ji_list(60, "甲子")
        assert len(yi) == len(set(yi))
        assert len(ji) == len(set(ji))


class TestLuckyHelpers:
    """幸运元素辅助函数测试。"""

    def test_lucky_element_with_favorable(self):
        """有喜用神时取第一个。"""
        elem = _get_lucky_element("木", ["水", "金"])
        assert elem == "水"

    def test_lucky_element_without_favorable(self):
        """无喜用神时取生日主的五行。"""
        elem = _get_lucky_element("木", [])
        assert elem == "火"  # 木生火

    def test_lucky_number_mapping(self):
        """五行对应数字正确。"""
        assert _get_lucky_number("金") == 4
        assert _get_lucky_number("木") == 3
        assert _get_lucky_number("水") == 1
        assert _get_lucky_number("火") == 2
        assert _get_lucky_number("土") == 5


class TestGenerateSummary:
    """_generate_summary 简述生成测试。"""

    def test_high_score(self):
        """高分显示大吉。"""
        summary = _generate_summary(85, {"career": 80, "wealth": 70, "love": 60, "health": 75})
        assert "大吉" in summary

    def test_low_score(self):
        """低分显示凶。"""
        summary = _generate_summary(25, {"career": 30, "wealth": 20, "love": 25, "health": 30})
        assert "凶" in summary

    def test_contains_best_dimension(self):
        """包含最旺维度名称。"""
        summary = _generate_summary(60, {"career": 80, "wealth": 50, "love": 40, "health": 55})
        assert "事业" in summary


class TestHelpers:
    """辅助函数测试。"""

    def test_pair_in_found(self):
        """配对查找成功。"""
        pairs = [("子", "丑"), ("寅", "亥")]
        assert _pair_in("子", "丑", pairs) is True
        assert _pair_in("丑", "子", pairs) is True

    def test_pair_in_not_found(self):
        """配对查找失败。"""
        pairs = [("子", "丑"), ("寅", "亥")]
        assert _pair_in("子", "午", pairs) is False

    def test_in_san_he(self):
        """三合局判断。"""
        # 申子辰三合水局
        assert _in_san_he("申", "子") is True
        assert _in_san_he("子", "辰") is True
        # 不在同一局
        assert _in_san_he("子", "午") is False
