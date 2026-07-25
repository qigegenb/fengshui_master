"""大运流年测试。

验证大运起运规则和流年干支。
规则编号: BAZHI-DY-001~010
"""

from datetime import datetime
from fengshui.bazi.dayun import dayun_sequence, calc_dayun, liu_nian
from fengshui.bazi.ganzhi import JIA_ZI_60, GAN_YIN_YANG


class TestDaYun:
    """大运测试。"""

    def test_dayun_forward(self):
        """BAZHI-DY-002: 阳男顺排。"""
        # 年干甲(阳) → 男 → 顺排
        seq = dayun_sequence("辛巳", True, "甲", 4)
        assert len(seq) == 4
        # 顺排: 月柱后第一柱
        base_idx = JIA_ZI_60.index("辛巳")
        for i, dy in enumerate(seq):
            expected = JIA_ZI_60[(base_idx + i + 1) % 60]
            assert dy["ganzhi"] == expected

    def test_dayun_backward(self):
        """BAZHI-DY-002: 阴男逆排。"""
        # 年干乙(阴) → 男 → 逆排
        seq = dayun_sequence("辛巳", True, "乙", 4)
        assert len(seq) == 4
        base_idx = JIA_ZI_60.index("辛巳")
        for i, dy in enumerate(seq):
            expected = JIA_ZI_60[(base_idx - (i + 1)) % 60]
            assert dy["ganzhi"] == expected

    def test_dayun_yin_female_forward(self):
        """BAZHI-DY-002: 阴女顺排。"""
        # 年干乙(阴) → 女 → 顺排
        seq = dayun_sequence("辛巳", False, "乙", 2)
        assert len(seq) == 2
        base_idx = JIA_ZI_60.index("辛巳")
        # 顺排
        assert seq[0]["ganzhi"] == JIA_ZI_60[(base_idx + 1) % 60]

    def test_dayun_yang_female_backward(self):
        """BAZHI-DY-002: 阳女逆排。"""
        # 年干甲(阳) → 女 → 逆排
        seq = dayun_sequence("辛巳", False, "甲", 2)
        assert len(seq) == 2
        base_idx = JIA_ZI_60.index("辛巳")
        # 逆排
        assert seq[0]["ganzhi"] == JIA_ZI_60[(base_idx - 1) % 60]

    def test_calc_dayun_has_age(self):
        """BAZHI-DY-004~005: 大运含起运岁数。"""
        dt = datetime(1990, 5, 15, 14, 30)
        dayun = calc_dayun(dt, True, "辛巳", "甲")
        assert len(dayun) > 0
        assert "age" in dayun[0]
        assert "ganzhi" in dayun[0]
        assert "age_range" in dayun[0]

    def test_liu_nian(self):
        """BAZHI-DY-007: 流年干支序列。"""
        ny = liu_nian(2024, 3)
        assert len(ny) == 3
        assert ny[0]["year"] == 2024
        assert ny[1]["year"] == 2025
        # 2024年干支
        assert ny[0]["ganzhi"] == "甲辰"
