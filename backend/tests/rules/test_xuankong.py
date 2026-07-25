"""玄空飞星测试。

验证飞星排盘、三元九运。
规则编号: XUANKONG-001~010, XUANKONG-PN-001~010
"""

from fengshui.rules.xuankong import (
    get_current_yun, fly_stars, period_chart,
    full_chart, annual_flying_star, NINE_STARS,
    PALACE_ORDER, SAN_YUAN_JIU_YUN,
)


class TestXuanKong:
    """玄空飞星测试。"""

    def test_nine_stars(self):
        """XUANKONG-001: 九星名称。"""
        assert len(NINE_STARS) == 9
        assert NINE_STARS[0] == "一白"
        assert NINE_STARS[8] == "九紫"

    def test_current_yun_2024(self):
        """XUANKONG-005~006: 2024年进入九运。"""
        info = get_current_yun(2024)
        assert info["yun"] == 9
        assert info["yuan"] == "下元"

    def test_current_yun_2020(self):
        """XUANKONG-005~006: 2020年仍在八运。"""
        info = get_current_yun(2020)
        assert info["yun"] == 8

    def test_fly_stars_forward(self):
        """XUANKONG-PN-003: 顺飞验证。"""
        # 九紫入中顺飞
        result = fly_stars(9, forward=True)
        # 中宫=9, 乾=1, 兑=2, ...
        assert result[5] == 9  # 中宫
        assert result[6] == 1  # 乾(第1步)
        assert result[7] == 2  # 兑(第2步)

    def test_fly_stars_backward(self):
        """XUANKONG-PN-003: 逆飞验证。"""
        # 一白入中逆飞
        result = fly_stars(1, forward=False)
        # 中宫=1, 乾=9(逆), 兑=8, ...
        assert result[5] == 1  # 中宫
        assert result[6] == 9  # 乾(逆第1步)
        assert result[7] == 8  # 兑(逆第2步)

    def test_period_chart(self):
        """XUANKONG-PN-004: 运盘排法。"""
        # 九运: 九紫入中宫顺飞
        chart = period_chart(9)
        assert chart[5] == 9  # 中宫
        assert len(chart) == 9  # 九宫

    def test_full_chart(self):
        """XUANKONG-PN-009: 完整排盘。"""
        chart = full_chart(2024, "子", "午")
        assert chart["period"] == 9
        assert "grid" in chart
        assert len(chart["grid"]) == 3  # 3行
        assert len(chart["grid"][0]) == 3  # 3列
        # 每格含三层盘
        cell = chart["grid"][1][1]  # 中宫
        assert "period_star" in cell
        assert "mountain_star" in cell
        assert "facing_star" in cell

    def test_annual_flying_star(self):
        """XUANKONG-PN-010: 流年飞星。"""
        stars = annual_flying_star(2024)
        assert len(stars) == 9  # 九宫
        assert 1 <= stars[5] <= 9  # 中宫有星数
