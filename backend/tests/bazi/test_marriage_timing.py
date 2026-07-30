"""姻缘时机预测算法测试。

验证 marriage_timing.py + shensha.py：
- 配偶星推导（男命财星/女命官星）
- 神煞查表（桃花/红鸾/天喜）
- 流年评分范围与等级
- 输出结构完整性
- best_years 选取
- 规则兜底文案非空
"""

from fengshui.bazi import BaZiEngine, marriage_timing
from fengshui.bazi.shensha import taohua, hongluan, tianxi
from fengshui.bazi.marriage_timing import _spouse_star, _score_year


def _male_bazi():
    return BaZiEngine().calculate("1990-05-15 14:30", True, 116.4)


def _female_bazi():
    return BaZiEngine().calculate("1992-08-20 08:00", False, 116.4)


class TestShensha:
    """神煞查表测试。"""

    def test_taohua_groups(self):
        """桃花三合局沐浴位。"""
        assert taohua("申") == "酉"
        assert taohua("子") == "酉"
        assert taohua("辰") == "酉"
        assert taohua("寅") == "卯"
        assert taohua("午") == "卯"
        assert taohua("戌") == "卯"
        assert taohua("巳") == "午"
        assert taohua("酉") == "午"
        assert taohua("丑") == "午"
        assert taohua("亥") == "子"
        assert taohua("卯") == "子"
        assert taohua("未") == "子"

    def test_hongluan(self):
        """红鸾查表。"""
        assert hongluan("子") == "卯"
        assert hongluan("卯") == "子"
        assert hongluan("午") == "酉"

    def test_tianxi_is_chong_of_hongluan(self):
        """天喜为红鸾对冲位。"""
        # 子年红鸾在卯，卯冲酉，故天喜在酉
        assert tianxi("子") == "酉"
        assert tianxi("午") == "卯"

    def test_invalid_input(self):
        """非法输入返回空串。"""
        assert taohua("X") == ""
        assert hongluan("") == ""


class TestSpouseStar:
    """配偶星推导测试。"""

    def test_male_wealth_star(self):
        """男命配偶星为财星。"""
        s = _spouse_star("甲", True)
        assert s["primary_name"] == "正财"
        assert s["secondary_name"] == "偏财"
        # 甲木克土，配偶星五行为土
        assert s["spouse_element"] == "土"

    def test_female_officer_star(self):
        """女命配偶星为官星。"""
        s = _spouse_star("甲", False)
        assert s["primary_name"] == "正官"
        assert s["secondary_name"] == "七杀"
        # 克甲木者为金，配偶星五行为金
        assert s["spouse_element"] == "金"

    def test_primary_gan_matches_ten_god(self):
        """配偶星天干与其十神一致。"""
        from fengshui.bazi.shishen import ten_god
        s = _spouse_star("丙", True)
        assert ten_god("丙", s["primary_gan"]) == "正财"


class TestMarriageTiming:
    """marriage_timing 主函数测试。"""

    def test_output_structure(self):
        """输出包含所有必要字段。"""
        result = marriage_timing(_male_bazi(), True)
        for key in (
            "spouse_star", "spouse_palace", "natal_analysis",
            "yearly_predictions", "best_years",
            "natal_reading", "summary", "advice", "year_comments",
        ):
            assert key in result, f"缺少字段 {key}"

    def test_yearly_predictions_count(self):
        """逐年预测覆盖未来12年。"""
        result = marriage_timing(_male_bazi(), True)
        assert len(result["yearly_predictions"]) == 12

    def test_score_range_and_level(self):
        """评分 0-100，等级合法。"""
        result = marriage_timing(_female_bazi(), False)
        for yp in result["yearly_predictions"]:
            assert 0 <= yp["score"] <= 100
            assert yp["level"] in ("强", "中", "弱")
            assert isinstance(yp["signals"], list)

    def test_best_years_subset(self):
        """best_years 来自逐年预测且不超过3个。"""
        result = marriage_timing(_male_bazi(), True)
        years = {yp["year"] for yp in result["yearly_predictions"]}
        for y in result["best_years"]:
            assert y in years
        assert len(result["best_years"]) <= 3

    def test_fallback_texts_nonempty(self):
        """规则兜底文案非空。"""
        result = marriage_timing(_female_bazi(), False)
        assert result["natal_reading"]
        assert result["summary"]
        assert isinstance(result["advice"], list) and len(result["advice"]) > 0
        assert isinstance(result["year_comments"], dict)

    def test_spouse_palace_is_day_zhi(self):
        """配偶宫等于日支。"""
        bazi = _male_bazi()
        result = marriage_timing(bazi, True)
        assert result["spouse_palace"] == bazi["four_pillars"]["day"][1]

    def test_natal_analysis_fields(self):
        """命局分析字段完整。"""
        result = marriage_timing(_male_bazi(), True)
        na = result["natal_analysis"]
        assert "star_present" in na
        assert "star_count" in na
        assert "palace_state" in na
        assert na["palace_state"] in ("配偶宫逢合", "配偶宫逢冲", "配偶宫安稳")


class TestScoreYear:
    """单年评分辅助测试。"""

    def test_score_bounds(self):
        """_score_year 返回分数在 0-100。"""
        spouse = _spouse_star("甲", True)
        score, signals, level = _score_year("己酉", "甲", "子", "午", spouse, "")
        assert 0 <= score <= 100
        assert level in ("强", "中", "弱")
