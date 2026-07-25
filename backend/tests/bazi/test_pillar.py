"""四柱排盘测试。

验证已知生辰的八字四柱正确性。
规则编号: BAZHI-PIL-001~010
"""

from datetime import datetime
from fengshui.bazi.pillar import four_pillars
from fengshui.bazi.ganzhi import (
    TIAN_GAN, DI_ZHI, JIA_ZI_60,
    year_ganzhi, day_ganzhi, month_gan, hour_gan, hour_to_zhi,
)


class TestGanZhi:
    """天干地支基础测试。"""

    def test_tian_gan_count(self):
        """BAZHI-001: 十天干。"""
        assert len(TIAN_GAN) == 10
        assert TIAN_GAN[0] == "甲"
        assert TIAN_GAN[9] == "癸"

    def test_di_zhi_count(self):
        """BAZHI-005: 十二地支。"""
        assert len(DI_ZHI) == 12
        assert DI_ZHI[0] == "子"
        assert DI_ZHI[11] == "亥"

    def test_60_jiazi(self):
        """BAZHI-015: 六十甲子。"""
        assert len(JIA_ZI_60) == 60
        assert JIA_ZI_60[0] == "甲子"
        assert JIA_ZI_60[59] == "癸亥"
        # 无重复
        assert len(set(JIA_ZI_60)) == 60

    def test_year_ganzhi(self):
        """BAZHI-017: 年干支换算。"""
        assert year_ganzhi(1984) == "甲子"  # 1984年为甲子年
        assert year_ganzhi(1990) == "庚午"  # 1990年为庚午年

    def test_hour_to_zhi(self):
        """BAZHI-006: 时辰地支。"""
        assert hour_to_zhi(23) == "子"
        assert hour_to_zhi(0) == "子"
        assert hour_to_zhi(1) == "丑"
        assert hour_to_zhi(14) == "未"
        assert hour_to_zhi(11) == "午"

    def test_wu_hu_dun(self):
        """BAZHI-019: 五虎遁起月。"""
        # 甲年 → 寅月天干为丙
        assert month_gan("甲", "寅") == "丙"
        # 己年 → 寅月天干为丙
        assert month_gan("己", "寅") == "丙"
        # 乙年 → 寅月天干为戊
        assert month_gan("乙", "寅") == "戊"

    def test_wu_shu_dun(self):
        """BAZHI-020: 五鼠遁起时。"""
        # 甲日 → 子时天干为甲
        assert hour_gan("甲", "子") == "甲"
        # 己日 → 子时天干为甲
        assert hour_gan("己", "子") == "甲"
        # 乙日 → 子时天干为丙
        assert hour_gan("乙", "子") == "丙"


class TestPillars:
    """四柱排盘测试。"""

    def test_four_pillars_structure(self):
        """BAZHI-PIL-001: 四柱输出结构完整。"""
        dt = datetime(1990, 5, 15, 14, 30)
        result = four_pillars(dt, use_true_solar_time=False)

        assert "year_pillar" in result
        assert "month_pillar" in result
        assert "day_pillar" in result
        assert "hour_pillar" in result
        assert "day_master" in result
        assert "rules_applied" in result

    def test_four_pillars_1990(self):
        """验证: 1990-05-15 14:30 男命。

        预期: 年柱庚午, 时支未
        (月柱日柱取决于精确节气计算)
        """
        dt = datetime(1990, 5, 15, 14, 30)
        result = four_pillars(dt, use_true_solar_time=False)

        # 年柱: 1990年(立春后)为庚午
        assert result["year_pillar"][0] == "庚"  # 年干
        assert result["year_pillar"][1] == "午"  # 年支

        # 时支: 14:30 为未时
        assert result["hour_pillar"][1] == "未"

        # 日主
        assert result["day_master"] == result["day_pillar"][0]

    def test_day_ganzhi_known(self):
        """BAZHI-021: 日柱推算验证。"""
        # 2000-01-07 = 甲子日 (基准)
        assert day_ganzhi(2000, 1, 7) == "甲子"
        # 2000-01-08 = 乙丑日
        assert day_ganzhi(2000, 1, 8) == "乙丑"
        # 2000-01-06 = 癸亥日
        assert day_ganzhi(2000, 1, 6) == "癸亥"

    def test_early_late_zi(self):
        """BAZHI-PIL-007: 早晚子时争议。"""
        # 23点 → 晚子时 → 日柱属次日
        dt_late = datetime(1990, 5, 15, 23, 30)
        result_late = four_pillars(dt_late, early_late_zi=True, use_true_solar_time=False)
        # 晚子时: 日柱应为次日
        dt_next = datetime(1990, 5, 16, 0, 30)
        result_next = four_pillars(dt_next, early_late_zi=True, use_true_solar_time=False)
        assert result_late["day_pillar"] == result_next["day_pillar"]
