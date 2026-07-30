"""合婚配对算法测试。

验证 compatibility.py 中各函数的正确性：
- compatibility 主函数输出结构
- _calc_rizhu_he 日柱合化
- _calc_wuxing_hubu 五行互补
- _calc_shuxiang 属相合冲
- _calc_nayin 年命纳音
- _calc_yongshen 用神互补
- 综合评分范围
- 建议生成
"""

from fengshui.bazi import BaZiEngine
from fengshui.bazi.compatibility import (
    compatibility,
    _calc_rizhu_he,
    _calc_wuxing_hubu,
    _calc_shuxiang,
    _calc_nayin,
    _calc_yongshen,
    _generate_summary,
    _generate_advice,
    WEIGHTS,
)


def _get_male_bazi():
    """男方八字：1990-05-15 14:30。"""
    engine = BaZiEngine()
    return engine.calculate("1990-05-15 14:30", True, 116.4)


def _get_female_bazi():
    """女方八字：1992-08-20 08:00。"""
    engine = BaZiEngine()
    return engine.calculate("1992-08-20 08:00", False, 116.4)


class TestCompatibility:
    """compatibility 主函数测试。"""

    def test_output_structure(self):
        """输出包含所有必要字段。"""
        male = _get_male_bazi()
        female = _get_female_bazi()
        result = compatibility(male, female)

        assert "total_score" in result
        assert "dimensions" in result
        assert "summary" in result
        assert "advice" in result
        assert "male_info" in result
        assert "female_info" in result

    def test_total_score_range(self):
        """综合评分在 0-100 之间。"""
        male = _get_male_bazi()
        female = _get_female_bazi()
        result = compatibility(male, female)
        assert 0 <= result["total_score"] <= 100

    def test_five_dimensions(self):
        """包含五个维度。"""
        male = _get_male_bazi()
        female = _get_female_bazi()
        result = compatibility(male, female)
        assert len(result["dimensions"]) == 5

        dim_names = [d["name"] for d in result["dimensions"]]
        assert "日柱合化" in dim_names
        assert "五行互补" in dim_names
        assert "属相合冲" in dim_names
        assert "年命纳音" in dim_names
        assert "用神互补" in dim_names

    def test_dimension_scores_range(self):
        """各维度评分在 0-100 之间。"""
        male = _get_male_bazi()
        female = _get_female_bazi()
        result = compatibility(male, female)
        for dim in result["dimensions"]:
            assert 0 <= dim["score"] <= 100
            assert "detail" in dim
            assert "weight" in dim

    def test_weights_sum_to_1(self):
        """权重之和为 1。"""
        total = sum(WEIGHTS.values())
        assert abs(total - 1.0) < 0.001

    def test_male_info(self):
        """男方信息完整。"""
        male = _get_male_bazi()
        female = _get_female_bazi()
        result = compatibility(male, female)
        info = result["male_info"]
        assert "day_master" in info
        assert "day_master_element" in info
        assert "shengxiao" in info
        assert "nayin" in info
        assert len(info["shengxiao"]) > 0

    def test_female_info(self):
        """女方信息完整。"""
        male = _get_male_bazi()
        female = _get_female_bazi()
        result = compatibility(male, female)
        info = result["female_info"]
        assert "day_master" in info
        assert "shengxiao" in info
        assert len(info["shengxiao"]) > 0

    def test_advice_not_empty(self):
        """建议列表非空。"""
        male = _get_male_bazi()
        female = _get_female_bazi()
        result = compatibility(male, female)
        assert len(result["advice"]) > 0

    def test_summary_not_empty(self):
        """总结非空。"""
        male = _get_male_bazi()
        female = _get_female_bazi()
        result = compatibility(male, female)
        assert len(result["summary"]) > 0

    def test_symmetry_awareness(self):
        """男女互换不影响总分范围（但可能影响细节）。"""
        male = _get_male_bazi()
        female = _get_female_bazi()
        result1 = compatibility(male, female)
        result2 = compatibility(female, male)
        # 两次结果都应在合理范围
        assert 0 <= result1["total_score"] <= 100
        assert 0 <= result2["total_score"] <= 100


class TestCalcRizhuHe:
    """_calc_rizhu_he 日柱合化测试。"""

    def test_gan_he_high_score(self):
        """天干五合得高分。"""
        # 甲己合
        score, detail = _calc_rizhu_he("甲子", "己丑")
        assert score >= 70
        assert "合" in detail

    def test_zhi_liu_he_bonus(self):
        """地支六合加分。"""
        # 子丑合
        score, detail = _calc_rizhu_he("甲子", "乙丑")
        assert "六合" in detail or "合" in detail

    def test_zhi_liu_chong_penalty(self):
        """地支六冲减分。"""
        # 子午冲
        score, detail = _calc_rizhu_he("甲子", "庚午")
        assert "冲" in detail

    def test_score_range(self):
        """评分在 0-100 之间。"""
        test_cases = [
            ("甲子", "己丑"), ("丙寅", "辛亥"), ("戊辰", "壬戌"),
            ("庚午", "甲子"), ("壬申", "丁巳"),
        ]
        for male_day, female_day in test_cases:
            score, _ = _calc_rizhu_he(male_day, female_day)
            assert 0 <= score <= 100


class TestCalcWuxingHubu:
    """_calc_wuxing_hubu 五行互补测试。"""

    def test_perfect_complement(self):
        """完美互补得高分。"""
        male_wx = {"金": 0, "木": 3, "水": 2, "火": 1, "土": 2}
        female_wx = {"金": 3, "木": 0, "水": 1, "火": 2, "土": 2}
        score, detail = _calc_wuxing_hubu(male_wx, female_wx)
        assert score >= 60
        assert "互补" in detail

    def test_same_weak_penalty(self):
        """同缺一种五行减分。"""
        male_wx = {"金": 0, "木": 3, "水": 2, "火": 2, "土": 1}
        female_wx = {"金": 0, "木": 2, "水": 3, "火": 1, "土": 2}
        score, detail = _calc_wuxing_hubu(male_wx, female_wx)
        assert "同缺" in detail

    def test_score_range(self):
        """评分在 0-100 之间。"""
        male_wx = {"金": 1, "木": 2, "水": 3, "火": 1, "土": 1}
        female_wx = {"金": 2, "木": 1, "水": 1, "火": 3, "土": 1}
        score, _ = _calc_wuxing_hubu(male_wx, female_wx)
        assert 0 <= score <= 100


class TestCalcShuxiang:
    """_calc_shuxiang 属相合冲测试。"""

    def test_liu_he_high_score(self):
        """六合属相得高分。"""
        # 子丑合（鼠牛）
        score, detail = _calc_shuxiang("子", "丑")
        assert score >= 70
        assert "六合" in detail

    def test_san_he_bonus(self):
        """三合属相加分。"""
        # 申子辰三合（猴鼠龙）
        score, detail = _calc_shuxiang("申", "子")
        assert score >= 60
        assert "三合" in detail

    def test_liu_chong_penalty(self):
        """六冲属相减分。"""
        # 子午冲（鼠马）
        score, detail = _calc_shuxiang("子", "午")
        assert score <= 30
        assert "冲" in detail

    def test_xiang_hai_penalty(self):
        """相害属相减分。"""
        # 子未害（鼠羊）
        score, detail = _calc_shuxiang("子", "未")
        assert score < 50
        assert "害" in detail

    def test_score_range(self):
        """所有属相组合评分在 0-100。"""
        zhis = "子丑寅卯辰巳午未申酉戌亥"
        for a in zhis:
            for b in zhis:
                score, _ = _calc_shuxiang(a, b)
                assert 0 <= score <= 100


class TestCalcNayin:
    """_calc_nayin 年命纳音测试。"""

    def test_sheng_relation_bonus(self):
        """纳音相生加分。"""
        # 甲子(海中金) 生 壬戌(大海水) → 金生水
        score, detail = _calc_nayin("甲子", "壬戌")
        assert score >= 60

    def test_ke_relation_penalty(self):
        """纳音相克减分。"""
        # 需要找到相克的纳音组合
        score, detail = _calc_nayin("甲子", "戊午")
        # 甲子海中金，戊午天上火 → 火克金
        assert score <= 50 or "克" in detail

    def test_score_range(self):
        """评分在 0-100 之间。"""
        score, _ = _calc_nayin("庚午", "辛未")
        assert 0 <= score <= 100


class TestCalcYongshen:
    """_calc_yongshen 用神互补测试。"""

    def test_mutual_benefit(self):
        """互为喜用神得高分。"""
        score, detail = _calc_yongshen(
            ["水", "木"], ["火", "土"], "火", "水"
        )
        assert score >= 60

    def test_empty_favorable(self):
        """无喜用神信息返回基础分。"""
        score, detail = _calc_yongshen([], ["火"], "木", "水")
        assert score == 50
        assert "不完整" in detail

    def test_overlapping_favorable(self):
        """喜用神有交集加分。"""
        score, detail = _calc_yongshen(["水", "木"], ["水", "金"], "火", "土")
        assert "交集" in detail or score >= 55


class TestGenerateSummary:
    """_generate_summary 总结生成测试。"""

    def test_high_score_level(self):
        """高分显示天作之合。"""
        dims = [{"name": "日柱合化", "score": 90, "weight": 0.3}]
        summary = _generate_summary(88, dims)
        assert "天作之合" in summary

    def test_low_score_level(self):
        """低分显示冲克较多。"""
        dims = [{"name": "日柱合化", "score": 20, "weight": 0.3}]
        summary = _generate_summary(35, dims)
        assert "冲克" in summary or "磨合" in summary


class TestGenerateAdvice:
    """_generate_advice 建议生成测试。"""

    def test_high_score_advice(self):
        """高分建议正面。"""
        dims = [{"name": "日柱合化", "score": 80, "weight": 0.3}]
        advice = _generate_advice(75, dims)
        assert len(advice) > 0
        assert any("珍惜" in a or "缘分" in a for a in advice)

    def test_low_dimension_advice(self):
        """低分维度触发对应建议。"""
        dims = [
            {"name": "属相合冲", "score": 20, "weight": 0.2},
            {"name": "日柱合化", "score": 70, "weight": 0.3},
        ]
        advice = _generate_advice(50, dims)
        assert any("属相" in a or "生肖" in a for a in advice)
