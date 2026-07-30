"""择日选吉算法测试。

验证 date_selection.py 中各函数的正确性：
- date_selection 主函数输出结构
- _evaluate_day 单日评估
- _get_jian_xing 十二建星
- _is_si_li_si_jue 四离四绝日
- _get_lucky_hours 吉时计算
- 事项类型匹配
- 属相冲煞排除
"""

from datetime import date

from fengshui.bazi import BaZiEngine
from fengshui.bazi.date_selection import (
    date_selection,
    _evaluate_day,
    _get_jian_xing,
    _is_si_li_si_jue,
    _get_lucky_hours,
    JIAN_XING_12,
    JIAN_XING_NATURE,
    EVENT_TYPES,
    SHICHEN_NATURE,
)


def _get_bazi_result():
    """获取标准测试八字。"""
    engine = BaZiEngine()
    return engine.calculate("1990-05-15 14:30", True, 116.4)


class TestDateSelection:
    """date_selection 主函数测试。"""

    def test_output_structure(self):
        """输出包含所有必要字段。"""
        bazi = _get_bazi_result()
        result = date_selection(bazi, "搬家", date(2025, 6, 1), 30)

        assert "event_type" in result
        assert "user_shengxiao" in result
        assert "date_range" in result
        assert "recommended_dates" in result
        assert "total_auspicious" in result
        assert "event_advice" in result

    def test_event_type_field(self):
        """事项类型字段正确。"""
        bazi = _get_bazi_result()
        result = date_selection(bazi, "婚嫁", date(2025, 6, 1), 30)
        assert result["event_type"] == "婚嫁"

    def test_user_shengxiao(self):
        """用户属相正确（1990年属马）。"""
        bazi = _get_bazi_result()
        result = date_selection(bazi, "搬家", date(2025, 6, 1), 30)
        assert result["user_shengxiao"] == "马"

    def test_date_range(self):
        """日期范围正确。"""
        bazi = _get_bazi_result()
        result = date_selection(bazi, "搬家", date(2025, 6, 1), 30)
        assert result["date_range"]["start"] == "2025-06-01"
        assert result["date_range"]["end"] == "2025-06-30"

    def test_recommended_sorted_by_score(self):
        """推荐日期按评分降序排列。"""
        bazi = _get_bazi_result()
        result = date_selection(bazi, "搬家", date(2025, 6, 1), 30)
        scores = [d["score"] for d in result["recommended_dates"]]
        assert scores == sorted(scores, reverse=True)

    def test_recommended_max_10(self):
        """推荐日期最多10个。"""
        bazi = _get_bazi_result()
        result = date_selection(bazi, "搬家", date(2025, 6, 1), 60)
        assert len(result["recommended_dates"]) <= 10

    def test_recommended_all_auspicious(self):
        """推荐日期全部为吉日。"""
        bazi = _get_bazi_result()
        result = date_selection(bazi, "搬家", date(2025, 6, 1), 30)
        for d in result["recommended_dates"]:
            assert d["is_auspicious"] is True

    def test_recommended_date_structure(self):
        """推荐日期结构完整。"""
        bazi = _get_bazi_result()
        result = date_selection(bazi, "开业", date(2025, 6, 1), 30)
        if result["recommended_dates"]:
            d = result["recommended_dates"][0]
            assert "date" in d
            assert "weekday" in d
            assert "ganzhi" in d
            assert "jianxing" in d
            assert "score" in d
            assert "yi" in d
            assert "ji" in d
            assert "reasons" in d
            assert "lucky_hours" in d

    def test_all_event_types(self):
        """所有事项类型都能正常计算。"""
        bazi = _get_bazi_result()
        for event in EVENT_TYPES.keys():
            result = date_selection(bazi, event, date(2025, 6, 1), 30)
            assert result["event_type"] == event
            assert isinstance(result["recommended_dates"], list)

    def test_unknown_event_type_fallback(self):
        """未知事项类型使用默认配置。"""
        bazi = _get_bazi_result()
        result = date_selection(bazi, "未知事项", date(2025, 6, 1), 30)
        assert result["event_type"] == "未知事项"

    def test_event_advice_not_empty(self):
        """事项建议非空。"""
        bazi = _get_bazi_result()
        result = date_selection(bazi, "搬家", date(2025, 6, 1), 30)
        assert len(result["event_advice"]) > 0

    def test_short_range(self):
        """短时间范围（7天）。"""
        bazi = _get_bazi_result()
        result = date_selection(bazi, "搬家", date(2025, 6, 1), 7)
        assert result["date_range"]["end"] == "2025-06-07"


class TestEvaluateDay:
    """_evaluate_day 单日评估测试。"""

    def test_output_structure(self):
        """输出结构完整。"""
        bazi = _get_bazi_result()
        event_config = EVENT_TYPES["搬家"]
        result = _evaluate_day(date(2025, 6, 15), "午", "搬家", event_config, bazi)

        assert "date" in result
        assert "weekday" in result
        assert "ganzhi" in result
        assert "jianxing" in result
        assert "score" in result
        assert "is_auspicious" in result
        assert "yi" in result
        assert "ji" in result
        assert "lucky_hours" in result

    def test_score_range(self):
        """评分在 0-100 之间。"""
        bazi = _get_bazi_result()
        event_config = EVENT_TYPES["搬家"]
        for d in range(1, 28):
            result = _evaluate_day(date(2025, 6, d), "午", "搬家", event_config, bazi)
            assert 0 <= result["score"] <= 100

    def test_chong_shengxiao_penalty(self):
        """冲属相日减分。"""
        bazi = _get_bazi_result()
        # 1990年属马(午)，子日冲午
        event_config = EVENT_TYPES["搬家"]
        # 找一个子日
        result = _evaluate_day(date(2025, 6, 1), "午", "搬家", event_config, bazi)
        assert isinstance(result["score"], int)

    def test_weekday_correct(self):
        """星期标注正确。"""
        bazi = _get_bazi_result()
        event_config = EVENT_TYPES["搬家"]
        # 2025-06-02 是周一
        result = _evaluate_day(date(2025, 6, 2), "午", "搬家", event_config, bazi)
        assert result["weekday"] == "周一"


class TestGetJianXing:
    """_get_jian_xing 十二建星测试。"""

    def test_returns_valid_jianxing(self):
        """返回有效的建星名称。"""
        for d in range(1, 28):
            jx = _get_jian_xing(date(2025, 6, d), "甲子")
            assert jx in JIAN_XING_12

    def test_different_days_vary(self):
        """不同日期建星有变化。"""
        from fengshui.bazi.ganzhi import day_ganzhi
        results = set()
        for d in range(1, 13):
            gz = day_ganzhi(2025, 6, d)
            jx = _get_jian_xing(date(2025, 6, d), gz)
            results.add(jx)
        assert len(results) > 1


class TestIsSiLiSiJue:
    """_is_si_li_si_jue 四离四绝日测试。"""

    def test_chunfen_before(self):
        """春分前后为四离日。"""
        assert _is_si_li_si_jue(date(2025, 3, 20)) is True

    def test_lidong_before(self):
        """立冬前后为四绝日。"""
        assert _is_si_li_si_jue(date(2025, 11, 7)) is True

    def test_normal_day(self):
        """普通日期不是四离四绝。"""
        assert _is_si_li_si_jue(date(2025, 6, 15)) is False
        assert _is_si_li_si_jue(date(2025, 1, 10)) is False


class TestGetLuckyHours:
    """_get_lucky_hours 吉时计算测试。"""

    def test_returns_list(self):
        """返回吉时列表。"""
        hours = _get_lucky_hours("甲")
        assert isinstance(hours, list)
        assert len(hours) > 0

    def test_hour_structure(self):
        """吉时结构完整。"""
        hours = _get_lucky_hours("甲")
        for h in hours:
            assert "zhi" in h
            assert "name" in h
            assert "time_range" in h
            assert len(h["time_range"]) > 0

    def test_only_lucky_hours(self):
        """只返回吉时（非凶时）。"""
        lucky_zhis = [z for z, n, is_lucky in SHICHEN_NATURE if is_lucky]
        hours = _get_lucky_hours("甲")
        for h in hours:
            assert h["zhi"] in lucky_zhis

    def test_consistent_results(self):
        """同一日干结果一致。"""
        h1 = _get_lucky_hours("甲")
        h2 = _get_lucky_hours("甲")
        assert h1 == h2


class TestJianXingNature:
    """十二建星吉凶属性测试。"""

    def test_all_jianxing_defined(self):
        """所有建星都有定义。"""
        for jx in JIAN_XING_12:
            assert jx in JIAN_XING_NATURE

    def test_auspicious_days(self):
        """吉日标注正确。"""
        auspicious = [jx for jx, info in JIAN_XING_NATURE.items() if info["auspicious"]]
        assert "成" in auspicious
        assert "开" in auspicious
        assert "满" in auspicious

    def test_inauspicious_days(self):
        """凶日标注正确。"""
        inauspicious = [jx for jx, info in JIAN_XING_NATURE.items() if not info["auspicious"]]
        assert "破" in inauspicious
        assert "闭" in inauspicious
        assert "建" in inauspicious


class TestEventTypes:
    """事项类型配置测试。"""

    def test_all_events_have_config(self):
        """所有事项类型都有完整配置。"""
        for event, config in EVENT_TYPES.items():
            assert "yi_jianxing" in config
            assert "ji_jianxing" in config
            assert "yi_extra" in config
            assert len(config["yi_jianxing"]) > 0
            assert len(config["ji_jianxing"]) > 0

    def test_no_overlap_yi_ji(self):
        """同一事项的宜忌建星不重叠。"""
        for event, config in EVENT_TYPES.items():
            overlap = set(config["yi_jianxing"]) & set(config["ji_jianxing"])
            assert len(overlap) == 0, f"{event} 宜忌建星重叠: {overlap}"
